# NEVD v0.3 — Prediction Cutoff Equality Policy Proposal

**Status:** Proposal only — pending owner ratification  
**Scope:** Interpretation of timestamps whose canonical value is exactly equal to the prediction cutoff  
**Compatibility:** Applies in addition to the ratified trusted-clock and uncertainty-interval baseline. It does not amend that baseline.

## 1. Decision required

The owner must decide whether evidence with an availability timestamp exactly equal to the prediction cutoff may be classified as pre-cutoff, and what additional evidence is required to establish ordering.

This proposal does not approve any dataset field as a model input, create provenance entries, or authorize benchmark release.

## 2. Distinguish two equality cases

The implementation and audit record MUST distinguish:

1. **Point-estimate equality:** the timestamp estimate is exactly equal to the cutoff (t == c).
2. **Upper-bound equality:** the upper endpoint of the uncertainty interval is exactly equal to the cutoff (t + u == c).

These cases are not interchangeable. Under the already ratified interval rule, a defensible interval with t + u <= c is PRE_CUTOFF; therefore upper-bound equality is included by that rule. This proposal does not change it.

## 3. Proposed rule for point-estimate equality

When t == c, the default classification SHOULD be CUTOFF_EQUALITY_UNRESOLVED and the evidence MUST NOT be admitted as pre-cutoff solely because the serialized timestamps match.

It MAY be classified PRE_CUTOFF only when all of the following are demonstrated:

- The timestamp comes from an eligible trusted source under the ratified clock hierarchy.
- The uncertainty bound is documented and defensible; the resulting interval satisfies t + u <= c.
- The source contract explicitly defines the cutoff comparison as inclusive for the relevant availability event.
- There is authoritative ordering evidence, such as a monotonic sequence, transaction/log position, or equivalent source-native ordering proof, establishing that the evidence became available no later than the prediction cutoff.
- The ordering evidence is retained by immutable or tamper-evident provenance and linked to the exact evidence value and cutoff event.
- Both events use the same documented time basis and comparable clock domain, or a verified cross-domain ordering mechanism.

If any condition is absent, contradictory, or unverifiable, the classification MUST remain unresolved or become UNVERIFIED; it MUST NOT be promoted to PRE_CUTOFF.

## 4. Classification behavior

| Condition | Proposed classification | Eligible as model-time evidence? |
|---|---|---|
| t + u < c and all baseline trust checks pass | PRE_CUTOFF | Yes |
| t + u == c and all baseline trust checks pass | PRE_CUTOFF under the ratified inclusive interval rule | Yes |
| t == c, with inclusive source contract and authoritative ordering proof, and t + u <= c | PRE_CUTOFF | Yes |
| t == c without authoritative ordering proof | CUTOFF_EQUALITY_UNRESOLVED | No |
| Interval crosses the cutoff | CUTOFF_OVERLAP | No |
| Clock/provenance/uncertainty is missing or indefensible | UNVERIFIED | No |

The more specific point-estimate equality rule takes precedence over any assumption that equal serialized timestamp strings establish event ordering. Where the interval calculation independently establishes t + u == c, the ratified interval rule remains applicable, provided all baseline trust checks pass.

## 5. Required provenance additions for an equality exception

For an equality exception, the manifest SHOULD retain:

- cutoff_id and exact cutoff event reference;
- source-native ordering mechanism and its version/contract;
- evidence event sequence, transaction ID, log offset, or equivalent;
- cutoff event sequence or equivalent, where available;
- the comparison result and the verifier identity/version;
- evidence references and SHA-256 digests for the ordering proof.

Identifiers must be non-sensitive, stable references. Do not place credentials or secret material in the manifest.

## 6. Fail-closed cases

The equality exception MUST be denied when:

- only rounded, truncated, or display-formatted timestamps are available;
- timestamp precision is insufficient to distinguish the events and no authoritative ordering proof exists;
- source and cutoff clocks cannot be compared defensibly;
- ordering evidence is mutable, missing, contradictory, or not bound to the exact evidence value;
- the source contract does not specify inclusive comparison semantics;
- a clock rollback, unsynchronized state, or uncertainty interval invalidates the baseline classification.

## 7. Non-goals and unchanged controls

This proposal does not:

- change the ratified RFC 3339 UTC serialization format;
- change the trusted-clock hierarchy or interval formula;
- establish numeric uncertainty maxima or universal tolerances;
- approve any of the 55 observed fields as model inputs;
- generate operational timestamps or manifest entries;
- modify the v0.2 archive, records, labels, or splits;
- ratify benchmark release or authorize merging PR #93.

## 8. Owner ratification

**Decision requested:** Approve, reject, or amend the point-estimate equality rule and the required ordering evidence.

Until explicit owner ratification, this document remains a proposal and MUST NOT be treated as normative policy.
