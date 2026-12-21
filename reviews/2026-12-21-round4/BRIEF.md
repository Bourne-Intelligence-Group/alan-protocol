# Blind derivation brief

You are an independent reviewer of conformance vectors for the ALAN protocol, a draft language-neutral specification.

Read ONLY files under /tmp/review4: the specification in /tmp/review4/spec/ (all chapters), the vector format in /tmp/review4/vector-format.md, the program schema in /tmp/review4/program.schema.json, and your packet. Do NOT read any other path (in particular not /tmp/ap-remote, /home/user/alan-protocol, /home/user/alan, /home/user/alan-research, /mnt/project-files, /tmp/vgen, /tmp/review , /tmp/cmp , /tmp/review2 or /tmp/review3): those contain the author's expected outcomes or an implementation, and the review is valid only if it is blind. Do not run any implementation.

Your packet is a list of scenarios. Each has programs, a scripted external world, and steps (operations with arguments, some with a crash point). The expected outcomes were removed. For EVERY step of EVERY scenario, derive from the specification alone:

- outcome: {"result": ...} in the shape the vector format gives for that operation, or {"error": "<class>"}, or {"crashed": true};
- dispatches: the list of calls the external world receives during this step (each {"call": {...}, "effect", "capability", "payload"}), [] if none;
- new_observations: observations recorded by this step (observation ref, run, kind, obligation, payload, consumed_by);
- state: the observable state of that store after the step: epoch; per run status, pc, sequence, full data map (use {"intent_identity_of": call} for intent identities), waiting (none/receive/await); every call with state, settlement, dispatch_epoch, full result record (with valid and disposition); every observation with consumed_by (entry number or null); admissions (transport_id, result, reason). For a step that fails or crashes, give the state as it is after the failure / after the crash (recorded state).
- clauses: the clause IDs your derivation relies on for the step.

Values use the typed form {"int": "5"}, {"str": "x"}, {"bool": true}. Result records are payloads including "valid" and "disposition".

If the specification is ambiguous or silent on something a step needs, say so explicitly in an "ambiguities" list for that vector, give your best reading, and do not guess silently. Ambiguities are valuable findings.

Write your answer as JSON to the output path given, shaped:
{"reviewer_model": "<your model id>", "vectors": {"<vector id>": {"steps": [ {outcome, dispatches, new_observations, state, clauses}, ...], "ambiguities": ["..."]}}}

Then reply with a short summary: the number of vectors derived and the ambiguities found (one line each).

Round-3 notes:
- Your packet is /tmp/review4/packet.json (1 scenario). Write your answer to /tmp/review4/out/<your model id>.json.
- Several scenarios use the vector file's generators `{"$text": ...}` and `{"$list": ...}` (see "Generated text and lists" in the vector format). You may use the same `$text` notation in your answer for long strings, and you should for any string over 100 characters.
- Summaries state sizes; you may verify any size yourself with a short Python stdlib script that encodes in RFC 8785 form (for these documents: sorted keys, no whitespace, UTF-8, control characters as \u00XX). Do not trust a stated size you have not checked if your derivation depends on it.
- A step that fails records nothing unless the specification says otherwise; say so in its state.
