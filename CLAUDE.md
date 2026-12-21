# CLAUDE.md

Rules for agents working in this repository. It holds the normative ALAN protocol specification, its vectors and their review records; no implementation.

- **The specification is the only normative source.** Never change a requirement to match an implementation. Where an implementation and the specification disagree, follow [review/PROCEDURE.md](review/PROCEDURE.md#disagreements-with-an-implementation).
- **Normative decisions are the maintainer's.** A change to a requirement or guarantee, the decision of an open item (ND-n), and an unresolved vector disagreement go to the maintainer and are recorded in `decisions/`. Recorded decisions are never edited.
- **Vectors come from the specification.** Expected outcomes are derived from the clauses, never generated from or checked against an implementation, and reviewed blind as the procedure says. An approved vector is pinned to the exact specification revision it was reviewed against.
- **Clause IDs are permanent.** Never reuse one; a removed clause stays as "Withdrawn".
- **Review records are archival.** Do not edit files under `reviews/` after they are written.
- **Checks.** `python3 tools/check.py` must pass. Tools stay standard-library Python.
- **Convergence.** The engineering-convergence rules in the [alan](https://github.com/Bourne-Intelligence-Group/alan/blob/main/CLAUDE.md#engineering-convergence) repository's CLAUDE.md (C1 to C13) apply here in full.
