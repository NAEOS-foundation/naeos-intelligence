# NEVD v0.3 Temporal Provenance Gap Assessment

**Status:** Evidence-gap assessment; no normative schema decision.  
**Task:** Predict `label.validity`.  
**Inventory baseline:** 55 normalized paths from NEVD v0.2.  
**Policy basis:** owner-ratified temporary prediction-time boundary.

## 1. Finding

The current 55-path normalized inventory contains no explicitly named timestamp, event-time, observed-at, created-at, recorded-at, or prediction-cutoff field.

This is a schema/inventory observation, not proof that the source system has no timestamps outside the JSON record. The current record contract and evidence bundle do not yet provide a field-level temporal provenance contract that demonstrates when each candidate value became available.

Consequently, the prediction-time boundary is ratified as a governance rule but cannot yet be operationally verified from the observed record fields alone.

## 2. Consequence

All potential evidence inputs remain on HOLD. A value's presence in a record does not prove it existed before the prediction boundary. In particular, fields that look like evidence or verification outcomes may have been populated after execution, policy evaluation, or human adjudication.

No model feature can be approved until a timestamped provenance source establishes its availability time and derivation chain.

## 3. Required provenance contract

For each field or evidence artifact proposed as an input, the owner must identify:

1. **Source artifact:** immutable artifact identifier and digest.
2. **Producer:** system or actor that produced the value, including version/identity where available.
3. **Event time:** when the underlying event occurred, with timezone/clock semantics.
4. **Availability time:** when the value became observable to the predictor, distinguished from event time.
5. **Ingestion/recording time:** when the benchmark collector recorded it.
6. **Derivation:** transformations, validators, policy evaluations, or human steps that produced the value.
7. **Reference-label relation:** confirmation that the value was not derived from `label.validity`, `claim.expected`, `change_event.changed`, adjudication, or a post-outcome process.
8. **Boundary decision:** whether availability time is at or before the declared prediction cutoff.
9. **Missingness:** explicit semantics for absent, null, late, or unverifiable provenance.
10. **Reviewer and approval:** accountable owner, evidence references, decision date, and contract version.

Event time and availability time must not be conflated. A historical event recorded only after the prediction cutoff is not automatically an eligible input.

## 4. Field groups requiring special scrutiny

| Field group | Paths | Why temporal provenance is required |
|---|---|---|
| Evidence provenance | `evidence.provenance`, `evidence.provenance_status`, `evidence.artifact_digest` | Status/digest may be computed or verified after the evidence event. |
| Execution | `execution.build_attestation`, `execution.build_identity`, `execution.test_build_identity`, `execution.test_identity` | Need build/test event times and attestation issuance/verification times. |
| Environment | `environment.configuration_digest`, `environment.runtime`, `environment.runtime_version` | Need capture time and proof values describe the environment at the prediction cutoff. |
| Dependency | `dependency.declared_version`, `dependency.resolved_version`, `dependency.verified` | Need distinguish declaration, resolution, and later verification. |
| Authorization | `authorization.authorization_evidence`, `authorization.decision` | Need policy evaluation time, decision actor, and whether decision precedes the benchmark prediction. |
| Observation | `observation.boundary`, `observation.observation_complete`, `observation.witness_result` | Need observation time and whether completeness/witness result is the outcome under evaluation. |
| Claim | `claim.predicate` | Need claim creation/version time and a check that its text does not disclose the expected outcome. |
| Scenario text/context | `scenario.description`, `scenario.scenario_family` | Need authoring time and review for synthetic template/label leakage. |
| Change event | `change_event.change_type`, `change_event.changed` | Outcome-side fields remain excluded initially; timestamps do not by themselves make the prohibited proxy safe. |

## 5. Required implementation/evidence options

The owner must select and document one authoritative source of temporal provenance before feature approval:

- Extend the record contract with explicit event-time and availability-time fields, if the producer can provide trustworthy values; or
- Maintain a separate immutable provenance manifest keyed by source artifact digest and JSON path, if timestamps belong to the collection system rather than the evidence record.

The chosen design must define clock source, timezone (UTC recommended), precision, ordering, signature/integrity protection where applicable, and behavior when provenance is missing or contradictory. Do not infer timestamps from file order, record IDs, labels, or generation conventions.

## 6. Gate decision

- Prediction-time boundary: ratified as temporary policy.
- Timestamp/availability-time fields observed in the 55-path inventory: none explicitly identified.
- Field-level temporal provenance: not established.
- Candidate feature approval: blocked; 0/55 approved.
- Source records/labels/archive/splits: unchanged.
- Benchmark release: not approved.

**Required next owner decision:** choose the authoritative temporal provenance source and approve its contract. Until then, fail closed: all candidate evidence fields remain excluded from model inputs.
