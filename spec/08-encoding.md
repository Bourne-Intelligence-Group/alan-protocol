# 08 Encoding, identities and limits

**Governing invariant.** One program identity MUST never admit two different interpretations across conforming implementations. Every rule in this chapter serves that invariant or the equivalent one for intents, observations and external keys.

The requirements ENC-1 to ENC-9 come from decision [0001](../decisions/0001-protocol-foundations.md); the encoding itself (ENC-10 onwards) from decision [0002](../decisions/0002-encoding-integrity-order-adoption.md). The size limits (ENC-15, ENC-22 onwards) come from decision [0003](../decisions/0003-limits-peer-truthfulness-security.md).

## Requirements every candidate encoding must meet

**[ENC-1]** *Strict parsing.* A document with a duplicate member name at any level is rejected with `invalid`. Later-wins, first-wins and merging are all forbidden.

**[ENC-2]** *Exact field names.* Member names match exactly, by Unicode scalar values, case-sensitively. A member that the document type does not define is rejected with `invalid`. A required member that is missing is rejected with `invalid`.

**[ENC-3]** *No null.* `null` never appears in a protocol document. An optional member that holds its default is absent, not present with the default, so that each interpretation has one form.

**[ENC-4]** *Unicode.* Text is UTF-8. Invalid UTF-8, and an escape that denotes a lone surrogate, are rejected with `invalid`, never replaced. Text is never normalized: two strings that differ in scalar values are different, even if they look alike.

**[ENC-5]** *Numbers.* A value integer ([VAL-1]) is encoded so that every integer from −2^63 to 2^63−1 is represented exactly and has one representation. Fractions, exponents, leading zeros, a plus sign and negative zero are rejected. No integer passes through a binary floating-point type on the way in or out.

**[ENC-6]** *Canonical form.* Each document has exactly one canonical byte form. Member order, whitespace and escaping in that form are fixed by the encoding. An implementation MUST accept a document only in its canonical form, so that the bytes, the identity and the interpretation are in one-to-one correspondence. At the protocol boundary, a document that is valid in every other way but not canonical is rejected with `invalid`. An implementation MUST NOT normalize a protocol document whose canonical bytes establish an identity. An authoring tool outside the boundary MAY normalize a source representation before it submits the document; the submitted bytes are what is checked.

**[ENC-7]** *Hashing.* An identity computed from a document is a cryptographic hash of its canonical bytes, never of a re-serialization by a language's library.

**[ENC-8]** *Historical formats.* Encodings that implementations already retained before this specification keep their meaning. Mapping a historical format onto a protocol document, or changing an encoding incompatibly, needs an explicit, versioned format and is never done by reinterpreting retained bytes.

