# 04 Effects and unknown outcomes

This chapter separates two things that are easy to confuse:

- the **external outcome** of a call: what the external world actually did, which the store may never learn; and
- the store's **knowledge** of that outcome: the call state below, which is all an implementation can act on.

A vector scripts the first and checks the second. An implementation MUST NOT treat its knowledge as if it were the external outcome.

## Call states

**[EFF-1]** Every call ([STATE-14]) is in exactly one of these states. The state is part of the observable state ([OP-INSPECT-1]).

| State | Meaning |
| --- | --- |
| `requested` | The intent is committed. Nothing has been decided about it yet. |
| `dispatched` | A dispatch record ([EFF-3]) is committed. No result is recorded, and the owner that committed the dispatch record still holds the store and has not learned that the outcome is unknown. |
| `unknown` | A dispatch record is committed and no result is recorded, and either the external world answered that it cannot tell ([EFF-5]), or the owner that committed the dispatch record no longer holds the store (it closed or crashed), or the dispatch record's owner epoch is less than the current owner epoch. |
| `settled` | A result record is committed ([EFF-7]). Its *settlement* says how: `world`, `denied`, `duplicate`, `released` or `adopted`. |

A call never leaves `settled`. No transition goes back to `requested` or from `unknown` to `dispatched`.

**[EFF-2]** *Decision.* Before a `requested` call is dispatched, the owner decides it, in this order:

1. If the run's capability grants ([STATE-17]) do not include the call's capability, the call is settled with settlement `denied`: valid false, disposition `grant_denied`.
2. If the store's profile has `release` and the call is a duplicate of a released call ([EFF-15]), the call is settled with settlement `duplicate`: valid false, disposition `unresolved_duplicate`.
3. Otherwise the call may be dispatched ([EFF-3]).

A call settled by decision is never dispatched, and the external world sees nothing of it.

**[EFF-3]** *Dispatch record.* Before the external world is asked to perform a call, the owner records a *dispatch record* for it, carrying the current owner epoch. The call is `dispatched` from that commit. A call has at most one dispatch record, ever. Asking the world to perform a call without its dispatch record committed first is forbidden ([INV-5]).

**[EFF-4]** *Dispatch.* With the dispatch record committed, the owner asks the external world to perform the call, once, passing the effect, the capability, the payload, the call's [external key](#external-keys) and its *attempt epoch*, the owner epoch of its dispatch record. The world's answer, if it gives one, is received by the same run operation before that operation returns; a conformance harness's scripted world answers at once. This is the only point at which the protocol sends anything to the world.

**[EFF-5]** *The world's answer.* The world answers a dispatch with one of the following. The store classifies it as shown; this classification is the result record's `valid` and `disposition` ([VAL-6]).

| World answer | Result record |
| --- | --- |
| Output payload that satisfies the effect's output schema | valid true, disposition `validated`, the payload's fields |
| Output payload that does not satisfy the output schema | valid false, disposition `schema_invalid` |
| A known failure with disposition *d*, where *d* is a nonempty string of at most 128 bytes and not a reserved disposition ([EFF-8]) | valid false, disposition *d* |
| A known failure whose disposition is empty, longer than 128 bytes, or reserved | valid false, disposition `protocol_invalid` |
| *Cannot tell*: the world cannot say whether the call was applied | No result. The call becomes `unknown`. |

A result record from a world answer has settlement `world`. Every result record with valid false has every output field at its typed default ([VAL-6]), whatever the world sent.

**[EFF-6]** *Unknown is kept.* An implementation MUST NOT automatically dispatch an `unknown` call again, and MUST NOT record a result for it that did not come from the world's answer to its one dispatch, a [release](#release) or an [adoption](#peer-settlement). An `unknown` call with no such result stays `unknown` for the life of the store. The run that awaits it stays waiting.

