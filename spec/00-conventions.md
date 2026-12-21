# 00 Conventions

**[CONV-1]** The words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are used as in RFC 2119 and RFC 8174 when they appear in capitals.

**[CONV-2]** Every normative statement begins with a clause ID in square brackets, such as `[EFF-4]`, written in bold where the clause is defined. A clause ID is never reused for a different requirement. A clause that is removed keeps its ID, with the text "Withdrawn" and the version that withdrew it.

**[CONV-3]** Text without a clause ID, examples, tables marked informative, and notes are not normative.

**[CONV-4]** A clause marked **[pending ND-n]** depends on an open normative decision in [decisions/README.md](../decisions/README.md). Until the decision is recorded, the clause binds nothing, and no approved vector may depend on it.

**[CONV-5]** A *specification revision* is the version label in [README.md](README.md) together with the SHA-256 of the specification text, computed by `tools/check.py --spec-hash` over every file in `spec/` in name order. A vector is reviewed against exactly one revision.

**[CONV-6]** An implementation *conforms* to a version at a level ([README](README.md#conformance-levels)) when it meets every clause that applies to that level. Passing the conformance vectors is evidence of conformance on the cases they cover. It is not proof of conformance, and the initial vector batch covers only part of the specification.

**[CONV-7]** Where this specification says an implementation *records* something, the record is durable: it survives a crash at any later point ([chapter 05](05-persistence.md)). How and where it is stored is not specified.

**[CONV-8]** Where this specification leaves a choice to the implementation, it says so explicitly with MAY. Any other behavior not described here is not part of the protocol, and a vector MUST NOT expect it.

## Terms

- **Observable state**: the state an implementation exposes through [inspect](03-operations.md#inspect) and [replay](06-replay.md), and the external effect trace. Vectors compare only observable state.
- **External world**: everything outside the store, including the systems an effect call acts on. The world's state is not part of the store. Vectors script it.
- **Owner**: the one process that holds a store open for writing.