**[ENC-9]** *Limits.* Every document, string and list has a maximum size ([size limits](#size-limits)). Exceeding a representation or protocol-object limit makes the object invalid (`invalid`); exceeding a deployment quota is `resource_exhausted` ([ENC-15]).

## RFC 8785 evaluation (informative)

RFC 8785, the JSON Canonicalization Scheme (JCS), was evaluated against ENC-1 to ENC-9. Source: https://www.rfc-editor.org/rfc/rfc8785.

| Requirement | JCS | Assessment |
| --- | --- | --- |
| ENC-1 duplicates | Requires I-JSON (RFC 7493) input, which forbids duplicate names | Meets it, if the parser enforces I-JSON instead of silently picking one |
| ENC-2 exact names | Names compared as strings, no case folding | Meets it. Unknown and missing members are a schema rule outside JCS |
| ENC-3 null | Allows `null` | Needs a protocol rule on top (ENC-3) |
| ENC-4 Unicode | Lone surrogates must be errors; no normalization | Meets it |
| ENC-5 numbers | Numbers are IEEE-754 doubles, serialized as ECMAScript does; integers outside ±(2^53−1) lose precision, and the RFC advises encoding them as strings | **Does not meet it for int64.** Values outside ±(2^53−1) are silently changed, which would let two implementations read one identity differently |
| ENC-6 canonical form | Members sorted by UTF-16 code units, no whitespace, minimal escaping | Meets it |
| ENC-7 hashing | Designed for hashing and signing | Meets it |
| ENC-8 history | Not applicable; Go's current program bytes are not JCS (it escapes `<`, `>`, `&` and U+2028/2029, and its own field names match case-insensitively) | Needs a new, versioned document type, as ENC-8 requires |
| ENC-9 limits | None | Needs protocol limits |

Conclusion: JCS can be the canonical form only if value integers are not JSON numbers. Decision 0002 adopts JCS with int64 values as typed decimal strings (ENC-10, ENC-16, ENC-17).

## Value and document encoding

**[ENC-10]** A protocol document is I-JSON (RFC 7493) in the canonical form of RFC 8785, with ENC-1 to ENC-9 applied on top. RFC 8785's rules on member ordering (by UTF-16 code units), whitespace and string escaping are the canonical form. A document whose bytes differ from that form is rejected ([ENC-6]). One rule of I-JSON does not apply: I-JSON forbids Unicode noncharacters (U+FDD0 to U+FDEF, and the last two code points of each plane, such as U+FFFF) in strings and member names, and a protocol document MAY contain them, since they are scalar values ([VAL-1]). An implementation MUST accept them, and their canonical form is their UTF-8 bytes, unescaped, as for any other character outside the control range.

**[ENC-16]** *Typed values.* A value ([VAL-1]) is a one-member object whose member name is its type: `{"int": D}`, `{"str": S}` or `{"bool": B}`, where D is a JSON string, S a JSON string and B `true` or `false`. The type is part of the value: `{"int": "5"}` and `{"str": "5"}` are different values, and no implementation may convert one into the other.

**[ENC-17]** *Integer grammar.* D matches `0|-?[1-9][0-9]*` (ASCII digits only) and denotes an integer from −9223372036854775808 to 9223372036854775807. Everything else is rejected with `invalid`, including `-0`, a leading `+`, leading zeros, whitespace, fractions, exponents, digits outside ASCII, and values outside the range. Each integer therefore has exactly one representation.

**[ENC-18]** *Structural integers.* A count, index or other structural integer (an instruction index, a schema's maximum length, a generation, a sequence, an ordinal, an epoch) is a JSON number whose value is an integer from 0 to 2^53−1, written as RFC 8785 serializes it (no fraction, no exponent, no sign). Nothing else in a document is a JSON number.

**[ENC-19]** *Encoding version.* This chapter defines encoding `enc-1`. A document type names the encoding it uses (for a program document, through its `semantics` member). An incompatible change to any rule in this chapter defines a new encoding with a new name; it never changes the meaning of `enc-1` bytes.

The schema of the program document is [schema/program.schema.json](../schema/program.schema.json).

## Identities

**[ENC-20]** *Domain separation.* Every identity hash defined by this protocol is SHA-256 over a domain tag followed by the canonical bytes: `SHA-256(tag ‖ 0x00 ‖ bytes)`, where `tag` is the ASCII string `alan-protocol:` followed by the object type and the encoding, for example `alan-protocol:program:enc-1`. Its text form is `<type>:<encoding>:sha256:<64 lowercase hex digits>`. Two objects of different types, or in different encodings, never share an identity, even if their bytes are equal.

**[ENC-21]** *Historical identities.* An identity that an implementation computed before this specification (for example, the Go runtime's SHA-256 of a program's stored bytes, with no domain tag) keeps its meaning. It is a different kind of identity, never compared with or converted into a protocol identity. Relating the two needs an explicit, versioned format ([ENC-8]).

**[ENC-11]** <a id="program-identity"></a>*Program identity.* The identity of type `program` ([ENC-20]) of the program document's canonical bytes: `program:enc-1:sha256:<hex>`.

**[ENC-12]** <a id="intent-identity"></a>*Intent identity.* The canonical bytes, read as a string, of the array `[subject, generation, sequence, ordinal]`, with the subject a JSON string and the rest structural integers. Example: `["alice",1,3,0]`. This string is what `request` stores in its `dst` variable ([PROG-3]).

**[ENC-13]** <a id="observation-identity"></a>*Observation identity.* The canonical bytes, read as a string, of `["observation", kind, logical_id]`. For an input observation, `logical_id` is the admission's logical identity. For a result observation, kind is `adapter` and `logical_id` is the call's intent identity string.

**[ENC-14]** <a id="external-keys"></a>*External key.* The canonical bytes, read as a string, of `["alan-protocol:external-key:enc-1", namespace, intent_identity]`, where `namespace` is the namespace of the store that made the call ([STATE-1]). The leading tag separates external keys from every other transport identity.

**Note (informative).** Vectors name programs by their logical documents and refer to intents, observations and external keys by their logical parts, never by identity strings, so a vector does not depend on how an implementation computes them. Encoding vectors, which do check bytes and identities, are a separate group.

## Size limits

**[ENC-15]** <a id="size-limits"></a>Limits are of three kinds, and an implementation MUST keep them apart:

| Kind | What it bounds | Who sets it | When exceeded |
| --- | --- | --- | --- |
| *Representation limits* | What a value or field can be at all: the integer range ([ENC-17]), structural integers ([ENC-18]), the disposition (128 bytes, [VAL-6]), the release reason (512 bytes, [EFF-13]) | This specification, for every version | `invalid` |
| *Protocol object limits* | How large or complex one protocol object may be ([ENC-22]) | This specification, per protocol version | `invalid`, or the outcome [ENC-25] gives for objects a step or the world produces |
| *Deployment quotas* | Resources a deployment grants: steps per run operation, number of runs or stores, store size, history length, memory, request rates | The deployment | `resource_exhausted` ([ENC-28]) |

Every conforming implementation MUST accept every object within the protocol object limits, so that an object one implementation accepts is not refused as invalid by another, and MUST reject every object over them, so that an object one implementation rejects is not accepted by another. A deployment quota MUST NOT be lower than a protocol object limit for a single object; it limits totals and rates. A quota never makes a committed object unreadable: a verifier that cannot verify a store within its quotas fails with `resource_exhausted`, never `corrupt`.

**Note (informative).** The values in [ENC-22] are initial engineering choices for protocol version 0.1, approved in decision [0003](../decisions/0003-limits-peer-truthfulness-security.md). They are not empirically established optimal limits. The rationale and the inventory of the Go runtime's limits are in [docs/size-limits-proposal.md](../docs/size-limits-proposal.md). A later protocol version may change them under [ENC-27].

**[ENC-22]** *Protocol object limits, version 0.1.* Every limit is inclusive: an object whose measure equals the limit is within it, and one whose measure is one more is over it. 1 KiB is 1,024 bytes and 1 MiB is 1,048,576 bytes. Each limit applies to each object separately; none is a total over several objects ([ENC-28]).

| Limit | Value | Object | Measure ([ENC-23]) |
| --- | --- | --- | --- |
| Program | 1,048,576 bytes | A program document | Canonical bytes of the whole document |
| Instructions | 32,768 | A program document | Number of elements of `code` |
| Fields per record schema | 128 | Each record schema a program declares (each input obligation's schema, each effect's input and output schema, the output schema) | Number of members of the schema |
| Allowed strings per field | 256 | Each string field type that has `allowed` | Number of elements of `allowed` |
| String field | 65,536 bytes | Each string field type | Its declared `max_bytes`, which MUST be at most 65,536. A string value is checked against `max_bytes` in decoded UTF-8 bytes ([VAL-5]) |
| Payload | 262,144 bytes | Each payload: of an admission, of a request a step makes, of a world's output answer, of a settlement statement | Canonical bytes of the payload object |
| Run data | 1,048,576 bytes | The data of one projection of one run: the initial data given to `create`, and the data of every successor | Canonical bytes of the data object |
| Identifier | 256 bytes | Each identifier ([ENC-24]) | Decoded UTF-8 bytes; at least 1 |
| Nesting depth | 16 | Every protocol document and argument that is a JSON object or array: a program, a payload, run data, a settlement statement | Depth ([ENC-23]) |

**[ENC-23]** *Measures.*

1. *Canonical bytes* are the bytes of the object's canonical `enc-1` encoding ([ENC-10]), including member names, quotation marks, punctuation and escape sequences. A payload is the object from field names to typed values ([ENC-16]), for example `{"email":{"str":"a@b.c"}}`, which is 25 bytes. Run data is the object from variable names to typed values; empty data, `{}`, is 2 bytes. Because canonical bytes include escapes, a string with control characters measures more in canonical bytes than in decoded bytes: one U+0001 is 1 decoded byte and 6 canonical bytes (`\u0001`).
2. *Decoded UTF-8 bytes* are the length of the string's UTF-8 encoding after JSON escapes are decoded, with no escaping and no normalization. `é` (U+00E9) is 2 bytes and `€` (U+20AC) is 3. Code points, UTF-16 code units and grapheme clusters are never the measure.
3. *Depth* is the largest number of containers (JSON objects and arrays) on any path from the document's root to a value, counting the root. A scalar adds nothing. `{}` and `[]` have depth 1; `{"x":{"int":"1"}}` has depth 2.
4. *Counts* (instructions, fields, allowed strings) count elements or members of the decoded document.

**[ENC-24]** *Identifiers.* The identifier limit applies to each of these names, wherever it appears in a program, an argument or a statement: a subject; a store namespace ([STATE-1]); a transport identity and a logical identity given to `admit` or `fence`; an obligation name; the operation given to `admit`; an effect name; a capability name; a variable name; a field name. Each MUST be nonempty and at most 256 bytes. Three things are *derived* identities, computed by the protocol from identifiers that are within the limit, and are exempt from it: an intent identity ([ENC-12]), an observation identity ([ENC-13]) and an external key ([ENC-14]). A transport identity is therefore within the limit when it is at most 256 bytes or when it is an external key, that is, the canonical bytes of an array of three members whose first is the string `alan-protocol:external-key:enc-1`, whose second is an identifier within the limit and whose third is an intent identity whose subject is within the limit; this lets a peer store admit a call under its external key ([EFF-17]). The operation of a result observation is an intent identity and is likewise exempt.

**[ENC-25]** *Where limits are checked, and the outcome.* A protocol object limit is checked when the object enters the protocol, and the result is fixed by where that happens:

| Object enters | Over a limit gives | Recorded |
| --- | --- | --- |
| A program given to `create` ([OP-CREATE-2]); initial run data given to `create`; an identifier in the arguments | `invalid` | Nothing |
| An argument to `admit` (identifiers, payload, depth) | `invalid` ([OP-ADMIT-6]) | Nothing |
| A successor's run data, computed by a step ([STEP-7]) | `step_fault` | Nothing |
| A request payload, computed by a step ([STEP-8]) | `step_fault` | Nothing |
| A world's output answer ([EFF-5]) | Result record with valid false, disposition `schema_invalid` | The result record |
| A settlement statement given to `adopt`, or its payload ([EFF-29]) | `invalid` | Nothing |

A string value longer than its field's `max_bytes` is not a limit violation but a payload that does not satisfy its schema ([VAL-5]); it gives what an unsatisfied schema gives at that point (an admission refused with `schema_invalid`, an ineligible observation, a result record with `schema_invalid`). A result record ([VAL-6]) is derived from a payload within the limit and two runtime fields, and is not itself checked against the payload limit or the field limit.

**[ENC-26]** *Run data is not history.* The run data limit bounds the data of each projection, one at a time. It does not bound the length of a run's history, the number of its observations, calls or entries, the sum of the data of all its projections, or the size of a store. None of these has a protocol limit in version 0.1, and a run may accumulate history for as long as a deployment's quotas allow.

**[ENC-27]** *No retroactive invalidation.* Limits apply when an object enters the protocol. An object committed within the limits of the protocol version of the store's profile stays valid for the life of the store: a later protocol version with lower limits, and a later deployment with lower quotas, never make it invalid, unreadable or `corrupt`. A store is verified against the limits of its own profile's version ([REPLAY-13]). Objects retained in a historical format before this specification are outside these limits altogether ([ENC-8]).

**[ENC-28]** *Exhaustion is not invalidity.* A deployment quota covers totals and rates: the steps of one run operation, the number of runs, stores, observations, calls, history entries or retained statements, the size of a store, memory and request rates. When an operation would exceed one, it fails with `resource_exhausted` and records nothing; the same request may succeed on a deployment with larger quotas or after resources are freed. `resource_exhausted` never states that an object is invalid, never faults a step, and never changes a run's status. A step that a quota prevents from being committed is not a step fault: the run keeps its projection and remains `open`, as it would if the operation had not been called.

**[ENC-29]** <a id="unreachable-limits"></a>*Reachability (informative).* The instruction limit is set below what the program limit allows (decision [0004](../decisions/0004-instruction-limit.md)): 32,768 of the smallest instruction, `{"op":"jump","target":0}`, encode to 819,287 bytes, so the instruction limit decides first for programs of small instructions. The depth limit is a parser-safety bound: a schema-valid version 0.1 document nests at most 6 deep, so within version 0.1 every document over 16 is already invalid by its schema, and no operation vector can tell whether an implementation enforces 16. Deep nesting belongs to the separate encoding vectors.
