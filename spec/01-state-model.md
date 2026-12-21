# 01 State model

The state below is logical. An implementation may represent it in any way, provided the observable state and every clause are as stated.

## Store

**[STATE-1]** A store has a *namespace*: a value chosen when the store is created, unique among stores with overwhelming probability, and never changed. The namespace is part of every [external key](04-effects.md#external-keys).

**[STATE-2]** A store has a *profile*: the protocol version it was created under, and the set of optional features enabled at creation. The features in version 0.1 are `release` ([04](04-effects.md#release)) and `peer_settlement` ([04](04-effects.md#peer-settlement)). The profile never changes.

**[STATE-3]** A store has an *owner epoch*, a positive integer. Creation sets it to 1. Every successful [open](03-operations.md#open) increases it by exactly 1 before any other write of that owner. It never decreases.

**[STATE-4]** At most one owner holds a store open for writing at any time.

## Programs

**[STATE-5]** A program is retained exactly as provided, under its *program identity* ([08](08-encoding.md#program-identity)). A retained program never changes.

## Subjects and runs

**[STATE-6]** A *subject* is a named actor. In version 0.1 every subject has exactly one *run*, its generation 1, created with the store. A run is identified by (subject, generation). A run is bound to one program for its whole life.

**[STATE-7]** A run has a *projection*: its program counter, its data (a map from variable names to [values](02-values-programs.md#values)), and its status, one of `open`, `succeeded` or `failed`. The projection given at creation is the run's *initial projection*, and its status is `open`.

**[STATE-8]** A run has a *sequence*: the number of history entries it has committed. It starts at 0.

## Observations

**[STATE-9]** An *observation* is an immutable record addressed to one run. Its fields are: identity; run; kind (`input` or `adapter` in version 0.1); source; obligation; operation; payload (a map from field names to values). Once recorded, no field of an observation changes.

**[STATE-10]** An observation is *pending* until a history entry of its run consumes it, and *consumed* afterwards. An observation is consumed at most once, and only by a history entry of the run it is addressed to.

## History

**[STATE-11]** A run's *history* is a sequence of entries numbered 1, 2, 3 and so on without gaps. Entry n records: the owner epoch in which it was committed; the observation it consumed, or none; the run's projection after the step (the *successor*); and the intents the step produced, in order.

**[STATE-12]** A history entry, once committed, never changes and is never removed. The run's current projection is the successor of its last entry, or its initial projection if it has none.

## Intents and calls

**[STATE-13]** An *intent* is a request a step makes. In version 0.1 every intent is an *effect request*: the effect name, its capability and a payload. An intent's identity is (subject, generation, sequence, ordinal), where sequence is the history entry that produced it and ordinal is its position among that entry's intents, from 0.

**[STATE-14]** Each effect request has exactly one *call*: the store's record of what has been decided and learned about it. A call's state is described in [chapter 04](04-effects.md#call-states).

## Admissions

**[STATE-15]** An *admission* records one attempt to deliver an input to a run: its transport identity, its logical identity, target subject, obligation, operation, payload, its *attempt epoch* if the delivery carried one ([EFF-4]), and the result (accepted, or refused with a reason). Admissions are keyed by transport identity. An admission never changes.

**[STATE-16]** A *fence* is an admission under a transport identity whose result is `fenced`: it records that nothing was or will be delivered under that key ([04](04-effects.md#fencing)). It has no reason.

## Capability grants

**[STATE-17]** The store records, for each run, the set of capabilities its effect requests may use. It is fixed at creation in version 0.1.

**[STATE-18]** In a store whose profile has `peer_settlement`, the store records a *route* for each capability that reaches a peer store: the peer's namespace, the target subject there and the input obligation it delivers to. A route is the call's *authority scope*: the only peer answer that can settle the call is one from that peer, about that subject and obligation. Routes are fixed at creation in version 0.1.

## Commit positions

**[STATE-19]** Every commit of [PERSIST-1] after create, and only a commit that records something (an idempotent repeat or a failed operation records nothing, except the contest commit of an adopt that fails with `conflict`, [EFF-30]), receives the next *commit position*: 1, 2, 3 and so on across the whole store, without gaps, in the order the commits complete. A commit position is recorded with what the commit records and never changes. *Admission order* is the order of the commit positions of admissions. Timestamps, scheduling, network arrival and physical storage order play no part in it.
