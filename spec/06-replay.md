# 06 Replay and logical corruption

Replay verifies that a store's recorded state is one the protocol could have produced. It changes nothing and sends nothing.

## What replay checks

**[REPLAY-1]** Replay reads the store and MUST NOT change it, dispatch anything, or record a result ([INV-9]). It may run while another owner holds the store open, and it does not increase the owner epoch.

**[REPLAY-2]** For each run, replay recomputes the run from its initial projection: for each history entry n in order, it applies the step function ([STEP-1]) to the program, the projection after entry n−1, the observation entry n consumed, and the sequence n. The successor and the intents it computes MUST equal those recorded in entry n. Any difference is `corrupt`.

**[REPLAY-3]** Each observation an entry consumed MUST exist, be addressed to that run, be eligible for the instruction at which it was consumed ([STEP-3]), and be consumed by no other entry. An entry at `receive` or `await` with no observation, or an entry at another instruction with one, is `corrupt`.

**[REPLAY-4]** Every recorded intent MUST be produced by the entry its identity names, and every intent an entry produces MUST be recorded with a call. An intent row that is missing, added or altered is `corrupt`.

**[REPLAY-5]** Every call's recorded state MUST be one [chapter 04](04-effects.md) allows: a result only with a dispatch record or a settlement by decision, release or adoption; at most one dispatch record; at most one settlement; a result observation equal to the one [EFF-7] prescribes for the result record; a release only under the conditions of [EFF-12] as recorded; an adoption only under [EFF-19]. Any other state is `corrupt`.

**[REPLAY-6]** Every accepted admission MUST have its input observation ([OP-ADMIT-2]), and every input observation MUST have an accepted admission. A refused admission or a fence MUST have no observation.

**[REPLAY-7]** Every retained program MUST be well formed ([PROG-4]) and its identity MUST equal the identity computed from its encoding ([08](08-encoding.md#program-identity)). A store whose profile or program semantics names a version the implementation does not support fails with `version`, not `corrupt`.

**[REPLAY-8]** A replay that finds nothing wrong returns `accepted` and a *report*: for each run, its identity, status, sequence and the program identity ([ENC-11]); the number of observations, consumed and pending; the number of calls in each state; and the number of *contested* calls ([EFF-30]). A report that omits the contested count means zero. A vector compares the report field by field.

**[REPLAY-9]** *Integrity of committed state.* Replay MUST detect a modification of any committed observation, whether or not an entry has consumed it, and of any other committed record, whether or not re-execution reads it. Detection must not depend on whether the record lies on an execution path. To make this possible, every store keeps an *integrity record*: for each commit in commit-position order, a digest of exactly what the commit recorded, chained to the digest before it. Its *head* is the digest of the last commit. The form of the digests and chain is implementation-defined in version 0.1 (a future store profile fixes it); its coverage is not: it covers every record of [PERSIST-1].

**[REPLAY-10]** *Order.* Replay checks that commit positions run without gaps, that each history entry at `receive` consumed, among the input observations eligible for that `receive` and pending when the entry was committed (admitted at a lower commit position and not yet consumed), the one with the lowest commit position ([OP-RUN-3]). A violation is `corrupt`.

**[REPLAY-11]** *Trust anchors.* `replay(store, anchor)` MAY be given an *anchor*: a commit position and an integrity head that the caller obtained earlier from this implementation and kept outside the store. With an anchor, replay additionally fails with `corrupt` unless the store's integrity record at that position has that head.


**[REPLAY-13]** *Limits.* Replay checks every committed object against the protocol object limits of the protocol version named by the store's profile ([ENC-27]), applied as [ENC-25] applies them when the object enters (a result record, which is derived, is not checked against the payload or field limit); an object over them could not have been committed by a conforming implementation and is `corrupt`. Replay never checks a committed object against another version's limits or against a deployment quota. A verifier whose own quotas are too small for the store fails with `resource_exhausted` ([ENC-15]).

## Threat model

**[REPLAY-12]** What replay detects depends on what is trusted. Implementations and their documentation MUST NOT claim more than this table.

| Change to the store | Without an anchor | With an anchor at position *n* |
| --- | --- | --- |
| Accidental corruption, or an edit of records that does not also rewrite the integrity record consistently | Detected (`corrupt`) | Detected |
| A coordinated rewrite of records and integrity record together, by a writer with full access to the store | **Not detected.** Without a trust anchor the store is only self-consistent | Detected if it changes any commit at or before *n* |
| Rollback of the whole store to an earlier consistent state | Not detected | Detected if the rollback goes before *n* |
| Changes after position *n* that are consistent | Not detected | Not detected |

Replay is *corruption detection*. It is *tamper resistance* only with respect to an anchor, and only for what the anchor covers. An anchor is only as trustworthy as the place it was kept.

## Logical corruption operations

A negative vector corrupts a store with one of the operations below and expects replay (and open) to fail with `corrupt`. The operations act on the logical state of [chapter 01](01-state-model.md), so they mean the same for every implementation. Each implementation's harness maps them onto its own representation. Physical damage, such as a torn page or a bad file header, is not a logical operation: it belongs to implementation tests and to a future store profile.

**[CORRUPT-1]** The operations are:

| Operation | Arguments | Change | Detected by |
| --- | --- | --- | --- |
| `set_successor_field` | run, entry, variable, value | Change one data variable of a recorded successor | REPLAY-2 |
| `set_successor_pc` | run, entry, pc | Change a recorded successor's program counter | REPLAY-2 |
| `delete_entry` | run, entry | Remove a history entry (the last one, so numbering stays without gaps) | REPLAY-2, REPLAY-3 or REPLAY-4 |
| `set_consumed_payload_field` | observation, field, value | Change one payload field of a consumed observation | REPLAY-2 or REPLAY-3 |
| `consume_twice` | observation, run, entry | Record a second consumption of an observation | REPLAY-3 |
| `delete_intent` | intent | Remove a recorded intent and its call (dispatch record, result record); observations are untouched | REPLAY-4 |
| `set_intent_payload_field` | intent, field, value | Change one payload field of a recorded intent | REPLAY-4 |
| `add_result_without_dispatch` | intent, result record | Record a world result for a call with no dispatch record | REPLAY-5 |
| `add_second_dispatch_record` | intent, epoch | Record a second dispatch record for a call | REPLAY-5 |
| `delete_input_observation` | observation | Remove an accepted admission's input observation | REPLAY-6 |
| `set_program_instruction` | program, index, instruction | Change one instruction of a retained program, keeping its recorded identity | REPLAY-7 |
| `set_pending_payload_field` | observation, field, value | Change one payload field of an observation no entry has consumed | REPLAY-9 |
| `set_admission_payload_field` | transport identity, field, value | Change one payload field of a recorded admission (and of its observation, consistently) | REPLAY-9 |
| `swap_admission_order` | two transport identities | Exchange the commit positions of two admissions | REPLAY-9, REPLAY-10 |

**[CORRUPT-2]** A vector using a corruption operation names the clause it expects to detect it, and expects error class `corrupt` from both replay and open. It does not expect a particular message or a particular first failing check.

**[CORRUPT-3]** An implementation that cannot represent a corrupted state at all (for example, because its storage rejects a second dispatch record) satisfies the vector if its harness reports that the operation cannot be applied. The harness MUST NOT report that for an operation its representation could hold.
