# 0004 Instruction limit

- **Date:** 2026-12-21, 16:03 UTC
- **Decided by:** the maintainer (Jake), in the ALAN project thread for ALN-120, choosing the recommended option on the ND-7 decision card
- **Status:** Decided (ND-7). Supersedes the instruction value of [0003](0003-limits-peer-truthfulness-security.md); everything else in 0003 stands.
- **Context:** ND-7. The approved limit of 65,536 instructions cannot be reached: at most 41,939 instructions fit in a 1 MiB program, so the program byte limit always decides first. No schema-valid version 0.1 document nests deeper than 6, so the depth limit of 16 cannot be reached either.

## Decisions

1. **Instructions.** The instruction limit of protocol version 0.1 is **32,768**. A program of 32,768 instructions of the smallest kind encodes to 819,287 bytes, so this limit decides before the program byte limit and is tested at the limit and one beyond it.
2. **Nesting depth.** The depth limit stays at **16**, as a parser-safety bound. Within version 0.1 it decides nothing that the schemas do not already decide, and it leaves room for later versions whose documents nest deeper.

## Authorization

Specification and conformance-vector work only, as in 0003.

## Where it is applied (0.1.0-draft.4)

| Decision | Where |
| --- | --- |
| 1 | ENC-22 (instructions row), ENC-29; vector `limits/instruction-count` |
| 2 | ENC-29 |

The 51 vectors reviewed in rounds 1 to 3 are re-pinned to the resulting revision. This decision changes only the instruction limit, which none of them depends on: their largest program has 8 instructions.
