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
| Output payload that does not satisfy the output schema, or that is over the payload limit or the depth limit ([ENC-22]) | valid false, disposition `schema_invalid` |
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

Which fields a statement must and must not carry for each answer is fixed by [EFF-29].

**[EFF-25]** *Applicability.* A statement applies to a call only when all of these hold. A statement that fails any of them is rejected with `invalid`, and adopt records nothing.

1. *Key.* `key` equals the call's external key ([EFF-17]). This binds the statement to this store's namespace and to the call's intent identity.
2. *Issuer.* `issuer` equals the peer namespace of the route of the call's capability ([STATE-18]). A call whose capability has no route cannot be adopted (`precondition`).
3. *Scope.* For `admitted` and `refused`, `subject` and `obligation` equal the route's target subject and obligation.
4. *Attempt.* For `admitted`, `attempt` is present and equals the call's dispatch-record owner epoch. A statement about an admission that carries another attempt epoch, or none, is *stale* or unrelated and is rejected.
5. *Payload.* For `admitted`, `payload` satisfies the effect's output schema.

**[EFF-26]** *Authenticity.* The store MUST have evidence that the statement was made by the store named in `issuer`. How it obtains that evidence (a call made in the same trusted process, an authenticated channel, a signature) is outside version 0.1 and is not part of conformance. Authenticity is necessary but not sufficient: an authentic statement that fails [EFF-25] is rejected.

**[EFF-19]** A call may be adopted only when the store's profile has `peer_settlement`, the call is `unknown` or is already settled by adoption ([EFF-22]), and its dispatch record's owner epoch is less than the current owner epoch. Otherwise adopt fails with `precondition`. Internal consistency ([EFF-29]) and then applicability ([EFF-25]) are checked after these conditions.

**[EFF-20]** Adopting an applicable `admitted` statement with payload *p* settles the call with settlement `adopted`: valid true, disposition `validated`, the fields of *p*.

**[EFF-21]** Adopting an applicable `refused` or `fenced` statement settles the call with settlement `adopted`: valid false, disposition `peer_not_applied`, every output field at its typed default.

**[EFF-22]** The first adoption wins. Adopting an equal statement again returns the recorded result and records nothing. Adopting a different applicable statement for a call settled by adoption fails with `conflict`, makes the call contested and is retained as [EFF-30] requires; it never replaces the settlement. A statement that is not applicable, or not internally consistent, fails with `invalid`, also for a call already settled by adoption.

**[EFF-23]** Release and adoption are exclusive. Adopting a released call fails with `precondition`, and releasing an adopted call fails with `precondition` ([EFF-16]).

**[EFF-27]** The adoption commit records the statement it adopted ([PERSIST-1]), and inspection shows it with the call.

## Peer truthfulness

Decision [0003](../decisions/0003-limits-peer-truthfulness-security.md) makes peer truthfulness an explicit assumption of protocol version 0.1. This section says what the adopting store checks, what it assumes, and what fails when the assumption does not hold.

**[EFF-28]** *Four properties of a statement.* A settlement statement can have four separate properties. The first three are checked; the fourth is assumed.

| Property | Meaning | How it is established |
| --- | --- | --- |
| *Authenticity* | The store named in `issuer` made the statement | Required, by means outside version 0.1 ([EFF-26]) |
| *Applicability* | The statement is about this call, from the route's peer, in the route's scope, for this attempt ([EFF-25]) | Checked by adopt |
| *Internal consistency* | The statement's fields agree with each other and with the protocol's limits ([EFF-29]) | Checked by adopt |
| *Truthfulness* | What the statement says is what the issuer has durably recorded under `key`, and will go on recording | **Assumed.** Not checkable from the adopting store's evidence |

Verifying authenticity, applicability and internal consistency does not establish truthfulness. An authentic, applicable, internally consistent statement can be false.

**[EFF-29]** *Internal consistency.* A statement is internally consistent only when all of these hold; otherwise adopt fails with `invalid` and records nothing:

1. For `admitted`: `subject`, `obligation`, `payload` and `attempt` are all present.
2. For `refused`: `subject` and `obligation` are present, and `payload` and `attempt` are absent.
3. For `fenced`: `subject`, `obligation`, `payload` and `attempt` are all absent.
4. `issuer`, `key`, `subject` and `obligation` are identifiers within the limit, or for `key` an external key ([ENC-24]); `payload`, if present, is within the payload and depth limits ([ENC-22]); `attempt`, if present, is a structural integer of at least 1 ([ENC-18]).

**[EFF-30]** *Locally detectable contradictions.* The adopting store's retained evidence about a call is its intent, its dispatch record (with the attempt epoch), its settlement with the adopted statement ([EFF-27]), any late result ([EFF-11]) and any retained conflicting statement. A contradiction that this evidence shows MUST NOT be ignored:

