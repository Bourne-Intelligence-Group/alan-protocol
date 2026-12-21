# 08 Encoding, identities and limits

**Governing invariant.** One program identity MUST never admit two different interpretations across conforming implementations. Every rule in this chapter serves that invariant or the equivalent one for intents, observations and external keys.

Most of the encoding is an open normative decision (ND-1, ND-2 and ND-5 in [decisions/README.md](../decisions/README.md#open-normative-decisions)). The requirements below are decided by the maintainer's 2026-12-21 ruling (decision 0001) and bind whichever encoding is chosen. The encoding itself, and the clauses marked pending, bind nothing until the decision is recorded.

## Requirements every candidate encoding must meet

**[ENC-1]** *Strict parsing.* A document with a duplicate member name at any level is rejected with `invalid`. Later-wins, first-wins and merging are all forbidden.

**[ENC-2]** *Exact field names.* Member names match exactly, by Unicode scalar values, case-sensitively. A member that the document type does not define is rejected with `invalid`. A required member that is missing is rejected with `invalid`.

**[ENC-3]** *No null.* `null` never appears in a protocol document. An optional member that holds its default is absent, not present with the default, so that each interpretation has one form.

**[ENC-4]** *Unicode.* Text is UTF-8. Invalid UTF-8, and an escape that denotes a lone surrogate, are rejected with `invalid`, never replaced. Text is never normalized: two strings that differ in scalar values are different, even if they look alike.

**[ENC-5]** *Numbers.* A value integer ([VAL-1]) is encoded so that every integer from −2^63 to 2^63−1 is represented exactly and has one representation. Fractions, exponents, leading zeros, a plus sign and negative zero are rejected. No integer passes through a binary floating-point type on the way in or out.

**[ENC-6]** *Canonical form.* Each document has exactly one canonical byte form. Member order, whitespace and escaping in that form are fixed by the encoding. An implementation MUST accept a document only in its canonical form, so that the bytes, the identity and the interpretation are in one-to-one correspondence. **[pending ND-2]** whether a non-canonical but otherwise valid document is rejected with `invalid` or canonicalized on input.

**[ENC-7]** *Hashing.* An identity computed from a document is a cryptographic hash of its canonical bytes, never of a re-serialization by a language's library.

**[ENC-8]** *Historical formats.* Encodings that implementations already retained before this specification keep their meaning. Mapping a historical format onto a protocol document, or changing an encoding incompatibly, needs an explicit, versioned format and is never done by reinterpreting retained bytes.

**[ENC-9]** *Limits.* Every document, string and list has a maximum size ([size limits](#size-limits)). Exceeding one is rejected with `limit` before anything is recorded.

## RFC 8785 evaluation (informative)

RFC 8785, the JSON Canonicalization Scheme (JCS), was evaluated against ENC-1 to ENC-9. Source: https://www.rfc-editor.org/rfc/rfc8785.

| Requirement | JCS | Assessment |
| --- | --- | --- |
| ENC-1 duplicates | Requires I-JSON (RFC 7493) input, which forbids duplicate names | Meets it, if the parser enforces I-JSON instead of silently picking one |
| ENC-2 exact names | Names compared as strings, no case folding | Meets it. Unknown and missing members are a schema rule outside JCS |
| ENC-3 null | Allows `null` | Needs a protocol rule on top (ENC-3) |
| ENC-4 Unicode | Lone surrogates must be errors; no normalization | Meets it |
| ENC-5 numbers | Numbers are IEEE-754 doubles, serialized as ECMAScript does; integers outside ±(2^53−1) lose precision, and the RFC advises encoding them as strings | **Does not meet it for int64.** Values outside ±(2^53−1) are silently changed, which would let two implementations read one identity differently |
| ENC-6 canonical form | Members sorted by UTF-16 code units, no whitespace, minimal escaping | Meets it |
| ENC-7 hashing | Designed for hashing and signing | Meets it |
| ENC-8 history | Not applicable; Go's current program bytes are not JCS (it escapes `<`, `>`, `&` and U+2028/2029, and its own field names match case-insensitively) | Needs a new, versioned document type, as ENC-8 requires |
| ENC-9 limits | None | Needs protocol limits |

Conclusion: JCS can be the canonical form only if value integers are not JSON numbers. The options are in ND-1.

## Value and document encoding

**[ENC-10]** **[pending ND-1]** Under the recommended option (ND-1 option A), a protocol document is I-JSON canonicalized by RFC 8785, with these additions:

- A value is a one-member object: `{"int": "<decimal>"}`, `{"str": "<string>"}` or `{"bool": true|false}`. The decimal has an optional leading `-`, no leading zeros, and is `0` for zero.
- A *structural integer*, such as an instruction index, a schema's maximum length, a generation, a sequence, an ordinal or a version tag, is a JSON number with an integer value from 0 to 2^53−1.
- ENC-1 to ENC-5 and ENC-9 apply on top of RFC 8785.

The schema of the program document is [schema/program.schema.json](../schema/program.schema.json).

## Identities

**[ENC-11]** <a id="program-identity"></a>*Program identity.* **[pending ND-1]** `sha256:` followed by the lowercase hexadecimal SHA-256 of the program document's canonical bytes.

**[ENC-12]** <a id="intent-identity"></a>*Intent identity.* **[pending ND-1]** The canonical bytes, read as a string, of the array `[subject, generation, sequence, ordinal]`, with the subject a JSON string and the rest structural integers. Example: `["alice",1,3,0]`. This string is what `request` stores in its `dst` variable ([PROG-3]).

**[ENC-13]** <a id="observation-identity"></a>*Observation identity.* **[pending ND-1]** The canonical bytes, read as a string, of `["observation", kind, logical_id]`. For an input observation, `logical_id` is the admission's logical identity. For a result observation, kind is `adapter` and `logical_id` is the call's intent identity string.

**[ENC-14]** <a id="external-keys"></a>*External key.* **[pending ND-1]** The canonical bytes, read as a string, of `[2, namespace, intent_identity]`, where 2 is a structural version tag.

**Note (informative).** A vector names programs by their logical documents and refers to intents and observations by their logical parts, never by identity strings, so the initial vectors do not depend on ND-1. Where a vector must check an identity, it is marked as depending on ND-1 and is not approved until ND-1 is decided.

## Size limits

**[ENC-15]** <a id="size-limits"></a>**[pending ND-5]** Proposed maxima, each in bytes of canonical UTF-8 unless stated:

| Item | Maximum |
| --- | --- |
| Program document | 1 MiB |
| Instructions in a program | 65 536 |
| Payload (input, request or result) | 64 KiB |
| Subject, transport identity, logical identity, obligation, effect, capability, variable or field name | 256 bytes |
| Disposition | 128 bytes ([VAL-6]) |
| Release reason | 512 bytes ([EFF-13]) |

The disposition and release-reason limits are decided: they are fixed by [VAL-6] and [EFF-13].
