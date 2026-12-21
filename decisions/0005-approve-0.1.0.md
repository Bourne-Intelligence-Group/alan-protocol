# 0005 Approval of specification 0.1.0

- **Date:** 2026-12-21, 16:04 UTC
- **Decided by:** the maintainer (Jake), in the ALAN project thread for ALN-120 ("Merged and approved"), after merging pull request #3 (0.1.0-draft.4) and deciding ND-7 ([0004](0004-instruction-limit.md))
- **Status:** Decided.

## Decision

Specification 0.1.0-draft.4, with decision 0004 applied, is approved as protocol version **0.1.0**. It is no longer a draft. No normative decision is open.

## Consequences

- Vectors agreed by blind review become `approved` ([review procedure](../review/PROCEDURE.md)), pinned to the approved revision. Each was derived against an earlier revision; decisions 0003 to 0005 and the review-round clarifications change no expectation in them (review records [round 2](../reviews/2026-12-21-round2.md), [round 3](../reviews/2026-12-21-round3.md); decision 0004).
- `limits/instruction-count`, created by decision 0004 after the task's three review rounds were used, has not been blind-reviewed and stays `draft` until it is.
- A change to version 0.1.0 needs a new decision and a new revision, as [chapter 00](../spec/00-conventions.md) describes. Implementations, the monograph and the alan-python boundary pin `0.1.0`.

## Authorization

As before: specification and conformance vectors only. Approval does not authorize a runtime implementation, a Go harness (D4), the alan-python repository or porting.
