# 02 Values and programs

## Values

**[VAL-1]** A value is exactly one of: an *integer*, a signed 64-bit two's-complement integer (from −9223372036854775808 to 9223372036854775807); a *string*, a sequence of Unicode scalar values (no surrogate code points); a *boolean*. Version 0.1 has no other kinds.

**[VAL-2]** Two values are equal when they have the same kind and the same integer, the same sequence of scalar values, or the same boolean. Strings are compared by scalar values, with no normalization.

**[VAL-3]** The *typed default* of a field is 0 for an integer, the empty string for a string and false for a boolean.

## Records

**[VAL-4]** A *record schema* maps field names to field types. A field type has a kind and, for a string, a maximum length in bytes of its UTF-8 encoding and optionally a finite set of allowed strings. A field name is a nonempty string.

**[VAL-5]** A payload *satisfies* a record schema when it has exactly the schema's fields, each value has the field's kind, each string is within its maximum length and, if the field has allowed strings, is one of them.

**[VAL-6]** A *result record* for an effect's output schema S is S plus two fields owned by the runtime: `valid` (boolean) and `disposition` (string, at most 128 bytes). A result record whose `valid` is false has every field of S at its typed default.

## Program documents

A program is a *program document*: a list of declarations and a list of instructions. Its logical structure is defined here. Its byte encoding, and the identity computed from it, are in [chapter 08](08-encoding.md).

**[PROG-1]** A program document has: `semantics`, the string `alan-protocol/program/0.1`; `inputs`, a map from obligation names to record schemas; `effects`, a map from effect names to an effect declaration (a capability name, an input record schema and an output record schema); `output`, a record schema; and `code`, a nonempty list of instructions. A program whose `semantics` is any other string is not a version 0.1 program.

**[PROG-2]** An *operand* is either a reference to a variable (`ref`) or a literal value (`lit`), and optionally an integer `offset`. Evaluating an operand gives the variable's current value or the literal; an offset is then added, and requires an integer. Evaluation fails if a referenced variable is absent, if an offset applies to a non-integer, or if the addition overflows the integer range.

**[PROG-3]** The instructions are:

| Instruction | Fields | Effect of one step |
| --- | --- | --- |
| `set` | `dst`, `a` | `dst` := value of `a`. Next instruction. |
| `add` | `dst`, `a`, `b` | `dst` := a + b. Both must be integers. Overflow is a step fault. Next instruction. |
| `branch` | `a`, `b`, `target`, `otherwise` | If the values are equal ([VAL-2]), go to `target`, else to `otherwise`. |
| `jump` | `target` | Go to `target`. |
| `request` | `effect`, `payload`, `dst` | Make one effect request for the declared `effect`, with payload fields evaluated from the operands in `payload`. `dst` := the intent's identity, as a string ([08](08-encoding.md#intent-identity)). Next instruction. |
| `receive` | `obligation`, `bind` | Consume one input observation with this obligation. For each (field, variable) in `bind`, variable := the payload's field. Next instruction. |
| `await` | `effect`, `request`, `bind` | Consume the result observation of the call whose intent identity is the value of variable `request` and whose effect is `effect`. Bind as for `receive`; the fields `valid` and `disposition` may be bound. Next instruction. |
| `end` | `outcome` | Status := `outcome` (`succeeded` or `failed`). The program counter stays. Like every instruction, it is one step and one history entry. |

**[PROG-4]** A program is *well formed* when every `target` and `otherwise` is an index into `code`; every `request` and `await` names a declared effect; every `receive` names a declared input obligation; every `bind` maps distinct fields to distinct, nonempty variable names, and every field it binds exists in the declared schema (for `await`, the result record of [VAL-6]); every `request` payload has exactly the fields of the effect's input schema; and every `end` outcome is `succeeded` or `failed`. A program that is not well formed MUST be rejected when it is provided, and no run is created from it.

## The step function

**[STEP-1]** The step function takes a run's program, its current projection, at most one observation, the run's identity and the sequence number of the entry being made (current sequence + 1). It returns a successor projection and a list of effect requests, or a step fault. It is deterministic: equal inputs give equal outputs. It reads nothing else.

**[STEP-2]** A run whose status is not `open` has no step.

**[STEP-3]** At `receive` or `await`, the step requires an observation; at any other instruction it requires none. A `receive` accepts only an input observation addressed to the run whose obligation is the instruction's obligation and whose payload satisfies the obligation's declared schema. An `await` accepts only the result observation of the call named by the `request` variable, for the named effect, whose payload satisfies the effect's result record. Any other observation is *ineligible* for that step and is not consumed.

**[STEP-4]** At `end` with outcome `succeeded`, the run's data MUST contain every field of the declared `output` schema, with values that satisfy it; otherwise the step is a fault.

**[STEP-5]** A step that faults commits nothing. The run keeps its projection and remains `open`. An implementation reports the fault as error class `step_fault` ([03](03-operations.md#error-classes)) and MUST NOT retry the same step automatically within the same operation.

**[STEP-6]** The data of a successor projection is the predecessor's data with the instruction's assignments applied. Variables are never removed in version 0.1.

**[STEP-7]** A step whose successor data would exceed the run data limit ([ENC-22]) is a step fault. The limit is a protocol object limit, measured in canonical bytes of the successor's data ([ENC-23]), so every implementation faults at the same step. It bounds the data of one projection, not the run's history ([ENC-26]).

**[STEP-8]** A step whose `request` would make a payload over the payload limit ([ENC-22]) is a step fault, and no intent is recorded.
