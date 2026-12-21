# Contributing

Thank you for looking at the ALAN protocol. It has one maintainer, so issues are the best place to start.

Everyone taking part is expected to follow the [code of conduct](CODE_OF_CONDUCT.md). For security problems, follow [SECURITY.md](SECURITY.md) instead of opening an issue.

## Issues

- **A question or an ambiguity in the specification.** Quote the clauses and describe two readings. Ambiguities are the most useful reports: each one is a place two implementations could diverge.
- **A disagreement with a vector.** Say which step, what you derive instead, and the clauses you rely on. Do not cite what an implementation does as the reason; see [the review procedure](review/PROCEDURE.md#disagreements-with-an-implementation).

## Pull requests

- Normative changes to the specification need the maintainer's decision, recorded in [decisions/](decisions/README.md). Open an issue first.
- Wording fixes that change no requirement can go straight to a pull request.
- New vectors follow the [review procedure](review/PROCEDURE.md): expectations are derived from the specification, never from an implementation's output, and are reviewed blind before approval.

Run the checker before pushing. It uses only the Python standard library:

```sh
python3 tools/check.py
```

CI also runs a secret scan over new commits.

## License

Contributions are accepted under the [Apache License 2.0](LICENSE), the same license as the project.
