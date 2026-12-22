# ALAN protocol specification

**Version 0.1.1.** Version 0.1.0 was approved by the maintainer on 2026-12-21 ([decision 0005](../decisions/0005-approve-0.1.0.md)). Version 0.1.1 adds one clarification to [ENC-10], on Unicode noncharacters ([decision 0006](../decisions/0006-noncharacters-encoding-vectors.md)); stores and program documents of version 0.1 keep their labels. No normative decision is open. A later change follows the rules for revisions in [chapter 00](00-conventions.md).

| Chapter | Subject |
| --- | --- |
| [00 Conventions](00-conventions.md) | Requirement words, clause IDs, revisions, what conformance means |
| [01 State model](01-state-model.md) | Store, owner epochs, subjects, runs, observations, history, calls |
| [02 Values and programs](02-values-programs.md) | The value domain, program documents and the step function |
| [03 Operations](03-operations.md) | Create, open, close, admit, run, release, fence, adopt, replay, inspect; error classes |
| [04 Effects and unknown outcomes](04-effects.md) | The life of an effect call, what is known and what is not, release and peer settlement |
| [05 Persistence and crash points](05-persistence.md) | What each operation commits atomically, the numbered crash points, recovery |
| [06 Replay and logical corruption](06-replay.md) | What verification checks, what it must reject, the logical corruption operations |
| [07 Invariants](07-invariants.md) | Numbered invariants and where they must hold |
| [08 Encoding](08-encoding.md) | Canonical encoding, identities, hashing and size limits; RFC 8785 evaluation |

## Scope of version 0.1

In scope: one store and its owner; runs of programs over scalar values; input admission; effect calls through declared capabilities; known, refused and unknown outcomes; release of an unknown outcome; settlement of an unknown outcome from a peer store's answer; crash and recovery at numbered points; read-only verification (replay); inspection of the observable state.

Out of scope, each for a later version with its own chapter: composition and invoked templates; messages between runs and terminal notifications; lifecycle operations (retry, cancel, retire, abandon) and generations after the first; request authority and delegation; template admission; list values and collections; continuation slots, dispatch-admission journals and receipt reads; receipt-conflict promotion; program upgrade; sharing store files between implementations (a separate, separately versioned store profile).

## Conformance levels

Version 0.1 defines two levels. An implementation states which it claims.

- **Verifier.** Implements [replay](06-replay.md) and [inspection](03-operations.md#inspect) over the logical state of a store it can read. It never dispatches. For version 0.1 it reads only its own stores, since no store profile exists.
- **Executor.** Everything a verifier does, plus every operation in [chapter 03](03-operations.md), with the crash behavior of [chapter 05](05-persistence.md).

Reading another implementation's store for verification, and resuming execution from another implementation's store, are distinct capabilities. Both belong to a future store profile, and the second requires the first.

## Dependencies on ongoing research

Recorded so the scope can stay fixed. None of these is in version 0.1.

- **Program upgrade (alan-research Phase 5A, research PR #124 and #125).** Version 0.1 binds a run to one program for its whole life ([STATE-6](01-state-model.md)). Phase 5A's design keeps the original program ID as the run's identity and records upgrades as transitions in its history. If adopted, a later protocol version adds a transition record to the state model and to replay. Nothing in version 0.1 should be read as ruling that out.
- **Unknown-outcome theory (monograph §5.3, §6.3–6.5).** The epistemic states of an effect in [chapter 04](04-effects.md) follow the monograph's effect lattice, restricted to one call with no conflicting receipts. The monograph proves properties under stated hypotheses. This specification states requirements and does not import those proofs.
- **Peer settlement (alan-research Phase 4I and 4J).** [Chapter 04](04-effects.md#peer-settlement) takes the answers `admitted`, `refused` and `fenced` and the rule that no answer means "absent" from that work.
