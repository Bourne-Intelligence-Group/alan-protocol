# Protocol decisions

Each decision records what was decided, by whom, when, and why. Normative decisions are the maintainer's ([review procedure](../review/PROCEDURE.md#authority)). A decision is never edited after it is recorded; a later decision may supersede it and says so.

| ID | Title | Date | Status |
| --- | --- | --- | --- |
| [0001](0001-protocol-foundations.md) | Protocol foundations: interoperability, encoding requirements, repository, scope, review | 2026-12-21 | Decided |
| [0002](0002-encoding-integrity-order-adoption.md) | Encoding, observation integrity, input order, adoption binding; size-limit direction | 2026-12-21 | Decided |
| [0003](0003-limits-peer-truthfulness-security.md) | Size limits (ND-5), peer truthfulness, repository security | 2026-12-21 | Decided; instruction value superseded by 0004 |
| [0004](0004-instruction-limit.md) | Instruction limit 32,768; depth 16 kept (ND-7) | 2026-12-21 | Decided |
| [0005](0005-approve-0.1.0.md) | Specification 0.1.0 approved | 2026-12-21 | Decided |
| [0006](0006-noncharacters-encoding-vectors.md) | Noncharacters allowed in strings; encoding vectors | 2026-12-22 | Decided |

## Open normative decisions

Clauses marked **[pending ND-n]** bind nothing until ND-n is decided, and no approved vector may depend on them ([CONV-4](../spec/00-conventions.md)).

No normative decision is open.

### Closed

ND-1, ND-2, ND-3, ND-4 and ND-6 were decided by [0002](0002-encoding-integrity-order-adoption.md). ND-5 was decided by [0003](0003-limits-peer-truthfulness-security.md), and ND-7 by [0004](0004-instruction-limit.md); ND-7's wording, with its options, is in the git history of this file at the first commit of pull request #3. Their original wording, with the options and recommendations put to the maintainer, is in the git history of this file at the first commit of pull request #1.
