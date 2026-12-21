# 08 Encoding, identities and limits

**Governing invariant.** One program identity MUST never admit two different interpretations across conforming implementations. Every rule in this chapter serves that invariant or the equivalent one for intents, observations and external keys.

The requirements ENC-1 to ENC-9 come from decision [0001](../decisions/0001-protocol-foundations.md); the encoding itself (ENC-10 onwards) from decision [0002](../decisions/0002-encoding-integrity-order-adoption.md). The numerical size limits are still pending (ND-5).

## Requirements every candidate encoding must meet

**[ENC-1]** *Strict parsing.* A document with a duplicate member name at any level is rejected with `invalid`. Later-wins, first-wins and merging are all forbidden.

**[ENC-2]** *Exact field names.* Member names match exactly, by Unicode scalar values, case-sensitively. A member that the document type does not define is rejected with `invalid`. A required member that is missing is rejected with `invalid`.

**[ENC-3]** *No null.* `null` never appears in a protocol document. An optional member that holds its default is absent, not present with the default, so that each interpretation has one form.

**[ENC-4]** *Unicode.* Text is UTF-8. Invalid UTF-8, and an escape that denotes a lone surrogate, are rejected with `invalid`, never replaced. Text is never normalized: two strings that differ in scalar values are different, even if they look alike.

**[ENC-5]** *Numbers.* A value integer ([VAL-1]) is encoded so that every integer from −2^63 to 2^63−1 is represented exactly and has one representation. Fractions, exponents, leading zeros, a plus sign and negative zero are rejected. No integer passes through a binary floating-point type on the way in or out.

**[ENC-6]** *Canonical form.* Each document has exactly one canonical byte form. Member order, whitespace and escaping in that form are fixed by the encoding. An implementation MUST accept a document only in its canonical form, so that the bytes, the identity and the interpretation are in one-to-one correspondence. At the protocol boundary, a document that is valid in every other way but not canonical is rejected with `invalid`. An implementation MUST NOT normalize a protocol document whose canonical bytes establish an identity. An authoring tool outside the boundary MAY normalize a source representation before it submits the document; the submitted bytes are what is checked.

**[ENC-7]** *Hashing.* An identity computed from a document is a cryptographic hash of its canonical bytes, never of a re-serialization by a language's library.

**[ENC-8]** *Historical formats.* Encodings that implementations already retained before this specification keep their meaning. Mapping a historical format onto a protocol document, or changing an encoding incompatibly, needs an explicit, versioned format and is never done by reinterpreting retained bytes.

