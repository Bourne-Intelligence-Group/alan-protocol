# Size limits: proposal for ND-5 (approved)

**Status.** Approved as proposed by decision [0003](../decisions/0003-limits-peer-truthfulness-security.md). The normative text, with exact measurement rules, is [ENC-22](../spec/08-encoding.md#size-limits) onwards; this page keeps the rationale. Decision [0004](../decisions/0004-instruction-limit.md) later set the instruction limit to 32,768, because 65,536 instructions cannot fit in 1 MiB.

Decision 0002 separates three kinds of limit ([ENC-15](../spec/08-encoding.md#size-limits)). This page proposes the numbers for the second kind, the protocol object limits, for protocol version 0.1. Representation limits are already fixed by their clauses, and deployment quotas are each deployment's own.

## Inventory of the Go runtime's limits (alan at the time of writing)

| Go limit | Value | Where | Kind |
| --- | --- | --- | --- |
| `MaxProgramBytes` | 1 MiB | `internal/executor/program.go` `DefaultLimits` | Configurable per store, so effectively a quota |
| `MaxDataBytes` (run data) | 1 MiB | same | Configurable |
| `MaxObservationBytes` | 1 MiB | same | Configurable |
| `MaxOutputBytes` | 1 MiB | same | Configurable |
| `schema.MaxStringBytes` (a string field's `MaxBytes`) | 1 MiB | `schema/schema.go` | Fixed |
| `schema.MaxFields` (fields per record schema) | 128 | `schema/schema.go` | Fixed |
| `schema.MaxDispositionBytes` | 128 | `schema/schema.go`, `effects` | Fixed |
| Release reason | 512 bytes | `internal/executor/release.go` | Fixed |
| Peer receipt | 512 bytes | `internal/executor/peer_settlement.go` | Fixed |
| Conflicting peer answers kept per key | 16 | same | Retention, not validity |
| `effects.DefaultFuncResponseBytes` | 64 KiB | `effects/func.go` | Adapter default |
| `effects.MaxWireBytes`, `MaxAssetBytes` | 1 MiB | `effects/effects.go` | Outside protocol 0.1 |
| Collections: items, bytes | 10 000, 1 MiB | `schema/collections.go` | Outside protocol 0.1 (no lists) |
| Instructions per program; identifier lengths; allowed strings per field | none | — | Unbounded except through the byte limits |

Go measures its byte limits over its own JSON encoding, which differs from `enc-1` (it escapes `<`, `>`, `&`), so the same object can measure differently. Go's numbers are therefore evidence of what has worked, not values to inherit.

## Proposed protocol object limits (version 0.1)

All byte counts are of the canonical `enc-1` encoding ([ENC-10]) unless stated.

| Object | Proposed limit | Rationale | Interoperability | Exhaustion |
| --- | --- | --- | --- | --- |
| Program document | 1 MiB | The largest ALAN example program is a few KiB; 1 MiB matches Go's default, so programs that fit Go's default fit here unless they use many escaped characters | Every implementation must accept up to 1 MiB | A verifier holds at most one program per run in memory |
| Instructions per program | 65 536 | Bounds the program counter and branch targets; well above any 1 MiB program's realistic count of meaningful instructions | Gives structural integers a small, shared bound | Bounds per-program index tables |
| Fields per record schema | 128 | Same as Go; records in practice have under 20 fields | Same as Go | Bounds schema checking per payload |
| Allowed strings per string field | 256 | Enumerations in practice are short | Go has no bound; a program with more is rejected here | Bounds membership checks |
| A string field's maximum length (`max_bytes`) | 64 KiB | The protocol carries scalar values; large documents belong in effects, not in run data. Lower than Go's 1 MiB on purpose | A Go program with a larger `MaxBytes` would need its schema narrowed to be a protocol program | Bounds a single value |
| Payload (input, request, result) | 256 KiB | Room for several maximum-length fields; small enough that a verifier can hold every pending payload of a large store | Lower than Go's 1 MiB observation limit | Bounds per-observation memory |
| Run data (all variables of one run) | 1 MiB | Matches Go; exceeding it is a step fault (STEP-7), so all implementations fault at the same step | Same as Go's default | Bounds per-run memory |
| Identifier (subject, transport or logical identity, obligation, operation, effect, capability, variable or field name) | 256 bytes | Identifiers appear inside keys and identities; 256 bytes allows a URL-like name | Go has no bound | Bounds index keys and external keys |
| Release reason | 512 bytes | Already fixed by EFF-13 (representation limit) | Same as Go | — |
| Disposition | 128 bytes | Already fixed by VAL-6 | Same as Go | — |
| JSON nesting depth | 16 | Protocol documents nest at most about 6 levels by their schemas; the bound protects parsers | None in Go | Bounds parser recursion |

## Not protocol limits (deployment quotas)

Steps per `run` operation, number of runs and stores, total store size, number of pending observations, retained late results and conflicting statements, request rates and memory are deployment quotas. A deployment sets them, they fail with `resource_exhausted`, and they never make a committed object invalid or unreadable.

## Questions for approval

1. The 64 KiB string-field and 256 KiB payload limits are deliberately lower than Go's 1 MiB. Accept the lower values, or match Go's?
2. Should the instruction and nesting limits exist at all, given the 1 MiB program bound already limits them indirectly?
