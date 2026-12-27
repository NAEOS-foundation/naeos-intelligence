# NEVD v0.3 Benchmark Target Ratification

**Status:** Ratified conditionally by project owner  
**Scope:** Benchmark target selection only  
**Effective decision:** `label.validity` is the primary target for the proposed NEVD v0.3 benchmark.

## 1. Ratified target

The benchmark task is a three-class classification task:

- `VALID`
- `INVALID`
- `INDETERMINATE`

The target field is `label.validity`.

This ratification selects the target; it does not establish that the current dataset is semantically adjudicated, benchmark-ready, or approved for model training or public release.

## 2. Mandatory safeguards before feature ratification

The following are excluded from the initial predictive input set:

- `claim.expected` — potential direct target proxy.
- `change_event.changed` — potential target proxy.
- All `label.*` fields — target or evaluation-side data.
- Record identifiers, scenario identifiers, split assignments, and evaluation-only metadata.

This is a conservative initial exclusion, not a complete final feature allowlist. Every candidate input must be reviewed against the prediction-time boundary and potential temporal, procedural, and indirect leakage.

## 3. Mandatory conditions before benchmark readiness

1. Define the prediction-time boundary and the information genuinely available at inference time.
2. Ratify a complete field-role partition: model input, target/label, metadata/evaluation-only, or unresolved.
3. Audit all candidate fields for direct and indirect target leakage.
4. Define label predicates, evidence semantics, reason-code vocabulary, and null-versus-absent semantics.
5. Complete and validate nested object contracts in the schema, including the 11 currently underspecified object containers.
6. Conduct independent human annotation and adjudication of the 500-record review queue under an approved protocol.
7. Report inter-annotator agreement, class-wise outcomes, disagreements, and adjudication results.
8. Reassess split integrity and benchmark suitability after the semantic and leakage reviews.

## 4. Non-authorizations

This target ratification does **not** authorize:

- Editing source records, labels, or the source archive.
- Treating exploratory profiling or AI-generated judgments as human adjudication.
- Treating the proposal schema as normative.
- Training or publishing a final benchmark before the mandatory conditions are met.
- Merging PR #93.

PR #93 must remain draft/open until its engineering and release gates are independently satisfied and the owner explicitly approves merge.

## 5. Current gate interpretation

- Structural: partial.
- Semantic: open.
- Reproducibility: partial.
- Human review: open.
- Benchmark suitability: open.

## 6. Decision record

The project owner approved `label.validity` as the primary benchmark target, conditionally, with the safeguards and release conditions above. Further decisions on feature allowlisting, label semantics, schema constraints, annotation policy, and release remain separate ratification steps.
