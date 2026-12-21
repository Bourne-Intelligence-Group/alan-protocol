# Protocol decisions

Each decision records what was decided, by whom, when, and why. Normative decisions are the maintainer's ([review procedure](../review/PROCEDURE.md#authority)). A decision is never edited after it is recorded; a later decision may supersede it and says so.

| ID | Title | Date | Status |
| --- | --- | --- | --- |
| [0001](0001-protocol-foundations.md) | Protocol foundations: interoperability, encoding requirements, repository, scope, review | 2026-12-21 | Decided |
| [0002](0002-encoding-integrity-order-adoption.md) | Encoding, observation integrity, input order, adoption binding; size-limit direction | 2026-12-21 | Decided |
| [0003](0003-limits-peer-truthfulness-security.md) | Size limits (ND-5), peer truthfulness, repository security | 2026-12-21 | Decided |

## Open normative decisions

Clauses marked **[pending ND-n]** bind nothing until ND-n is decided, and no approved vector may depend on them ([CONV-4](../spec/00-conventions.md)).

### ND-7 Reachable instruction and depth limits

Raised while applying [0003](0003-limits-peer-truthfulness-security.md). Two approved limits cannot be reached by a valid version 0.1 object, so they bound nothing that the other limits do not already bound, and no vector can test them at the limit ([ENC-29](../spec/08-encoding.md#unreachable-limits)).

- **Instructions (65,536).** The smallest instruction, `{"op":"jump","target":0}`, is 24 canonical bytes plus a separator. With the 88 bytes of the smallest program document, at most 41,939 instructions fit in the 1 MiB program limit (41,939 jumps encode to 1,048,562 bytes; 41,940 to 1,048,587). The program byte limit is therefore always reached first, and the instruction limit never decides anything, which defeats the reason 0003 gave for keeping it.
  *Options.* (a) Keep 65,536; it remains a bound on implementations' index tables but is untestable. (b) Lower it to **32,768**, which a program of 32,768 jumps reaches at 819,287 bytes, so the instruction limit decides before the byte limit for programs of small instructions and can be tested at 32,768 and 32,769.
  *Recommendation:* (b). If (b) is chosen, a boundary vector at 32,768 and 32,769 instructions is added; under (a) none can be written.
- **Nesting depth (16).** A schema-valid version 0.1 document nests at most 6 levels (program: document, `code`, instruction, `payload`, operand, `lit`). Every document deeper than 6 is already invalid by its schema, so the outcome at depth 16 and at depth 17 is the same (`invalid`) and a vector cannot tell whether an implementation enforces 16.
  *Options.* (a) Keep 16 as a parser-safety bound: an implementation may stop parsing at depth 17 instead of building the document, and the observable result is `invalid` either way. (b) Lower it to the schema's real maximum.
  *Recommendation:* (a). It costs nothing, protects parsers and leaves room for later versions whose documents nest deeper. That a deeply nested document is rejected as `invalid`, rather than crashing a parser or being accepted, is a byte-level check that belongs with the separate encoding vectors ([ENC-14] note), not with the operation vectors of this batch.

### Closed

ND-1, ND-2, ND-3, ND-4 and ND-6 were decided by [0002](0002-encoding-integrity-order-adoption.md). ND-5 was decided by [0003](0003-limits-peer-truthfulness-security.md). Their original wording, with the options and recommendations put to the maintainer, is in the git history of this file at the first commit of pull request #1.