**[EFF-7]** *Settlement.* Recording a result record and recording the run's *result observation* for the call are one atomic step ([PERSIST-4]). The result observation is addressed to the run that made the request, with kind `adapter`, source the call's capability, obligation the effect name, operation the intent identity as a string ([08](08-encoding.md#intent-identity)), and payload the result record. Its identity is in [08](08-encoding.md#observation-identity). A call has at most one result observation.

**[EFF-8]** The *reserved dispositions* are `validated`, `schema_invalid`, `protocol_invalid`, `grant_denied`, `unresolved_duplicate`, `released_unknown` and `peer_not_applied`. Only this specification assigns them.

**[EFF-9]** Opening a store, recovering from a crash and replaying a store change no call's recorded state. A `dispatched` call whose dispatch record carries an earlier owner epoch is `unknown` after an open because of the rule in [EFF-1], not because anything was written.

**[EFF-10]** *External effect trace.* The *external effect trace* is the ordered list of dispatches the external world received: for each, the external key, effect, capability and payload. A vector scripts what the world answers to each dispatch and whether the world applied it. The trace and the world's applied set are not part of the store, and the store's call states MUST be consistent with them as follows: every call the world received has a dispatch record; every call whose result has settlement `world` has the result the world answered.

**[EFF-11]** *Late results.* A world answer that arrives for a call that is already settled, or for a call whose owner closed or crashed before it was recorded, does not change the call. If it arrives while the store is owned and the call is settled by release or adoption, the implementation MAY retain it as a *late result*. A late result is never consumed and never changes a settlement.

## External keys

**[EFF-17]** A call's *external key* is defined in [ENC-14](08-encoding.md#external-keys): it combines this store's namespace and the call's intent identity. It identifies the call across stores. A peer store that receives the call as an admission uses the external key as the admission's transport identity, and nothing else is required to connect the two.

## Fencing

**[EFF-18]** `fence(key)` on a store, where `key` is any valid transport identity (in practice a call's external key), answers whether the store will ever accept an admission under transport identity `key`, and makes the answer permanent:

- If an accepted admission is recorded under `key`, the answer is `admitted`, with that admission's payload and attempt epoch.
- If a refused admission is recorded under `key`, the answer is `refused`.
- If a fence is recorded under `key`, the answer is `fenced`.
- Otherwise the store records a fence under `key` ([STATE-16]) and answers `fenced`.

The answer is returned as a settlement statement ([EFF-24]) about the admission or fence under `key`.

There is no answer meaning "absent". After a fence, every admit under `key` fails with `fenced` ([OP-ADMIT-3]).

## Release

Release is an operator's statement that the store will stop waiting for an unknown call. It claims nothing about what the world did.

**[EFF-12]** A call may be released only when the store's profile has `release`, the call is `unknown`, and its dispatch record's owner epoch is less than the current owner epoch.

**[EFF-13]** Release settles the call with settlement `released`: valid false, disposition `released_unknown`, every output field at its typed default. It records the release's reason (a string of at most 512 bytes) with the settlement, and inspection shows it with the call.

**[EFF-14]** Release does not say whether the world applied the call, and no later state of the store may claim that it did or did not. A world answer for a released call is a late result ([EFF-11]).

**[EFF-15]** A call is a *duplicate of a released call* when it is made by the same run, by a history entry later than the one current when the release was recorded, with the same effect, capability and an equal payload as the released call. A duplicate is settled by decision ([EFF-2]) and never dispatched.

**[EFF-16]** Release of a call that is already settled fails with `precondition`.

## Peer settlement

Peer settlement resolves an unknown call from a statement by the peer store that would have received it, obtained by `fence` on that peer with the call's external key. A statement can be authentic and still not apply to the call: it may concern another call, another peer, another subject, or another attempt. This section makes applicability a checked requirement, separately from authenticity.

**[EFF-24]** *Settlement statement.* A settlement statement has these fields:

| Field | Meaning |
| --- | --- |
| `issuer` | The namespace of the peer store that made the statement |
| `key` | The transport identity the statement is about |
| `subject`, `obligation` | The target subject and obligation of the admission under `key`; absent for `fenced` |
| `answer` | `admitted`, `refused` or `fenced` |
| `payload` | For `admitted`, the admission's payload |
| `attempt` | For `admitted`, the attempt epoch the admission recorded; absent if it recorded none, in which case [EFF-25] rejects the statement |

**[EFF-25]** *Applicability.* A statement applies to a call only when all of these hold. A statement that fails any of them is rejected with `invalid`, and adopt records nothing.

1. *Key.* `key` equals the call's external key ([EFF-17]). This binds the statement to this store's namespace and to the call's intent identity.
2. *Issuer.* `issuer` equals the peer namespace of the route of the call's capability ([STATE-18]). A call whose capability has no route cannot be adopted (`precondition`).
3. *Scope.* For `admitted` and `refused`, `subject` and `obligation` equal the route's target subject and obligation.
4. *Attempt.* For `admitted`, `attempt` is present and equals the call's dispatch-record owner epoch. A statement about an admission that carries another attempt epoch, or none, is *stale* or unrelated and is rejected.
5. *Payload.* For `admitted`, `payload` satisfies the effect's output schema.

**[EFF-26]** *Authenticity.* The store MUST have evidence that the statement was made by the store named in `issuer`. How it obtains that evidence (a call made in the same trusted process, an authenticated channel, a signature) is outside version 0.1 and is not part of conformance. Authenticity is necessary but not sufficient: an authentic statement that fails [EFF-25] is rejected.

**[EFF-19]** A call may be adopted only when the store's profile has `peer_settlement`, the call is `unknown` or is already settled by adoption ([EFF-22]), and its dispatch record's owner epoch is less than the current owner epoch. Otherwise adopt fails with `precondition`. Applicability ([EFF-25]) is checked after these conditions.

**[EFF-20]** Adopting an applicable `admitted` statement with payload *p* settles the call with settlement `adopted`: valid true, disposition `validated`, the fields of *p*.

**[EFF-21]** Adopting an applicable `refused` or `fenced` statement settles the call with settlement `adopted`: valid false, disposition `peer_not_applied`, every output field at its typed default.

**[EFF-22]** The first adoption wins. Adopting an equal statement again returns the recorded result and records nothing. Adopting a different applicable statement for a call settled by adoption fails with `conflict`; the implementation MAY retain it, and it never replaces the settlement. A statement that is not applicable fails with `invalid`, also for a call already settled by adoption.

**[EFF-23]** Release and adoption are exclusive. Adopting a released call fails with `precondition`, and releasing an adopted call fails with `precondition` ([EFF-16]).

**[EFF-27]** The adoption commit records the statement it adopted ([PERSIST-1]), and inspection shows it with the call.

**Note (informative).** The protocol checks that a statement applies to the call, and requires evidence that it is authentic. It cannot check that the peer told the truth or never rolled back; a truthful peer is an assumption, as in alan-research Phase 4I.
