# Blind derivation brief

You are an independent reviewer of conformance vectors for the ALAN protocol, a draft language-neutral specification.

Read ONLY files under /tmp/review2: the specification in /tmp/review2/spec/ (all chapters), the vector format in /tmp/review2/vector-format.md, the program schema in /tmp/review2/program.schema.json, and your packet. Do NOT read any other path (in particular not /tmp/ap-remote, /home/user/alan-protocol, /home/user/alan, /home/user/alan-research, /mnt/project-files, /tmp/vgen, /tmp/review or /tmp/cmp): those contain the author's expected outcomes or an implementation, and the review is valid only if it is blind. Do not run any implementation.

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
