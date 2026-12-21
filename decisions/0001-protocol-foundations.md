# 0001 Protocol foundations

- **Date:** 2026-12-21, 13:11 UTC
- **Decided by:** the maintainer (Jake), in the ALAN project thread for ALN-120
- **Status:** Decided
- **Context:** A proposal (alan PR #109) to derive conformance vectors from the Go runtime, ahead of a Python implementation. The maintainer ruled that expected outcomes must be reviewed independently and not taken from Go, and then decided the questions below.

## Decisions

1. **Interoperability.** The initial protocol requires operation-level semantic conformance and language-neutral encoding conformance. The physical SQLite layout is not normative. Shared-store compatibility is a separately versioned profile, considered later. Read-only verification of another implementation's store is distinct from resuming execution from it.
2. **Canonical encoding.** Define a strict, language-neutral canonical encoding rather than adopting Go's serialization wholesale. Investigate RFC 8785, and evaluate it against ALAN's numeric and value domains before selecting it. The specification must address duplicate keys, field-name matching, nullability, malformed Unicode, numeric representations, canonical ordering, hashing and size limits. Governing invariant: one program identity never admits different program interpretations across conforming implementations. Historical format semantics are preserved, and any incompatible encoding change requires explicit format versioning. Encoding changes are not implemented yet.
3. **Repository.** `alan-protocol` is a separate public repository for the normative specification, schemas, conformance vectors, review records and protocol decision history. Protocol versions are independent of runtime release versions. The research monograph and both implementations reference explicitly pinned protocol versions, and none of them can implicitly redefine the protocol.
4. **First-version scope.** Approved as proposed: single runs, effects, unknown outcomes, release, peer settlement and replay. Composition, general messaging, lifecycle operations, program upgrades and other advanced features are outside the initial milestone. Dependencies on ongoing research, including Phase 5A, are recorded without expanding the scope.
5. **Review.** Separate agent sessions may review routine vectors if the derivation is blind: the reviewer gets the specification, scenario, initial conditions, operations and scripted effects, and not the author's expected outcomes or reasoning. Outcomes are compared only after both derivations are complete. Heterogeneous models are used for consequential or ambiguous cases where practical. Human approval is required for normative specification decisions, unresolved disagreements and changes to protocol guarantees, not for each routine vector. Each approved vector is pinned to the exact specification revision it was reviewed against.
6. **The proposal PR.** alan PR #109 merges as a proposal and a non-normative Go characterization, after normal review. The characterization must not be mistakable for conformance evidence.

## Further requirements

- The vector schema supports expected intermediate observations, externally visible effect traces, operation-level error classes, and invariant checks at crash and recovery boundaries.
- External effect outcomes are distinguished from the runtime's knowledge of them.
- Logical corruption operations give implementation-neutral negative vectors. Physical database corruption belongs in implementation-specific or store-profile tests.
- Two findings from the Go characterization are tracked separately and not fixed within specification work: a deleted intent row is not classified as corruption (alan issue #110), and stale documentation of list segments (alan issue #111).

## Authorized work

- D1 specification, D2 vector schema and review procedure, D3 an initial batch of about 25 vectors, D5 the `alan-python` boundary: authorized as specification and research deliverables.
- D4 a Go conformance harness: planned only.
- Not authorized until the specification and the initial normative batch are reviewed and approved: creating `alan-python`, porting, changing runtime semantics, introducing a new encoding format.
- The 25-vector batch is an initial milestone, not evidence of complete protocol conformance.
