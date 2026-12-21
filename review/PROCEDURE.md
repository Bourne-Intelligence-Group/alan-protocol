# Vector review procedure

A vector's expected outcomes are correct only if they follow from the specification. They are never taken from an implementation's output. This procedure is how a vector earns status `approved`. It applies decision [0001](../decisions/0001-protocol-foundations.md) item 5.

## Statuses

| Status | Meaning |
| --- | --- |
| `draft` | Written; not reviewed |
| `reviewed` | A blind derivation agreed with the author's, but the vector depends on an open decision or its specification revision is still a draft |
| `approved` | Agreed by blind review against the pinned revision, with no open dependencies. Normative |
| `disputed` | The derivations disagree and the disagreement is not resolved |
| `withdrawn` | No longer used. Kept for history |

## Authoring

1. The author writes the scenario: programs, operations, scripted world, crash points. The `summary` describes the scenario and never states an outcome.
2. The author derives every expectation from the specification alone, citing in a private note the clauses each step relies on. The author does not run an implementation to get or check them.
3. The author pins the vector to the current specification revision (`python3 tools/check.py --spec-hash`).

## Blind derivation

4. A reviewer receives the specification at the pinned revision, the scenario (`summary`, `programs`, `world`, and `steps` with `expect` removed), and a list of what to derive for each step (which members of `expect` the author filled, without their values). The reviewer does not receive the author's expectations, notes or reasoning, or any implementation's output.
5. The reviewer derives the expectations independently and records them with the clauses relied on.
6. A reviewer may be a separate agent session that has not seen the author's work. For a vector that tests a guarantee ([chapter 07](../spec/07-invariants.md)), a crash point, release, adoption, or a case either party finds ambiguous, a reviewer of a different model family, or a human, also derives it where practical.

## Comparison

7. Only after both derivations are complete are they compared, member by member.
8. If they agree, the vector's status becomes `reviewed`, or `approved` if it depends on no open decision and its revision is the current one. The review record goes in `reviews/` and is cited in `provenance.reviews`.
9. If they disagree, each side states its clause-based reasoning in the review record. A disagreement caused by a plain slip (misreading a step) may be corrected by the side that slipped, citing the clause, and recorded. Any other disagreement makes the vector `disputed` and goes to the maintainer.

## Authority

- **The maintainer decides** normative specification changes, unresolved disagreements and any change to a protocol guarantee. These are recorded in [decisions/](../decisions/README.md).
- **Routine vectors** need no individual maintainer approval once blind review agrees.
- **An ambiguity found by review** is a specification defect. It is raised as a proposed clarification for the maintainer. The vector stays `disputed` or is narrowed to avoid the ambiguous point; it is never resolved by choosing what an implementation does.

## Pinning

An approved vector names the exact revision it was reviewed against. When the specification text changes, `tools/check.py` reports every approved vector whose pin no longer matches. A vector whose cited clauses did not change in meaning may be re-pinned with a short review record saying so; otherwise it is reviewed again.

## Disagreements with an implementation

When an implementation fails an approved vector:

1. Check the harness and the vector's mapping first.
2. If the vector follows from the specification, the implementation is non-conforming on that case. The fix belongs to the implementation.
3. If the review finds the vector wrong, the vector is corrected and re-reviewed, and the review record says how the error got past the first review.
4. If the specification is ambiguous or wrong, the maintainer decides, and the decision is recorded. An implementation's behavior is evidence in that decision, never the decision itself.
