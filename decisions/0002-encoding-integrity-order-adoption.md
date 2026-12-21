# 0002 Encoding, integrity, input order and adoption

- **Date:** 2026-12-21, 13:51 UTC
- **Decided by:** the maintainer (Jake), in the ALAN project thread for ALN-120
- **Status:** Decided (ND-1, ND-2, ND-3, ND-4, ND-6). ND-5 is directed but its numbers await approval.
- **Context:** the open decisions ND-1 to ND-6 of specification 0.1.0-draft.2, with the author's recommendations.

## Decisions

1. **Encoding (ND-1).** RFC 8785 is the canonical JSON foundation, with explicitly typed int64 values encoded as canonical decimal strings. The specification states the integer grammar, range, type distinction, Unicode validity, duplicate-key rejection and canonicalization rules, and rejects ambiguous representations. Newly defined identity hashes have explicit encoding versioning and domain separation. Historical format semantics and identities are preserved.
2. **Non-canonical input (ND-2).** Rejected at the protocol boundary. Authoring tools may normalize source representations before submission, but the runtime must not silently normalize protocol objects whose canonical bytes establish identity.
3. **Observation integrity (ND-3).** Replay must detect modifications to committed observations whether or not they have been consumed. Integrity must not depend on execution-path relevance. The specification states the trusted integrity reference and the threat model, distinguishes corruption detection from adversarial tamper resistance, and does not claim detection of arbitrary coordinated modification without an appropriate trust anchor.
4. **Input ordering (ND-4).** Pending inputs are consumed in durable admission order; a selective receive takes the earliest eligible input. Admission order is defined by committed logical ordering, not timestamps, scheduling, network arrival or incidental physical storage order. The specification states concurrent admission behavior and deterministic replay.
5. **Size limits (ND-5).** Representation limits, versioned protocol object limits and deployment-specific resource quotas are kept separate. The existing Go limits are inventoried, and concrete numbers are proposed with rationale, interoperability implications and resource-exhaustion considerations. Invalid protocol objects and operational resource exhaustion have distinct error classes. The numbers come back for approval; none is chosen arbitrarily or inherited silently from an implementation.
6. **Peer settlement adoption (ND-6).** An adopted settlement must be verifiably bound to the original effect key, including the relevant identity, namespace and authority scope. Authenticity alone is insufficient; applicability to the specific outstanding obligation must also be established. The specification states the required evidence and the rejection behavior, independently of any cryptographic or storage mechanism. Negative vectors cover mismatched keys, incorrect authority scopes, stale settlements and authentic but inapplicable answers.

## Authorization

Specification and conformance-vector work only. No runtime implementation, encoding migration, store schema change or Python porting.

## Where it is applied (0.1.0-draft.3)

| Decision | Clauses |
| --- | --- |
| 1 | ENC-10, ENC-16 to ENC-21, ENC-11 to ENC-14 |
| 2 | ENC-6 |
| 3 | REPLAY-9, REPLAY-11, REPLAY-12, PERSIST-9, CORRUPT-1 (new operations) |
| 4 | STATE-19, OP-RUN-3, OP-RUN-7, REPLAY-10, INV-14 |
| 5 | ENC-9, ENC-15, OP-ERR-1 (`resource_exhausted` replaces `limit`), STEP-7; numbers in [docs/size-limits-proposal.md](../docs/size-limits-proposal.md) |
| 6 | STATE-18, EFF-4, EFF-18, EFF-19 to EFF-27, OP-ADOPT-1, OP-FENCE-1, INV-15 |
