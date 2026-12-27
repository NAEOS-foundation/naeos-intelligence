# Workload Identity WID-2 — Registry and Grant Contract

**Document ID:** NAEOS-SEC-WID-REG-002  
**Version:** 0.1.0  
**Status:** Draft for architecture and independent security review — design-only  
**Date:** 2026-12-13  
**Depends on:** WID-0 ratified constraints; WID-1 threat model; WID-1 repository topology cross-check

> Logical contract only. This document does not authorize database schema, migrations, APIs, code, keys, credentials, token issuance, staging/production configuration, deployment, or governed execution.

## 1. Purpose and scope

Define the minimum logical contract for a server-controlled workload registry and capability-grant authority. The registry is the source of truth for workload identity and current authority. A signed workload token is a bounded, time-limited representation of a grant decision; it is not the grant authority itself.

WID-2 covers workload identity semantics, lifecycle, capability catalogue and grants, issuance decision contract, revocation and grant-version checks, audit events, administrative ownership, and negative acceptance criteria.

It does not select physical storage, SQL schema, endpoint paths, transport, bootstrap technology, issuer URI, signing algorithm, KMS/HSM, numeric token lifetime, cache TTL, or revocation consistency parameters.

## 2. Ratified invariants inherited from WID-0

1. Human and workload identities use separate trust domains, issuer configurations, verifiers, principal namespaces, and authorization paths.
2. Each workload token is issued for one exact receiving-service audience.
3. Workload capabilities are server-controlled and least-privilege.
4. The workload cannot grant itself authority; model output, prompts, user metadata, and caller-supplied claims cannot expand a grant.
5. Revocation and required authorization-state uncertainty fail closed.
6. Delegation is out of scope for the initial MVP.
7. Each environment has independent issuer, key set, audience namespace, and registry boundary.
8. Authentication does not imply authorization; receiving services enforce operation/resource policy at the final controllable boundary.

## 3. Logical workload record

This is a semantic model, not a physical database schema.

| Attribute | Meaning | Authority / constraints |
|---|---|---|
| workload_id | Immutable workload principal identifier | Assigned by NAEOS; never caller-selected |
| principal_type | Exact discriminator: workload | Server-set; immutable |
| environment_id | Owning environment boundary | Server-controlled; one environment only |
| display_name | Human-readable label | Non-authoritative metadata |
| owner_reference | Accountable owner/team/service | Must resolve to an accountable owner; not a credential |
| lifecycle_state | Current lifecycle state | Registry-controlled state machine |
| bootstrap_binding_reference | Reference to verified platform identity binding | Secret-free reference; mechanism TBD |
| audience_allowlist | Exact receiving-service audiences allowed | Registry-controlled; no wildcard |
| grant_version | Monotonically increasing grant revision | Incremented on every authority-affecting change |
| created_at / updated_at | Registry timestamps | Trusted server time |
| created_by / updated_by | Attributable administrative actors | Verified actor identity |
| approval_reference | Evidence of required approval | Required for privileged enrollment/grant changes |
| audit_reference | Correlation to durable lifecycle/grant events | Must resolve to protected audit evidence |

A workload identity is unique within its issuer/environment namespace. An identity is never reused after revocation. Re-enrollment after revocation creates a new identity and new audit history. No raw token, private key, bootstrap secret, or reusable credential is stored in the logical record.

## 4. Lifecycle state machine

| State | Meaning | May receive new token? | May call protected service? |
|---|---|---:|---:|
| pending | Enrollment created; proof/approval incomplete | No | No |
| active | Identity and grants approved | Yes, subject to policy | Yes, subject to current-state checks |
| suspended | Temporarily disabled pending review/incident resolution | No | No |
| revoked | Permanently disabled; terminal | No | No |

Permitted transitions:
- pending → active: verified bootstrap binding, owner validation, approved initial grants, required independent approval, durable audit.
- pending → revoked: authorized registry operator, reason, durable audit.
- active → suspended: authorized operator or automated security control, reason and attribution.
- active → revoked: authorized revocation authority, reason and attribution.
- suspended → active: explicit reinstatement approval, fresh binding/ownership validation, grant review, durable audit.
- suspended → revoked: authorized revocation authority, reason and durable audit.

Forbidden:
- pending → active based only on caller identity or model output;
- any transition out of revoked;
- self-approval of privileged grants;
- implicit reactivation because an external platform identity becomes available;
- token issuance while state is unknown, stale beyond an approved bound, pending, suspended, or revoked.

A state transition is successful only when state and required audit evidence are durably committed. The storage/transaction mechanism remains TBD.

## 5. Capability catalogue and grants

Each capability is a finite, versioned identifier mapped to concrete operations and resource constraints. Each catalogue entry must define a stable identifier, purpose, permitted operation, resource class/binding, receiving-service audience, risk classification, approval requirement, and deprecation status.