**[ENC-9]** *Limits.* Every document, string and list has a maximum size ([size limits](#size-limits)). Exceeding a representation or protocol-object limit makes the object invalid (`invalid`); exceeding a deployment quota is `resource_exhausted` ([ENC-15]).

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

Conclusion: JCS can be the canonical form only if value integers are not JSON numbers. Decision 0002 adopts JCS with int64 values as typed decimal strings (ENC-10, ENC-16, ENC-17).

## Value and document encoding

**[ENC-10]** A protocol document is I-JSON (RFC 7493) in the canonical form of RFC 8785, with ENC-1 to ENC-9 applied on top. RFC 8785's rules on member ordering (by UTF-16 code units), whitespace and string escaping are the canonical form. A document whose bytes differ from that form is rejected ([ENC-6]).

**[ENC-16]** *Typed values.* A value ([VAL-1]) is a one-member object whose member name is its type: `{"int": D}`, `{"str": S}` or `{"bool": B}`, where D is a JSON string, S a JSON string and B `true` or `false`. The type is part of the value: `{"int": "5"}` and `{"str": "5"}` are different values, and no implementation may convert one into the other.

**[ENC-17]** *Integer grammar.* D matches `0|-?[1-9][0-9]*` (ASCII digits only) and denotes an integer from −9223372036854775808 to 9223372036854775807. Everything else is rejected with `invalid`, including `-0`, a leading `+`, leading zeros, whitespace, fractions, exponents, digits outside ASCII, and values outside the range. Each integer therefore has exactly one representation.

**[ENC-18]** *Structural integers.* A count, index or other structural integer (an instruction index, a schema's maximum length, a generation, a sequence, an ordinal, an epoch) is a JSON number whose value is an integer from 0 to 2^53−1, written as RFC 8785 serializes it (no fraction, no exponent, no sign). Nothing else in a document is a JSON number.

**[ENC-19]** *Encoding version.* This chapter defines encoding `enc-1`. A document type names the encoding it uses (for a program document, through its `semantics` member). An incompatible change to any rule in this chapter defines a new encoding with a new name; it never changes the meaning of `enc-1` bytes.

The schema of the program document is [schema/program.schema.json](../schema/program.schema.json).

## Identities

**[ENC-20]** *Domain separation.* Every identity hash defined by this protocol is SHA-256 over a domain tag followed by the canonical bytes: `SHA-256(tag ‖ 0x00 ‖ bytes)`, where `tag` is the ASCII string `alan-protocol:` followed by the object type and the encoding, for example `alan-protocol:program:enc-1`. Its text form is `<type>:<encoding>:sha256:<64 lowercase hex digits>`. Two objects of different types, or in different encodings, never share an identity, even if their bytes are equal.

**[ENC-21]** *Historical identities.* An identity that an implementation computed before this specification (for example, the Go runtime's SHA-256 of a program's stored bytes, with no domain tag) keeps its meaning. It is a different kind of identity, never compared with or converted into a protocol identity. Relating the two needs an explicit, versioned format ([ENC-8]).

**[ENC-11]** <a id="program-identity"></a>*Program identity.* The identity of type `program` ([ENC-20]) of the program document's canonical bytes: `program:enc-1:sha256:<hex>`.

**[ENC-12]** <a id="intent-identity"></a>*Intent identity.* The canonical bytes, read as a string, of the array `[subject, generation, sequence, ordinal]`, with the subject a JSON string and the rest structural integers. Example: `["alice",1,3,0]`. This string is what `request` stores in its `dst` variable ([PROG-3]).

**[ENC-13]** <a id="observation-identity"></a>*Observation identity.* The canonical bytes, read as a string, of `["observation", kind, logical_id]`. For an input observation, `logical_id` is the admission's logical identity. For a result observation, kind is `adapter` and `logical_id` is the call's intent identity string.

**[ENC-14]** <a id="external-keys"></a>*External key.* The canonical bytes, read as a string, of `["alan-protocol:external-key:enc-1", namespace, intent_identity]`, where `namespace` is the namespace of the store that made the call ([STATE-1]). The leading tag separates external keys from every other transport identity.

**Note (informative).** Vectors name programs by their logical documents and refer to intents, observations and external keys by their logical parts, never by identity strings, so a vector does not depend on how an implementation computes them. Encoding vectors, which do check bytes and identities, are a separate group.

## Size limits

**[ENC-15]** <a id="size-limits"></a>Limits are of three kinds, and an implementation MUST keep them apart:

| Kind | What it bounds | Who sets it | When exceeded |
| --- | --- | --- | --- |
| *Representation limits* | What a value or field can be at all: the integer range ([ENC-17]), structural integers ([ENC-18]), the disposition (128 bytes, [VAL-6]), the release reason (512 bytes, [EFF-13]) | This specification, for every version | `invalid` |
| *Protocol object limits* | How large a protocol object may be: program, payload, run data, identifiers, schema sizes | This specification, per protocol version **[pending ND-5]** | `invalid` |
| *Deployment quotas* | Resources a deployment grants: steps per run operation, number of runs or stores, store size, memory | The deployment | `resource_exhausted` |

Every conforming implementation MUST accept every object within the protocol object limits, so that an object one implementation accepts is not refused as invalid by another. A deployment quota MUST NOT be lower than a protocol object limit for a single object; it limits totals and rates. A quota never makes a committed object unreadable: a verifier that cannot verify a store within its quotas fails with `resource_exhausted`, never `corrupt`. The proposed numbers are in [docs/size-limits-proposal.md](../docs/size-limits-proposal.md) and await approval.
