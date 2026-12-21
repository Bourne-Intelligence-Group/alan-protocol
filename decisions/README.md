# Protocol decisions

Each decision records what was decided, by whom, when, and why. Normative decisions are the maintainer's ([review procedure](../review/PROCEDURE.md#authority)). A decision is never edited after it is recorded; a later decision may supersede it and says so.

| ID | Title | Date | Status |
| --- | --- | --- | --- |
| [0001](0001-protocol-foundations.md) | Protocol foundations: interoperability, encoding requirements, repository, scope, review | 2026-12-21 | Decided |
| [0002](0002-encoding-integrity-order-adoption.md) | Encoding, observation integrity, input order, adoption binding; size-limit direction | 2026-12-21 | Decided, ND-5 numbers pending |

## Open normative decisions

Clauses marked **[pending ND-n]** bind nothing until ND-n is decided, and no approved vector may depend on them ([CONV-4](../spec/00-conventions.md)).

### ND-5 Size limits: the numbers

Decision 0002 fixed how limits are classified and which error each gives. The proposed numbers for the protocol object limits, with the inventory of Go's current limits and the rationale, are in [docs/size-limits-proposal.md](../docs/size-limits-proposal.md).

### Closed

ND-1, ND-2, ND-3, ND-4 and ND-6 were decided by [0002](0002-encoding-integrity-order-adoption.md). Their original wording, with the options and recommendations put to the maintainer, is in the git history of this file at the first commit of pull request #1.
