# Blind derivation brief: encoding vectors

You are an independent reviewer of encoding vectors for the ALAN protocol, a language-neutral specification.

Read ONLY files under /tmp/review5: the specification in spec/ (chapter 08 matters most, then 02), the vector format in vector-format.md (its last section describes encoding vectors), program.schema.json, and packet.json. Do NOT read any other path, in particular anything under /home/user, /mnt/project-files or /tmp/enc: those hold the author's expected outcomes or an implementation, and the review is valid only if it is blind. Do not run any existing implementation of ALAN and do not use a JSON canonicalization library. You may write your own short Python standard-library script, from the specification and your knowledge of RFC 8785 and RFC 7493, under /tmp/review5/work.

The packet holds vectors with cases. Expected outcomes were removed. For EVERY case, derive from the specification alone:

- op "write": the canonical bytes as text (utf8), their number in bytes (length) and, for a program, its identity;
- op "read": {"accepted": true} (with the identity for a program) or {"error": "invalid"}. For every case you reject, name the clause and say in a few words what is wrong with the bytes;
- op "identity": the identity string (utf8). An argument written {"identity_string_of_case": "cN"} stands for the string you derive for case cN of the same vector.

The packet is JSON, so decode each string from it first. Decide the read cases by reasoning about each one, not only by running a parser: a parser in a standard library may accept or reject things the specification does not.

If the specification is ambiguous or silent on something a case needs, say so in that vector's "ambiguities" list and give your best reading. Ambiguities are valuable findings.

Write your answer as JSON to /tmp/review5/out/answer.json, shaped:
{"reviewer_model": "<your model id>", "vectors": {"<vector id>": {"cases": {"c1": {"result": {...}} or {"error": "invalid"}, ...}, "reasons": {"c5": "ENC-6: ..."}, "ambiguities": ["..."]}}}

Then reply with a short summary: the number of cases derived and the ambiguities found, one line each.
