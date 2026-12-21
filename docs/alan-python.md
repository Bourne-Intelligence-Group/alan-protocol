# alan-python: proposed boundary (not normative)

A proposed Python implementation of the ALAN protocol. **Not created, and not authorized to start**: per decision [0001](../decisions/0001-protocol-foundations.md), the repository is created and porting begins only after the specification and the initial normative vector batch are reviewed and approved.

## Goal

Two interoperable implementations of one protocol, not two implementations that slowly acquire different readings of it. The Go runtime ([Bourne-Intelligence-Group/alan](https://github.com/Bourne-Intelligence-Group/alan)) is the first implementation, but it is not the definition: this repository is.

## Repository

- A separate public repository, `Bourne-Intelligence-Group/alan-python`, Apache-2.0.
- Its README states the protocol version it implements, pinned exactly (for example `alan-protocol 0.1.0`), and the conformance level it claims.
- It vendors or fetches this repository's vectors at that pinned version and runs all of them in CI. A failing approved vector is a release blocker.

## Scope, in order

1. **Canonical encoding and identities** ([chapter 08](../spec/08-encoding.md)), once ND-1, ND-2 and ND-5 are decided. Encoding vectors come first because every identity depends on them.
2. **Verifier level**: the step function, replay over its own stores, inspection. Replay never dispatches, so this is the safest first claim.
3. **Executor level**: every operation, the crash behavior of chapter 05, release and peer settlement.

Out of scope: anything outside protocol version 0.1 ([spec scope](../spec/README.md#scope-of-version-01)), reading or resuming Go stores (that needs a future store profile), and any feature the Go runtime has beyond the protocol (OpenTelemetry, model adapters, ToolLoop, the author package). Those may come later as Python-specific libraries on top of the protocol core.

## Rules

- alan-python never defines protocol behavior. Where the specification is silent or ambiguous, it raises the question here and does not copy what Go does.
- It does not use the Go implementation's outputs as expected results. The Go characterization in the alan repository (`characterization/go`) is non-normative and is not a test oracle.
- Its storage layout is its own. Nothing about Go's SQLite schema is required.
- Disagreements between the two implementations are triaged by the [review procedure](../review/PROCEDURE.md#disagreements-with-an-implementation).

## Start conditions

All of these, then a maintainer go-ahead:

1. Specification 0.1.0 approved (no longer a draft), with no normative decision open.
2. The initial vector batch approved under blind review.
3. A Go harness (planned as D4, not yet authorized) runs the same vectors against the Go runtime, so both implementations are measured by the same suite.
