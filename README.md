# ALAN protocol

The language-neutral specification of ALAN: durable, single-host agent computations whose programs, state, observations and effect requests are retained, so that they survive process restarts without re-sending an effect whose outcome is unknown.

This repository is the protocol's only normative source. It holds the specification, the conformance-vector schema, the vectors, their review records and the history of protocol decisions. It holds no implementation.

| Directory | Contents | Normative |
| --- | --- | --- |
| [`spec/`](spec/README.md) | The specification, one chapter per subject, every rule with a clause ID | Yes |
| [`decisions/`](decisions/README.md) | Protocol decisions: what was decided, by whom, and why | Records |
| [`schema/`](schema/vector.schema.json) | JSON Schema for conformance vectors | Yes |
| [`review/`](review/PROCEDURE.md) | How vectors are derived and blindly reviewed | Yes |
| [`vectors/`](vectors/README.md) | Conformance vectors, each pinned to the specification revision it was reviewed against | Yes, once approved |
| [`reviews/`](reviews/README.md) | Review records for each vector batch | Records |
| [`docs/`](docs/alan-python.md) | Non-normative documents, such as the boundary of a Python implementation | No |

## Status

**Specification 0.1.1.** Version 0.1.0 was approved on 2026-12-21 ([decision 0005](decisions/0005-approve-0.1.0.md)); 0.1.1 allows Unicode noncharacters in strings and adds vectors for exact bytes and identities ([decision 0006](decisions/0006-noncharacters-encoding-vectors.md)). All 58 vectors are approved. The vector batch is a milestone toward conformance, not evidence of complete conformance: it covers each area of version 0.1 with selected cases, not every clause and combination.

## Implementations

| Implementation | Repository | Pins |
| --- | --- | --- |
| Go | [Bourne-Intelligence-Group/alan](https://github.com/Bourne-Intelligence-Group/alan) | none yet; a harness is planned |
| Python | not created; see [docs/alan-python.md](docs/alan-python.md) | — |

The research behind ALAN, including the monograph, is [Bourne-Intelligence-Group/alan-research](https://github.com/Bourne-Intelligence-Group/alan-research). The monograph and each implementation cite an explicitly pinned protocol version. None of them defines the protocol, and none can redefine it implicitly. When an implementation and this specification disagree, the disagreement is triaged and decided here ([review procedure](review/PROCEDURE.md#disagreements-with-an-implementation)).

## Versioning

Protocol versions are independent of runtime releases. A version is `MAJOR.MINOR.PATCH`:

- **PATCH**: wording that changes no requirement.
- **MINOR**: new requirements or operations that a conforming implementation of the previous minor version can add without changing behavior it already shows.
- **MAJOR**: a change to an existing requirement or guarantee.

Drafts are labelled `0.1.0-draft.N`. Each vector records the specification revision it was reviewed against: the version label and the SHA-256 of the specification text (`tools/check.py --spec-hash` prints it).

## Checking

```sh
python3 tools/check.py
```

checks every vector against the schema's rules, that every cited clause exists, and that every approved vector's pinned revision is the current one. It uses only the Python standard library.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), the [code of conduct](CODE_OF_CONDUCT.md) and the [security policy](SECURITY.md).

## License

Apache-2.0, as [LICENSE](LICENSE).
