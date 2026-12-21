# Security policy

This repository holds a specification and its conformance vectors, not running code. A security problem here is a flaw in the protocol itself: a rule that, followed exactly, lets an implementation break one of its guarantees.

## Report a vulnerability

Please report security problems privately, not in a public issue. Use **Report a vulnerability** on this repository's [Security tab](https://github.com/Bourne-Intelligence-Group/alan-protocol/security/advisories/new). If that is not available to you, email hello@bourneintelligence.ai with "ALAN protocol security" in the subject. You should get an acknowledgement within five business days.

Include the specification revision (`python3 tools/check.py --spec-hash`), the clauses involved, and the smallest scenario that shows the problem, ideally as a vector.

## What counts

The guarantees are the invariants in [spec/07-invariants.md](spec/07-invariants.md). For example:

- a sequence of operations, crashes and opens that dispatches a call twice;
- a way for a store to record a result that the world did not give, or to settle an unknown call other than by release or adoption;
- a document that two conforming implementations must read differently under one identity;
- a replay that would accept a store the protocol could not have produced.

A defect in one implementation belongs to that implementation's repository: [alan](https://github.com/Bourne-Intelligence-Group/alan/security/advisories/new) for Go.