1. A statement that contradicts the call's own dispatch record (another attempt epoch, another key) is rejected with `invalid` ([EFF-25]).
2. An applicable, internally consistent statement that differs from the adopted statement is rejected with `conflict` ([EFF-22]). Two statements are equal when every member is equal ([EFF-24]; values by [VAL-2], payloads member by member) and differ otherwise. The store MUST retain the first differing statement with the call, in one commit that also marks the call *contested* ([PERSIST-1]), even though adopt returns `conflict`; a later attempt with a statement equal to a retained one records nothing new; it MAY retain later ones, within its quotas. If a quota prevents retaining the first, adopt fails with `resource_exhausted` and records nothing ([ENC-28]).
3. A late result that the store retains for a call settled by adoption, and that disagrees with the adopted result (an output when the adopted result is `peer_not_applied`, or a different output), also makes the call contested.

Contested is permanent. It never changes the call's settlement or result record ([INV-8]); it is shown by inspect ([OP-INSPECT-1]) and counted by replay ([REPLAY-8]). Version 0.1 does not resolve a contest: an implementation MUST NOT settle it automatically by preferring the later statement, by re-dispatching, or by discarding either side. The truthfulness assumption is a premise of the guarantees below, never a reason to disregard evidence against a particular statement.

**[EFF-31]** *Guarantees that do not depend on truthful peers.* Whatever any peer states, a conforming store keeps every invariant of [chapter 07](07-invariants.md) over its own state and its own external effect trace. In particular: each of its calls is dispatched at most once ([INV-4]); no call is settled by an adoption whose statement is not authentic, applicable and internally consistent ([INV-15]); a call has one settlement, which never changes ([INV-8]); a contradiction its retained evidence shows is rejected and made visible ([EFF-30]); and replay detects modification of its committed records within the threat model of [REPLAY-12].

**[EFF-32]** *Guarantees conditional on truthful peers.* These hold only if every statement the store adopts is truthful:

| Guarantee | What can fail if a peer's statement is false |
| --- | --- |
| An adopted `validated` result reflects an admission the peer actually holds under the call's key, with that payload | The run continues on a payload the peer never received: a fabricated delivery |
| An adopted `peer_not_applied` result means the delivery was not, and will never be, applied at the peer | *False fencing*: the delivery was applied. A program that reacts to `peer_not_applied` by making a new call (a retry) causes the effect to happen twice across the two stores. Each store's own invariants still hold, because the retry is a different call with its own intent and its own external key |
| Settlement at the two stores stays consistent over time: the peer never later accepts under a key it stated was fenced or refused | The peer's own fence permanence ([INV-13]) fails, for example after the peer is rolled back; the adopting store's settlement then disagrees with the peer's state |

Cross-store at-most-once application of a peer delivery is therefore conditional on truthfulness. The adopting store's evidence cannot establish it in version 0.1.

**[EFF-33]** *Honest faults and dishonesty.* A false statement can come from a dishonest peer or from an honest peer with a fault. The protocol treats them alike at the adopting store, which cannot tell them apart, but it places these obligations on every conforming peer, so that an honest peer's faults do not produce false statements:

| Situation | Obligation of a conforming peer, and what the adopting store sees |
| --- | --- |
| The peer crashes | A statement is made only from committed state, and a fence is committed before its statement is returned ([EFF-18]). A crash therefore never makes an earlier statement false. A statement lost in a crash was never adopted |
| The adopting store holds a stale statement (from an earlier attempt, or about another call) | Rejected by applicability ([EFF-25]). A `fenced` statement cannot go stale, because the fence prevents every later admission under the key |
| The peer's store is corrupted | The peer verifies its store on open ([OP-OPEN-1]) and makes no statement from a store that fails verification. A corruption that verification does not detect, such as a coordinated rewrite without a trust anchor ([REPLAY-12]), can produce a false statement, which the adopting store cannot distinguish from dishonesty |
| The peer is rolled back (restored from a backup or an earlier copy) | A peer MUST NOT make statements from a store that has been rolled back past a statement it already made. Doing so, even unintentionally, violates truthfulness |
| The peer has an implementation defect | Not detectable by the adopting store. Conformance vectors are the defence; a defect that produces a false statement violates truthfulness |
| The peer is dishonest | Outside the guarantees of [EFF-32]. Only the contradictions of [EFF-30] are detected |

**[EFF-34]** *The false-fencing counterexample.* The vector `peer/false-fence-counterexample` is retained as an explicit counterexample to cross-store at-most-once application. Store B admits a delivery for store A's call, then store A adopts a false `fenced` statement attributed to B, settles the call as `peer_not_applied`, and its program retries with a second call, which B also receives. Every invariant of chapter 07 holds at A throughout, and the effect is applied twice. When B's true statement later reaches A, A rejects it with `conflict` and marks the call contested ([EFF-30]); it does not and cannot undo the second delivery.

**Note (informative).** Version 0.1 does not include Byzantine fault tolerance, distributed consensus or cryptographic attestation of peer state, and conformance does not require them. Independently verifiable peer-state evidence, which would let an adopting store check a statement against something other than the peer's word (for example a signed, anchored record of the peer's admissions), is a possible future research direction and is not part of this protocol. The truthfulness assumption corresponds to the trusted-peer assumption of alan-research Phase 4I.
