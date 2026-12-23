# NEVD v0.2 Human Review Readiness Checklist

**Status:** PREPARATION — NOT AUTHORIZED TO START ANNOTATION  
**Source archive SHA-256:** `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`

## Required before annotation starts

- [ ] Dataset owner approves the benchmark task and prediction-time boundary.
- [ ] Dataset owner ratifies field-role partition for all 55 observed paths.
- [ ] Dataset owner approves the annotation guideline and predicate/reason-code definitions.
- [ ] Null versus absent semantics are defined.
- [ ] Two qualified independent annotators are assigned and conflicts checked.
- [ ] Independent adjudicator and escalation path are assigned.
- [ ] Source evidence is accessible to both reviewers and provenance is preserved.
- [ ] Annotation storage is access-controlled and append-only.
- [ ] Annotation template fields and confidence anchors are approved.
- [ ] Acceptance thresholds for agreement and unresolved cases are approved.
- [ ] Review queue is pinned to the immutable archive digest and exact artifact.
- [ ] Reviewer instructions prohibit access to original labels during first pass.

## Required after annotation

- [ ] 500 records reviewed, or sampling design and limitations documented.
- [ ] Per-reviewer class distributions reported.
- [ ] Raw agreement, confusion matrix, and Cohen's kappa reported with caveats.
- [ ] Disagreements, low-confidence cases, and guideline gaps adjudicated.
- [ ] Final adjudication outcomes stored separately from original labels.
- [ ] Any proposed source-label changes handled in a separately approved dataset version.
- [ ] Leakage tests rerun against ratified feature/target partition.
- [ ] Release gates re-evaluated with evidence links.

## Current decision

No annotation work is represented as completed. The current 500-record queue is an exploratory review queue. Gate B and Gate D remain OPEN; Gate E remains OPEN. The v0.2 archive and labels remain unchanged.
