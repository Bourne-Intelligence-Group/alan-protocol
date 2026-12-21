# 0003 Size limits, peer truthfulness and repository security

- **Date:** 2026-12-21, 14:34 UTC
- **Decided by:** the maintainer (Jake), in the ALAN project thread for ALN-120
- **Status:** Decided. The specification direction of 0.1.0-draft.3 is approved with these decisions.
- **Context:** ND-5 (the numbers for the protocol object limits, proposed in [docs/size-limits-proposal.md](../docs/size-limits-proposal.md)); the question whether peer truthfulness is an assumption of the protocol; the repository's security configuration.

## Decisions

1. **Repository security.** The repository matches alan's security configuration. The setup is recorded as complete only after the resulting settings have been verified independently. The ruleset must be compatible with the required CI checks and with the intended conditional Dependabot auto-merge policy.
2. **Size limits (ND-5).** The proposed initial protocol profile is approved:

   | Object | Limit |
   | --- | --- |
   | Program | 1 MiB |
   | Payload | 256 KiB |
   | String field | 64 KiB |
   | Run data | 1 MiB |
   | Identifiers | 256 bytes |
   | Instructions | 65,536 |
   | Fields per record | 128 |
   | Allowed strings per field | 256 |
   | Nesting depth | 16 |

   Both the instruction-count and the nesting-depth limits are retained, because encoded byte size does not adequately bound structural complexity. The lower payload and string limits are acceptable for the new protocol profile. Previously admitted objects and historical execution records are not retroactively invalidated. The specification states exactly how every limit is measured (canonical encoded bytes or decoded UTF-8 bytes, the nesting-depth convention, inclusive boundaries, aggregate or individual object), clarifies the scope of run data, and imposes no fixed lifetime limit on accumulated run history. Boundary vectors cover each limit at the limit and immediately beyond it. Protocol-limit violations are distinguished from deployment-specific resource exhaustion. The values are recorded as initial engineering choices, not as empirically established optimal limits.
3. **Peer truthfulness.** Peer truthfulness is an explicit assumption of the current protocol. The specification distinguishes authenticity, applicability, internal consistency and truthfulness; verifying the first three does not establish the fourth. It states which guarantees are conditional on truthful peer statements and what can fail if the assumption is violated, and it distinguishes dishonest peers from honest peers that crash, hold stale observations, suffer corruption or have implementation defects. Contradictions detectable from locally retained evidence are rejected; the honesty assumption is not permission to disregard contradictory evidence. The false-fencing example is kept as an explicit counterexample of the limits of the guarantee. Byzantine fault tolerance, distributed consensus and new cryptographic attestation mechanisms are out of the initial protocol scope. Independently verifiable peer-state evidence is recorded as a possible future research direction.

## Authorization

Specification revisions and additional conformance vectors only. No runtime implementation and no Python porting. The revised specification returns for review.

## Where it is applied (0.1.0-draft.4)

| Decision | Where |
| --- | --- |
| 1 | Repository settings, verified live 2026-12-21 14:38 UTC (outside the specification) |
| 2 | ENC-15, ENC-22 to ENC-29, STEP-7, STEP-8, EFF-5, OP-CREATE-2, REPLAY-8, REPLAY-13; nine vectors under `vectors/v0.1/limits/` |
| 3 | EFF-19, EFF-22, EFF-24, EFF-28 to EFF-34, OP-INSPECT-1, REPLAY-8; vectors `peer/reject-inconsistent-statement` and `peer/false-fence-counterexample` |

## Findings raised while applying it

Two approved values cannot be reached by any valid protocol object in version 0.1, so no vector can test them at the limit. They are recorded as [ND-7](README.md#nd-7-reachable-instruction-and-depth-limits) and left as decided until the maintainer rules.
