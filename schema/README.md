# Vector format

A conformance vector is one JSON file under `vectors/`, valid against [vector.schema.json](vector.schema.json). Its programs are valid against [program.schema.json](program.schema.json). This page gives the meaning of each part. It is normative for vectors and harnesses.

## Structure

| Member | Meaning |
| --- | --- |
| `vector` | ID, equal to the path under `vectors/` without `.json` |
| `title`, `summary` | What the vector tests. `summary` describes the scenario and never states an expected outcome, because it goes to blind reviewers |
| `level` | `verifier` or `executor` ([spec README](../spec/README.md#conformance-levels)) |
| `clauses` | The clauses the vector tests |
| `depends_on` | Open normative decisions the vector depends on. Approved vectors have none |
| `programs` | Program documents by local name. Stores refer to them by that name |
| `world` | The scripted external world ([below](#the-external-world)) |
| `steps` | Operations in order, each with its expectation |
| `provenance` | Status, specification revision, author, reviews |

## Stores

A vector may use several stores, named `A`, `B` and so on. A store exists from its `create` step. The initial state of every store is built by operations; a vector never supplies stored state directly. After `create`, the creating process owns the store, as [OP-CREATE-1] says.

## Values and identities

Values use the typed form `{"int": "-5"}`, `{"str": "x"}`, `{"bool": true}`, which is also the protocol's encoding ([ENC-16]). A harness gives every protocol object to the implementation in canonical `enc-1` form; sizes in a vector's summary are canonical bytes unless it says otherwise.

A vector never writes an identity string, an external key or a namespace. It names a call by `{"store", "subject", "sequence", "ordinal"}`, an input observation by its logical identity, and a result observation by `{"result_of": call}`. Where a run's data holds an intent identity (the `dst` of `request`), the expectation is `{"intent_identity_of": call}`, which the harness resolves with the implementation's own identity function. Where an operation needs a call's external key, the argument is `{"external_key_of": call}`.

## Generated text and lists

Boundary vectors need strings and lists far larger than a reader can check by eye. Anywhere a vector holds a JSON string, it may instead hold `{"$text": [[s1, n1], [s2, n2], ...]}`, which stands for s1 repeated n1 times, followed by s2 repeated n2 times, and so on. Anywhere it holds a JSON array, it may instead hold `{"$list": [[x1, n1], ...]}`, which stands for n1 copies of x1 followed by the rest likewise. A harness expands both before it does anything else, and a vector's meaning is that of its expanded form. They are a convenience of the vector file and never appear in a protocol document: the implementation under test only ever sees the expanded, canonical bytes. `tools/check.py` validates vectors after expansion.

For example, `{"str": {"$text": [["é", 32768], ["a", 1]]}}` is a string value of 32,769 characters and 65,537 UTF-8 bytes.

## Steps

Each step names an operation (`op`), a store and its arguments (`args`), may place a crash (`crash`), and states what is expected (`expect`).

| `op` | `args` | `expect.result` on success |
| --- | --- | --- |
| `create` | `profile` `{version, features}`, `runs` list of `{subject, program, pc, data}`, `grants` map from subject to capability list, `routes` (with `peer_settlement`) map from capability to `{peer, subject, obligation}`, `peer` a store name | `{}` |
| `open` | none | `{"epoch": n}` |
| `close` | none | `{}` |
| `admit` | `transport_id` (a string or `{"external_key_of": call}`), `logical_id`, `target`, `obligation`, `operation`, `payload`, optional `attempt` (an epoch) | `{"result": "accepted"}` or `{"result": "refused", "reason": r}` |
| `run` | `max_steps` | `{"steps": n, "quiescent": b}` |
| `release` | `call`, `reason` | `{"record": result record}` |
| `fence` | `key` (`{"external_key_of": call}` or a string) | `{"statement": s}`, a settlement statement ([EFF-24]) in the form of `$defs/statement`, compared member by member |
| `adopt` | `call`, `statement`: `{"from_step": n}` for the statement an earlier fence step returned, or a statement written out | `{"record": result record}` |
| `replay` | optional `anchor` (not used by the initial vectors) | `{"report": {...}}` ([REPLAY-8]): `runs` map from subject to `{status, sequence}`, `observations` `{consumed, pending}`, `calls` map from state to count; a state with count 0 may be omitted, and the harness treats an omitted state as 0; `contested`, the number of contested calls ([EFF-30]), omitted when 0 |
| `inspect` | none | none; use `expect.state` |
| `corrupt` | `operation` and its arguments ([CORRUPT-1]) | `{}` |

A failed `create` leaves no store; its step states no `state`. A step's `state` and its `new_observations` are as they are when the step has finished (for example, `consumed_by` as of the end of the step). In a call's state, `contested` ([EFF-30]) is compared when given.

`expect` holds at most one of `result`, `error` (an [error class](../spec/03-operations.md#error-classes)) and `crashed`. Its other members are checked after the step:

- `dispatches`: exactly the dispatches the external world received during this step, compared as a set. An empty list asserts that nothing was sent. For a step that crashes, it lists what the world received before the crash.
- Observation references: `{"input": logical_id}` for an input observation, `{"result_of": call}` for a result observation.
- `new_observations`: the observations this step recorded (intermediate observations).
- `state`: a partial observable state. Only the members given are compared. `calls_exactly` and `observations_exactly` make the lists exhaustive.
- `invariants`: invariants of [chapter 07](../spec/07-invariants.md) to evaluate at this boundary. The harness evaluates them over the observable state and the trace of all dispatches so far.

A result record (`record`, or `result` in a call's state) is a payload that includes `valid` and `disposition` ([VAL-6]).

## Crashes

A step with `crash` runs the operation and crashes the owner at the named point ([chapter 05](../spec/05-persistence.md#crash-points)), for the named call or entry. The step expects `{"crashed": true}`. The store then has no owner; the next step on it is usually `open`. If the operation finishes without reaching the point, the harness reports the vector as unusable on that implementation, not as a conformance failure.

## The external world

`world.answers` scripts each call the world may receive: whether the world applied it (`applied`, the external outcome) and what it tells the store (`answer`: `output`, `failure`, `cannot_tell`, or `none` when the answer never reaches the store because of a crash). The external outcome and the answer are independent: a world can apply a call and answer `cannot_tell`. Expectations about the store are about its knowledge; `applied` exists so that a reader can see what the store does not know, and so invariant checks can use it.

A world never re-applies a call it has already received. A dispatch of a call with no scripted answer makes the vector unusable.

## Corruption

A `corrupt` step applies one logical corruption operation ([CORRUPT-1]) to a store that has no owner. The harness maps it onto the implementation's representation. If the representation cannot hold the corrupted state, the harness reports that ([CORRUPT-3]) and the vector is satisfied for that implementation.

## Encoding vectors

Vectors under `vectors/v0.1/encoding/` test the encoding alone ([chapter 08](../spec/08-encoding.md)), without a store. They are valid against [encoding-vector.schema.json](encoding-vector.schema.json) and have `cases` instead of `programs`, `world` and `steps`. Their level is `encoding`: both conformance levels need them. Unlike other vectors, they write bytes and identity strings literally. They use no generators.

Cases are independent of each other. Each has a `name`, an `op`, `args` and one expectation:

| `op` | `args` | `expect` |
| --- | --- | --- |
| `write` | `document` (`program` or `payload`) and `value`, its logical document. The order of members in the vector file means nothing | `result` with the canonical bytes as text (`utf8`), their number (`length`) and, for a program, its `identity` ([ENC-11]) |
| `read` | `document` and `bytes`, exactly as submitted: `{"utf8": text}` for the UTF-8 bytes of a string, or `{"hex": digits}` for bytes that are not UTF-8 | `result` with `accepted` true and, for a program, its `identity`; or `error` `invalid` |
| `identity` | `type` and its logical parts: `intent` (`subject`, `generation`, `sequence`, `ordinal`), `observation` (`kind`, `logical_id`) or `external_key` (`namespace`, `intent_identity`) | `result` with the identity string (`utf8`) |

A `payload` is an object from field names to typed values ([ENC-23]). It is read without a record schema, so only the encoding decides. The vector file is itself JSON: a `utf8` string is decoded from the file first, and the result is the text whose UTF-8 bytes are meant.