Unknown, wildcard, empty, malformed, deprecated, or unreviewed capabilities are denied. Values such as admin, *, arbitrary scopes, or free-form permission strings have no implicit meaning.

A grant binds workload_id, environment_id, catalogue capabilities, resource/action constraints, exact audience, effective time and optional expiry, grant_version, granting actor and approver, reason, and approval/audit references.

A grant is valid only when the workload is active, the grant is current, the audience and environment match, the capability remains approved, and resource constraints are satisfied.

The issuer computes:

effective_capabilities = registry_grants ∩ environment_policy ∩ audience_policy ∩ requested_attenuation

Requested attenuation is optional and may only reduce authority. It cannot add capabilities or widen resource constraints. Malformed or ambiguous attenuation causes denial. Token claims are signed outputs of this decision, not caller-supplied authority. Receiving services must still enforce operation/resource policy and required current-state checks.

## 6. Issuance contract (logical)

### Request

An authenticated workload requests a token using proof bound to its verified bootstrap identity, one exact receiving-service audience, optional capability attenuation, and a correlation identifier.

The request cannot authoritatively set workload_id, principal_type, issuer, grant_version, effective capabilities, token ID, issuance time, or expiry.

### Issuer decision sequence

1. Authenticate bootstrap proof under a separately approved profile.
2. Resolve workload identity from trusted proof-to-registry binding; caller-supplied ID is not proof.
3. Confirm workload belongs to the issuer environment.
4. Require lifecycle_state = active.
5. Resolve current grant and grant_version from authoritative registry.
6. Require exactly one allowed audience.
7. Compute capability intersection and resource constraints.
8. Confirm registry, revocation, and key state is determinate and current under the approved consistency contract.
9. Construct claims only from server-controlled values.
10. Sign only through the approved signing boundary.
11. Durably record issuance outcome before reporting success, according to the approved audit failure contract.
12. Return a token only if every required step succeeds.

Any failed, indeterminate, unavailable, stale, or unsupported dependency denies issuance. No cached state may broaden authority.

### Response

A successful response contains the access token and non-secret metadata needed by the workload, such as expiry and token identifier reference. It must not expose signing material, bootstrap secrets, registry internals, or other workloads' data. Errors use stable, non-sensitive categories and must not reveal whether another workload exists.

## 7. Revocation and grant-version contract

The logical revocation authority must support individual token revocation, workload suspension/revocation, signing-key disablement/revocation, and grant-version invalidation after authority changes.

A verifier/authorization boundary rejects when:
- token identifier is revoked;
- workload is not active;
- token grant_version differs from current authoritative grant_version;
- signing key is inactive or revoked;
- required revocation/grant state is unavailable or indeterminate;
- environment, issuer, or audience differs from configured trust.

The maximum stale-authority window must be defined and measured before protected integration. Revocation cache TTL, consistency model, propagation SLA, fallback behavior, and availability targets remain TBD. No default is implied.

## 8. Audit event contract

Enrollment, activation, suspension, reinstatement, revocation, grant change, issuance decision, signing operation, verification failure category, and privileged administration each produce a structured event.

Minimum logical fields: event_id; event_type; trusted occurred_at; environment_id; verified actor_type and actor_reference; affected workload_id; action/decision/outcome; grant_version; exact audience where applicable; non-bearer token reference; correlation_id; bounded reason_code; approval_reference; policy_version; and integrity metadata.

Events must not contain raw JWTs, private keys, bootstrap secrets, full authorization headers, or unnecessary personal data.

Sensitive registry/grant mutations and successful token issuance must not be reported as successful if required audit durability cannot be established. Transaction/outbox design and outage recovery remain TBD.

## 9. Administrative ownership and separation of duties

Logical responsibilities:
- Workload owner requests enrollment and states operational purpose; cannot self-assert verified identity or self-grant capabilities.
- Registry operator verifies ownership/binding and maintains lifecycle metadata; cannot approve their own privileged grant.
- Grant approver independently approves capability/resource scope.
- Security/revocation operator can suspend/revoke during incidents under audited break-glass policy; cannot erase audit history.
- Issuer runtime identity reads minimum registry/grant state and invokes signing boundary; cannot administer its own grants or registry authority.
- Independent auditor/reviewer has read-only evidence access.

Administrative actions require authenticated actor attribution, authorization, reason, correlation, and durable audit. Emergency action must be bounded and reviewed after the incident. Concrete role names, approver quorum, emergency access design, and account ownership remain TBD.

## 10. Negative and adversarial acceptance tests

These are proposed tests, not evidence of implementation or passing results.

