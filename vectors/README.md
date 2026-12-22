# Conformance vectors

Vectors for protocol version 0.1 are in [`v0.1/`](v0.1), grouped by subject. Each is one JSON file in the [vector format](../schema/README.md), with its status and review in `provenance`.

Only vectors with status `approved` are normative. A `reviewed` vector agreed under blind review but depends on an open decision or a draft revision. A `draft` vector has not been reviewed.

The initial batch is a milestone toward conformance. It covers part of the specification, and passing it is not evidence of complete conformance ([CONV-6](../spec/00-conventions.md)).

| Group | Subject |
| --- | --- |
| `values` | Program well-formedness and the step function |
| `admit` | Admission results, idempotence, conflicts |
| `effects` | Decision, dispatch, world answers, settlement |
| `crash` | Crash points and recovery |
| `release` | Release of unknown calls and duplicates |
| `peer` | Fencing and adoption |
| `replay` | Replay reports and logical corruption |
| `encoding` | Exact canonical bytes, refused spellings and identities ([format](../schema/README.md#encoding-vectors)) |
