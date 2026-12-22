# 0006 Noncharacters and encoding vectors

- **Date:** 2026-12-22, 16:56 UTC
- **Decided by:** the maintainer (Jake), in the ALAN project thread for ALN-139, choosing "Approve the whole plan" on the decision card for the Go size-limits and encoding design
- **Status:** Decided. Clarifies item 1 of [0002](0002-encoding-integrity-order-adoption.md), which adopted RFC 8785; everything else in 0002 stands.
- **Context:** two clauses of 0.1.0 conflicted. [VAL-1](../spec/02-values-programs.md) lets a string hold any Unicode scalar value. [ENC-10](../spec/08-encoding.md) makes a document I-JSON, and I-JSON (RFC 7493, section 2.1) forbids noncharacters such as U+FFFF. Two implementations could follow one clause each and disagree about whether a program is valid. Separately, no approved vector checked canonical bytes or an identity, so an implementation could pass all 52 with wrong hashes.

## Decisions

1. **Noncharacters are allowed** in protocol strings and member names, and every implementation accepts them. They are written as their UTF-8 bytes, like any other character outside the control range. Lone surrogates stay forbidden: they are not scalar values.
2. **Encoding vectors.** The repository gains a blind-reviewed batch of vectors for exact canonical bytes, refused spellings and identities, before an implementation's codec is written against it.

## Consequences

- The specification becomes **0.1.1**. The protocol version a store's profile names stays `0.1`, and the program document's `semantics` stays `alan-protocol/program/0.1`: no document that 0.1.0 made valid under both clauses changes its bytes, identity or meaning.
- The 52 vectors approved for 0.1.0 contain no noncharacter, so no expectation changes. They are re-pinned to the new revision.

## Where it is applied (0.1.1)

| Decision | Where |
| --- | --- |
| 1 | ENC-10; vectors `encoding/strings` and `encoding/derived-identities` |
| 2 | `vectors/v0.1/encoding/`, `schema/encoding-vector.schema.json` |