| Test ID | Scenario | Expected result |
|---|---|---|
| WID-REG-001 | Caller supplies another workload_id with its own bootstrap proof | Reject or resolve only identity bound to verified proof |
| WID-REG-002 | Pending workload requests token | Deny |
| WID-REG-003 | Suspended workload reuses unexpired token | Deny at current-state authorization |
| WID-REG-004 | Revoked workload attempts reactivation | Deny; new enrollment identity required |
| WID-REG-005 | Caller/model requests wildcard or unknown capability | Deny; no grant expansion |
| WID-REG-006 | Requested attenuation is a subset of grant | Issue only authorized intersection |
| WID-REG-007 | Audience absent, multiple, wildcard, or not allowlisted | Deny |
| WID-REG-008 | Staging token presented in production | Deny |
| WID-REG-009 | Grant version changes after issuance | Old token denied within measured stale-authority bound |
| WID-REG-010 | Token identifier is revoked | Deny |
| WID-REG-011 | Revocation/registry state unavailable or indeterminate | Fail closed |
| WID-REG-012 | Non-issuer identity attempts signing operation | Deny and emit attributable event |
| WID-REG-013 | Workload owner approves own privileged grant | Deny or require independent approver |
| WID-REG-014 | Audit sink fails during privileged grant mutation | No unrecorded successful mutation |
| WID-REG-015 | Audit sink fails during issuance | No token success without required durable evidence |
| WID-REG-016 | Duplicate/ambiguous claims or malformed identifiers | Reject deterministically |
| WID-REG-017 | Token for service A presented to service B | Receiving verifier rejects |
| WID-REG-018 | Authentication succeeds but operation/resource capability is absent | Final authorization boundary denies |
| WID-REG-019 | Capability is deprecated or unknown | Deny |
| WID-REG-020 | Workload identity is reused after revocation | Reject reuse; require new identity and audit lineage |

Each implemented test must map to WID-1 threat IDs, a security requirement, an implementation boundary, and an auditable CI result.

## 11. Traceability

| Contract area | WID-1 threats/tests | Security requirements |
|---|---|---|
| Identity binding and lifecycle | TH-001, TH-014; TM-001/002/018 | SEC-AUTH-002, SEC-AUTH-003 |
| Human/workload separation | TH-002/003; TM-003/004 | SEC-AUTH-001/002/003 |
| Capability and grant control | TH-004/005/006/019; TM-005–009/023 | SEC-AC-001, SEC-AC-003, SEC-POL-001 |
| Audience/environment | TH-012/020; TM-016/024 | SEC-AUTH-003, SEC-AC-001 |
| Revocation/failure behavior | TH-010/013; TM-013/014/017 | SEC-POL-002, SEC-RES |
| Key/signing authority | TH-016; TM-020 | SEC-AC-001, SEC-AUD-001 |
| Audit and attribution | TH-007/017; TM-010/021 | SEC-AUTH-002, SEC-AUD-001/002/003 |
| Token parsing/profile | TH-008/009/011/015/018; TM-011/012/015/019/022 | SEC-INPUT-001, SEC-PRIV-001 |

## 12. Open decisions and evidence dependencies

| Decision | Status | Evidence required |
|---|---|---|
| Workload issuer URI per environment | TBD | Domain ownership, DNS, HTTPS, environment map |
| Signing algorithm/key type | TBD | Cryptographic review and provider support |
| KMS/HSM and signing IAM policy | TBD | Non-exportability, least privilege, audit, recovery |
| Bootstrap method | TBD | Platform identity/federation or mTLS trust-chain proof; replay protection |
| Registry persistence/transaction model | TBD | Architecture fit, durability, concurrency, migration/recovery analysis |
| Capability catalogue | TBD | Actual protected operations and resource model |
| Numeric token lifetime/clock skew | TBD | Threat rationale and measured runtime behavior |
| Revocation consistency/cache | TBD | Measured propagation, outage and stale-token tests |
| Audit persistence/integrity | TBD | Durability, integrity, retention, access, redaction, outage proof |
| Operational owners/approver separation | TBD | Accountable roles, access model, runbooks |
| Production topology | TBD | Hosting/network diagram and deployment evidence |

No parameter may be selected by copying a development default, human-token profile, provider example, or assumed platform capability.

## 13. Exit criteria and gate

WID-2 may be accepted as a design contract only after independent security review of this contract and WID-1 cross-check; resolution of conflicts with human IAM/ADR-005 without silent profile changes; capability-to-operation/resource mapping; ownership and separation-of-duties ratification; evidence plans for all TBD dependencies; review of revocation/audit failure semantics; and traceability review from contract to threat, requirement, and test.

**Current decision: WID-2 DESIGN DRAFT.** No database/API/code implementation is authorized. No keys, credentials, token issuance, endpoint activation, staging/production changes, deployment, or governed execution are authorized. PR #91 remains Draft and merge remains NO-GO pending complete CI and independent review.
