# NEVD v0.3 Prediction-Time Boundary and Temporary Field-Role Policy Ratification

**Status:** Owner-ratified temporary audit policy  
**Scope:** NEVD v0.3 benchmark design; conditional target `label.validity`  
**PR:** #93  
**Ratification record:** 2026-12-21

## Decision

The owner ratifies the proposed prediction-time boundary and conservative field-role partition as a **temporary audit policy** for the next NEVD v0.3 design and review steps.

This ratification is not a final model-feature allowlist, not approval to train or release a benchmark, and not approval to modify source records, labels, archive bytes, or split assignments.

## Prediction-time boundary

For the initial audit policy, candidate input information is limited to evidence and context demonstrably available before the reference validity label is assigned or adjudicated.

Exclude information created after that boundary, including post-decision outcomes and adjudication-derived information, unless a documented task-specific review establishes that the information was genuinely available at prediction time and is not a target proxy.

The authoritative timestamp and provenance for each candidate field remain to be established. Where availability time cannot be demonstrated, the field is unresolved and must not be treated as an approved input.

## Conservative field-role partition

The conservative partition in `NEVD_v0.3_PREDICTION_TIME_BOUNDARY_PROPOSAL.md` is ratified as a review starting point only:

- `label.*`: target/label-side or evaluation-only; never model input for the initial task.
- `claim.expected` and `change_event.changed`: potential direct target proxies; excluded from initial model inputs.
- Record, scenario, split, and evaluation identifiers/metadata: metadata/evaluation-only; not predictive features.
- Other observed fields: unresolved candidates until field-level semantic, temporal-provenance, and leakage review is complete.

No field is automatically approved as a model input by this decision. The proposed top-level partition does not authorize nested fields or exceptions. Any exception requires a documented field-level rationale and separate owner approval.

## Required controls before benchmark use

1. Complete a field-level audit of all observed paths, including temporal availability, provenance, semantics, null/absent behavior, and target-proxy risk.
2. Specify the 11 under-defined nested schema objects and validate the resulting normative schema.
3. Define label predicates, reason-code semantics, and the distinction (if any) between reason codes and evidence-debt codes.
4. Complete independent annotation and human adjudication under an approved guideline; the existing 500-record queue is not evidence of completed annotation.
5. Reassess split integrity and benchmark suitability after the above controls are complete.

## Non-mutation and release boundary

This ratification changes governance documentation only. It does not authorize changes to source JSONL records, labels, the source ZIP, or split assignments. Existing structural and semantic profiling remains exploratory evidence, not proof of semantic ground truth.

PR #93 must remain draft/open until its independent engineering and release gates are reviewed. This decision does not authorize merging the PR or declaring NEVD v0.3 benchmark-ready.
