# Protocol decisions

Each decision records what was decided, by whom, when, and why. Normative decisions are the maintainer's ([review procedure](../review/PROCEDURE.md#authority)). A decision is never edited after it is recorded; a later decision may supersede it and says so.

| ID | Title | Date | Status |
| --- | --- | --- | --- |
| [0001](0001-protocol-foundations.md) | Protocol foundations: interoperability, encoding requirements, repository, scope, review | 2026-12-21 | Decided |

## Open normative decisions

Clauses marked **[pending ND-n]** bind nothing until ND-n is decided, and no approved vector may depend on them ([CONV-4](../spec/00-conventions.md)).

### ND-1 Canonical encoding

Which encoding satisfies [ENC-1 to ENC-9](../spec/08-encoding.md).

- **A (recommended).** I-JSON canonicalized by RFC 8785, with value integers as decimal strings in a typed wrapper and structural integers as JSON numbers up to 2^53−1. Uses an existing standard with implementations in many languages, keeps documents readable, and avoids the double-precision problem by never putting an int64 in a JSON number.
- **B.** RFC 8785 with a protocol rule that JSON numbers are exact int64. Simpler documents, but off-the-shelf JCS libraries would then be wrong for large integers, which is the failure the governing invariant forbids.
- **C.** A different canonical form, such as deterministic CBOR (RFC 8949 §4.2.1). Handles int64 natively, but is binary and harder to review by eye, and the vectors and review records are JSON.

Affects ENC-10 to ENC-14.

### ND-2 Non-canonical input

Whether an implementation rejects a valid but non-canonical document with `invalid` (recommended: then bytes, identity and interpretation correspond one to one, and no implementation's canonicalizer becomes part of identity), or canonicalizes it on input and computes the identity from the canonical form. Affects ENC-6.

### ND-3 Edits to unconsumed observations

Whether replay must detect a change to the payload of a pending observation ([REPLAY-9]). Replay by re-execution cannot see such an edit, because no entry read it. Recommended: yes, and require some integrity record covering every recorded observation (the Go runtime's admission log, formats 110 to 119, is one way) without fixing its form in version 0.1. Affects REPLAY-9 and the negative vectors for it.

### ND-4 Order of pending inputs

Which eligible pending observation a `receive` consumes when there are several ([OP-RUN-3]). Recommended: the one admitted first. The Go runtime currently consumes the one with the smallest observation identity, which depends on the encoding of identities. Until decided, no vector may have two eligible observations pending for one `receive`.

### ND-5 Size limits

The maxima in [ENC-15](../spec/08-encoding.md#size-limits). The proposed values are larger than any current program or payload in the ALAN examples, and small enough to bound memory in a verifier.

### ND-6 Binding of an adopted answer

[EFF-19] requires that an adopted answer is the peer's answer for the call's own external key, but `adopt(call, answer)` carries no key or proof, so in practice the caller vouches for the binding. Options: (A, recommended for 0.1) state that the binding is the caller's responsibility and the store records the answer as given, as the Go runtime's checks of the descriptor already assume a truthful peer; (B) make the answer carry the key it was given for, and have adopt fail with `invalid` when it is not the call's key. B catches a misrouted answer but not a dishonest peer. Raised by blind review on 2026-12-21.
