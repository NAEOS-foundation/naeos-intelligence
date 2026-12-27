# Single-Maintainer Merge Governance Policy

**Document ID:** NAEOS-INT-GOV-001  
**Version:** 0.1.0  
**Status:** Draft — Proposed; not authoritative until accepted  
**Classification:** Governance  
**Scope:** Repository pull-request review and merge decisions where one maintainer is available

## 1. Purpose

Define a transparent, auditable pull-request workflow for a repository operated by a single active maintainer. The policy separates authorship, technical verification, review evidence, and merge authorization without pretending that maintainer self-review is independent review.

This document proposes a workflow only. It does not amend repository branch protection, waive DCO, approve any open pull request, or authorize governed execution.

## 2. Governing principles

1. **No self-authorization by an agent.** An AI agent may inspect, propose, edit, test, and report. It must not independently authorize or perform a merge.
2. **No false independence.** A maintainer's self-review is recorded as self-review, never as an independent review or second approval.
3. **Evidence before claims.** CI, tests, security scans, DCO status, review state, and mergeability must be observed on the exact head commit proposed for merge.
4. **Fail closed.** Missing, stale, ambiguous, or failed evidence blocks merge.
5. **No gate bypass.** Branch protection, required checks, DCO, security controls, and repository instructions remain binding.
6. **Risk is explicit.** Residual risk and unavailable independent review are recorded rather than silently accepted as zero risk.

## 3. Change-risk classification

Every pull request SHOULD be classified before merge.

| Class | Examples | Minimum review posture |
|---|---|---|
| R0 — Documentation-only | Typographical corrections, non-normative wording | Maintainer self-review may be sufficient if CI and policy gates pass |
| R1 — Routine implementation | Isolated behavior with bounded impact and tests | Maintainer self-review, focused tests, full required CI |
| R2 — Security-sensitive | Authentication, authorization, tenancy, secrets, data isolation, audit integrity, policy enforcement, execution boundaries | Independent qualified review required; if unavailable, HOLD / NO-GO |
| R3 — Irreversible or production-impacting | Credential issuance, schema/data migration with material impact, deployment, external side effects, governed execution | Explicit change authorization, independent review, rollback/evidence plan, and all domain-specific acceptance gates required |

Classification MUST be based on actual impact, not file extension or PR size. A documentation change that ratifies security architecture may be R2.

## 4. Maintainer self-review procedure

For R0 and eligible R1 changes, the sole maintainer MUST record a self-review containing:

- PR number, title, head SHA, and base SHA;
- intended behavior and explicit non-goals;
- changed paths and affected interfaces;
- architecture and security-boundary assessment;
- compatibility assessment, including external consumers where relevant;
- tests and CI run identifiers tied to the exact head SHA;
- unresolved findings and residual risks;
- merge recommendation: GO, HOLD, or NO-GO.

The review record MUST identify itself as **maintainer self-review**. It MUST NOT be represented as an independent review, security audit, or second-person approval.

For R2 and R3 changes, self-review is useful evidence but does not replace the required independent review or domain-specific acceptance. If a qualified independent reviewer is unavailable, the change remains unmerged unless a higher-level accepted policy explicitly defines a safe alternative for that specific class.

## 5. Verification and CI requirements

Before merge, the maintainer MUST verify:

1. The PR is open and targets the intended base branch.
2. The reviewed head SHA is unchanged since the review.
3. All required status checks pass on that exact head SHA.
4. Relevant tests cover success, failure, cancellation, malformed input, and security-negative paths as applicable.
5. Security scans and dependency checks complete successfully.
6. Required review threads are resolved.
7. The PR is mergeable under the active repository ruleset.
8. No unresolved blocking issue, regression, or incompatible contract change remains.

A green aggregate workflow MUST NOT be treated as proof that every required semantic, security, DCO, or compatibility gate has passed. Individual required jobs and their outcomes SHOULD be inspected for security-sensitive changes.

If the head SHA changes, affected review and verification evidence MUST be refreshed.

## 6. DCO and contribution policy

- Every commit subject to the repository's DCO policy MUST contain the required author-provided sign-off.
- A sign-off is an attestation by the commit author. The maintainer or an AI agent MUST NOT add a sign-off on behalf of another person.
- Missing sign-offs MUST be corrected through an author-authorized, repository-approved process before merge.
- Cryptographic commit signature verification and the DCO `Signed-off-by` trailer are distinct controls; one does not substitute for the other.
- CI success MUST NOT be represented as DCO compliance unless a DCO check actually ran and passed or commit-level evidence was separately inspected.

## 7. Merge authorization

A merge recommendation and a merge authorization are separate decisions.

- The maintainer makes the final merge decision after reviewing the evidence.
- The PR MUST satisfy the active GitHub ruleset and repository policy.
- The merge method MUST be one permitted by repository settings.
- An AI agent MUST NOT merge autonomously. A merge action requires an explicit instruction from the authorized maintainer for the identified PR.
- No one may lower or bypass a required gate solely to make a single-maintainer workflow easier.

## 8. Required hold / no-go conditions

The PR MUST remain unmerged when any of the following applies:

- required CI is failing, pending, stale, or tied to a different head SHA;
- DCO or contribution-policy compliance is unresolved;
- a required independent review for R2/R3 is unavailable;
- security-sensitive behavior or authorization boundaries are not adequately tested;
- downstream compatibility is materially uncertain;
- an unresolved review thread or blocking finding remains;
- the PR would authorize a capability whose separate governance acceptance has not occurred.

A documented risk acceptance MUST NOT override a mandatory legal, security, branch-protection, or domain-specific gate.

## 9. Required merge record

For each merged PR, record:

- PR URL and final head SHA;
- merge commit SHA and merge method;
- CI run identifiers and required check outcomes;
- review type (independent review or maintainer self-review);
- DCO status and evidence;
- compatibility assessment;
- residual risks and accepted deviations;
- explicit maintainer authorization reference.

## 10. Relationship to existing authority

This proposal is subordinate to `AGENTS.md`, `DOCUMENTATION-AUTHORITY.md`, accepted architecture and security requirements, repository rulesets, and applicable contribution policies. It does not silently amend or supersede them.

Acceptance requires maintainer review and an explicit decision. Until accepted, this document is informational and MUST NOT be used as authority to merge a PR or relax an existing control.

## 11. Review checklist

- [ ] Risk class assigned and justified.
- [ ] Self-review or independent review clearly identified.
- [ ] Exact head SHA reviewed.
- [ ] Required CI and security checks passed on that SHA.
- [ ] DCO and commit policy verified.
- [ ] API/event/downstream compatibility assessed.
- [ ] Blocking findings and review threads resolved.
- [ ] Domain-specific acceptance gates satisfied.
- [ ] Residual risks documented.
- [ ] Explicit maintainer merge authorization recorded.
