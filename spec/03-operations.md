# 03 Operations

These are the externally visible operations of version 0.1. An operation either completes with a result or fails with one [error class](#error-classes). An operation that fails changes no recorded state unless its clauses say otherwise.

## Create

**[OP-CREATE-1]** `create(profile, programs, runs, grants, routes)` makes a new store with a fresh namespace ([STATE-1]), the given profile, owner epoch 1, the given programs, one run per subject with its program and initial projection, the capability grants, and, if the profile has `peer_settlement`, the routes ([STATE-18]). The creating process is its owner.

**[OP-CREATE-2]** Create fails with `invalid` if any program is not well formed ([PROG-4]), if an initial projection's status is not `open`, its program counter is not an index into the program, or a run names a program that is not provided, or if a program, an initial projection's data or an identifier in the arguments is over a protocol object limit ([ENC-22], [ENC-25]). It fails with `version` if the profile names a protocol version or feature the implementation does not support. A failed create leaves no store.

## Open

**[OP-OPEN-1]** `open(store)` makes the caller the owner. It first verifies the store ([OP-REPLAY-2]); a store that fails verification is not opened, and open fails with the verification's error class. It then increases the owner epoch by 1 ([STATE-3]) and records it.

**[OP-OPEN-2]** Open fails with `locked`, and changes nothing, while an owner holds the store, including when the caller is that owner.

**[OP-OPEN-3]** Open dispatches nothing. Opening never changes a call's state ([EFF-9]).

## Close

**[OP-CLOSE-1]** `close()` ends ownership. Everything the owner recorded before close remains recorded. A result that the external world delivers after close is not recorded by that owner.

## Admit

**[OP-ADMIT-1]** `admit(transport_id, logical_id, target, obligation, operation, payload, attempt)`, where `attempt` is optional and is the dispatch epoch a delivered call carried ([EFF-4]), records an admission ([STATE-15]) and returns its result: `accepted`, or `refused` with one reason from the table below. Reasons are checked in the order listed, and the first that applies is the result.

| Order | Reason | When |
| --- | --- | --- |
| 1 | `target_missing` | No subject `target` exists |
| 2 | `target_closed` | The target run's status is not `open` |
| 3 | `schema_invalid` | The target's program declares no input obligation `obligation`, or `payload` does not satisfy its schema |

**[OP-ADMIT-2]** An accepted admission records, in the same atomic step, one input observation addressed to the target run, with the admission's obligation, operation and payload, source `local`, and the identity derived from `logical_id` ([08](08-encoding.md#observation-identity)).

**[OP-ADMIT-3]** Admission is idempotent per transport identity. If an admission with the same transport identity exists and every other argument is equal, admit returns the recorded result and records nothing new. If any argument differs, admit fails with `conflict` and records nothing. If the recorded admission under that transport identity is a fence ([STATE-16]), admit fails with `fenced`.

**[OP-ADMIT-4]** A refused admission is recorded and stays refused: a later admit with the same arguments returns the same refusal even if the reason no longer holds.

**[OP-ADMIT-5]** If an accepted admission would record an observation whose identity already exists with different content, admit fails with `conflict` and records nothing.

**[OP-ADMIT-6]** Admit fails with `invalid` if `transport_id`, `logical_id` or `target` is empty, any argument is not a valid value of its type, or any argument is over a protocol object limit ([ENC-22], [ENC-24]).

**[OP-ADMIT-7]** Admit applies its checks in this order, and the first that applies decides: `invalid` ([OP-ADMIT-6]); `fenced`, if a fence is recorded under the transport identity; the recorded result or `conflict` ([OP-ADMIT-3]); `conflict` under [OP-ADMIT-5]; then the refusal reasons of [OP-ADMIT-1].

## Run

**[OP-RUN-1]** `run(max_steps)` advances the store until it is *quiescent* or `max_steps` history entries have been committed by this call. While running it repeatedly does the following, in any order consistent with the clauses of [chapter 04](04-effects.md):

- *Step*: picks a ready run ([OP-RUN-2]), computes its step ([STEP-1]) and commits the history entry, the consumption of the observation if any, and the new effect requests, atomically ([PERSIST-2]).
- *Effects*: carries each call forward as [chapter 04](04-effects.md) allows: decide, dispatch, record results, settle.

**[OP-RUN-2]** A run is *ready* when its status is `open` and either its instruction is not `receive` or `await`, or a pending observation eligible for that instruction exists ([STEP-3]).

**[OP-RUN-3]** When more than one pending input observation is eligible for a `receive`, the step consumes the one whose admission comes first in admission order ([STATE-19]). A selective `receive` (one naming an obligation) considers only the eligible observations, so it takes the earliest eligible one even if an earlier, ineligible one is pending.

**[OP-RUN-7]** *Concurrent admission.* Admissions are commits of the single owner, so concurrent admit calls are linearized: each completes at one commit position. Which of two concurrent admit calls is ordered first is not specified, and either order conforms. Once committed, the order is fixed, and every later step, recovery and replay uses the recorded order ([REPLAY-10]).

**[OP-RUN-4]** The store is *quiescent* when no run is ready and no call can advance without the external world or an operator: every call is settled, or is waiting on a result from the world, or is unknown ([EFF-6]).

**[OP-RUN-5]** Run returns the number of steps committed and whether the store is quiescent. A step fault ([STEP-5]) ends the run operation with error class `step_fault` after everything committed before it remains recorded.

**[OP-RUN-6]** Run MUST NOT dispatch a call more than once over the life of the store ([INV-4]), whether within one run operation, across run operations, or across crashes and opens.

## Release

**[OP-RELEASE-1]** `release(call, reason)` resolves one unknown call as described in [EFF-12] to [EFF-15]. It fails with `precondition` when the store's profile lacks `release` or the call does not meet [EFF-12], and changes nothing then.

## Fence

**[OP-FENCE-1]** `fence(key)` answers, for an external key ([EFF-17]) used as a transport identity, as described in [EFF-18], and returns the answer as a settlement statement ([EFF-24]). It is idempotent: repeated calls with the same key give the same answer.

## Adopt

**[OP-ADOPT-1]** `adopt(call, statement)` resolves one unknown call from a peer's settlement statement ([EFF-24]), as described in [EFF-19] to [EFF-27]. It fails with `precondition` when the store's profile lacks `peer_settlement` or the call is not in a state [EFF-19] allows, with `invalid` when the statement is not internally consistent ([EFF-29]) or not applicable to the call ([EFF-25]), and with `conflict` as described in [EFF-22].

## Replay

**[OP-REPLAY-1]** `replay(store, anchor)`, with `anchor` optional ([REPLAY-11]), verifies a store without owning it and without changing it ([chapter 06](06-replay.md)). It returns `accepted` with a report ([REPLAY-8]), or fails with `corrupt` or `version`.

**[OP-REPLAY-2]** Open verifies the store by the same rules as replay.

## Inspect

**[OP-INSPECT-1]** `inspect(store)` returns the observable state, read-only. It needs no ownership and works while the store has no owner or another owner:

- each run: identity, status, program counter, data, sequence, and *waiting*: for an open run whose instruction is `receive` or `await`, that instruction's kind and what it waits for, otherwise none;
- each observation: identity, run, kind, obligation, operation, payload, and whether it is pending or consumed and by which entry;
- each call: intent identity, effect, capability, payload, state ([EFF-1]), the owner epoch of its dispatch record if any, its settlement and result record if any, a release's reason, the statement an adoption recorded ([EFF-27]), whether the call is *contested* ([EFF-30]) and the conflicting statements retained for it;
- each admission: transport identity, result (`accepted`, `refused` or `fenced`) and, for a refusal, the reason;
- each admission's and settlement's commit position ([STATE-19]);
- the owner epoch, the profile and the routes.

## Error classes

**[OP-ERR-1]** Every failed operation reports exactly one of these classes. Implementations MAY add detail, but a vector compares only the class.

| Class | Meaning |
| --- | --- |
| `invalid` | An argument or protocol object is malformed, not allowed, over a representation or protocol object limit, or not applicable ([ENC-15], [EFF-25]) |
| `conflict` | The arguments contradict something already recorded under the same identity |
| `fenced` | An admission under a fenced key |
| `precondition` | The operation is not allowed in the current state |
| `locked` | Another owner holds the store |
| `resource_exhausted` | A deployment quota is exhausted; the request may be valid ([ENC-15]) |
| `step_fault` | A step could not be computed ([STEP-5]) |
| `corrupt` | Recorded state is inconsistent ([chapter 06](06-replay.md)) |
| `version` | An unsupported protocol version, program semantics or feature |
