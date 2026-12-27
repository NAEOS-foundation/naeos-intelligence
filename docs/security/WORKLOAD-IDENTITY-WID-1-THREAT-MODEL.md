# WID-1 — Workload Identity Issuer Threat Model

**Document ID:** NAEOS-SEC-WID-TM-001  
**Version:** 0.1.0  
**Status:** Draft for security review — design-only; no implementation authorization  
**Date:** 2026-12-13  
**Related:** NAEOS-SEC-WID-001, NAEOS-SEC-WID-DEC-001, WID-D01–WID-D13

> This is a design-stage threat model. It does not authorize code changes, key generation, credential enrollment, token issuance, database/schema changes, secret access, staging/production configuration, deployment, endpoint activation, or governed execution.

## 1. Executive summary

WID-1 models the proposed NAEOS first-party workload identity system as a security authority that authenticates registered workloads, issues narrowly scoped workload access tokens, and enables receiving services to authenticate and authorize those workloads.

The primary objective is to prevent an untrusted caller, compromised workload, human identity token, or manipulated request from acquiring or exercising authority beyond a pre-approved workload grant.

The ratified architectural constraints are applied:
- human and workload identities use separate trust domains, issuers, verifiers, and principal types;
- each workload token is restricted to one exact receiving-service audience;
- capabilities are server-controlled, bounded, least-privilege, and deny-by-default;
- required revocation checks fail closed;
- delegation is prohibited in the initial MVP;
- issuer configuration, keys, audiences, and workload registries are isolated by environment.

**WID-1 conclusion:** the architecture can be threat-modeled at the control level, but it is not ready for implementation acceptance. Issuer URI, signing algorithm/key type, KMS/HSM, bootstrap mechanism, numeric token lifetime, registry source, revocation consistency/cache parameters, and audit persistence remain TBD. These are security-relevant dependencies, not values to guess.

## 2. Scope and boundary

### In scope
1. Workload registration, approval, suspension, and revocation.
2. Bootstrap authentication to the NAEOS issuer.
3. Server-side identity and grant resolution.
4. Token issuance, claims construction, and signing-key access.
5. JWKS/public-key distribution and verifier key selection.
6. Receiving-service authentication and operation-level authorization.
7. Revocation, grant-version changes, key rotation, and compromise response.
8. Security audit, attribution, privacy, and failure behavior.
9. Environment separation and cross-domain/cross-environment rejection.

### Out of scope
- Human Supabase Auth implementation changes or remediation of existing human verifier gaps.
- Human-to-workload or workload-to-human delegation.
- Agent/tool execution enablement or policy-enforcement changes.
- Selection or procurement of a cloud/KMS/HSM vendor.
- Final issuer URI, signing algorithm, numeric TTL, cache TTL, or provider configuration.
- Database schema/data/grants, credentials, keys, infrastructure, and deployment.
- Production readiness certification.

## 3. Security objectives

| ID | Objective / invariant | Failure consequence |
|---|---|---|
| WID-SO-01 | Only a pre-registered, active workload authenticated through approved bootstrap can obtain a token. | Workload impersonation |
| WID-SO-02 | Workload tokens cannot authenticate human routes; human tokens cannot authenticate workload routes. | Principal confusion |
| WID-SO-03 | Issuer, audience, algorithm, key, environment, and token type are pinned by verifier configuration. | Token/key substitution |
| WID-SO-04 | Subject, audience, grant version, and capabilities are derived from trusted server state. | Claim spoofing and privilege escalation |
| WID-SO-05 | Each token is valid for one exact receiving-service audience. | Lateral movement |
| WID-SO-06 | Capabilities are finite, operation/resource-bound, versioned, and deny-by-default. | Excessive authority |
| WID-SO-07 | Required registry, grant, revocation, or audit checks fail closed when unavailable or indeterminate. | Fail-open authorization |
| WID-SO-08 | Revocation and grant changes constrain issued tokens within a measured stale-authority window. | Persistent access after compromise |
| WID-SO-09 | Signing keys are protected, access-restricted, auditable, and rotatable. | Forged tokens |
| WID-SO-10 | Security events are attributable, integrity-protected, privacy-preserving, and retained under explicit policy. | Repudiation |
| WID-SO-11 | Environments have independent trust material and workload namespaces. | Cross-environment access |
| WID-SO-12 | Initial MVP has no delegated identity or implicit authority translation. | Confused-deputy behavior |

## 4. Assets and impact

| Asset ID | Asset | Required properties | Impact if compromised |
|---|---|---|---|
| WID-A01 | Signing private key / signing API | Confidentiality, integrity, controlled use, availability | Attacker can mint trusted tokens |
| WID-A02 | Workload registry | Integrity, authenticity, availability, auditability | Impersonation or unauthorized activation |
| WID-A03 | Capability grants and policy versions | Integrity, provenance, version consistency | Privilege escalation |
| WID-A04 | Bootstrap trust material/assertions | Authenticity, freshness, replay resistance | Unauthorized issuance |
| WID-A05 | Revocation and grant-version state | Integrity, consistency, availability | Revoked authority remains usable |
| WID-A06 | Issuer/environment configuration | Integrity and authenticity | Issuer confusion |
| WID-A07 | JWKS/public verification keys | Integrity, authenticity, availability | Key substitution or verifier outage |
| WID-A08 | Issued access tokens | Confidentiality, integrity, bounded lifetime/audience | Replay and unauthorized access |
| WID-A09 | Receiving verifier and authorization policy | Integrity and fail-closed behavior | Unauthorized operation |
| WID-A10 | Security audit records | Integrity, attribution, confidentiality, retention | Loss of incident evidence |
| WID-A11 | Environment boundary | Isolation and integrity | Staging/production crossover |
| WID-A12 | Clock/time source | Integrity, bounded skew, availability | Incorrect temporal validation |

## 5. Actors and trust assumptions

| Actor | Trust level | Capabilities / assumptions |
|---|---|---|
| Approved workload | Untrusted for authority claims; authenticated only after bootstrap | May request token and attenuation; cannot assert its own subject or grants |
| Compromised workload | Malicious | Can exfiltrate its own tokens, replay requests, and attempt lateral movement |
| External caller/network attacker | Untrusted | Can send malformed requests/tokens, replay credentials, manipulate headers, and cause resource exhaustion |
| Workload administrator/operator | Privileged human actor | Can request/approve lifecycle or grant changes only through controlled audited procedures |
| NAEOS issuer service | Trusted component, subject to compromise | Authenticates bootstrap identity, resolves grants, requests signing |
| KMS/HSM/signing provider | Trusted dependency; provider TBD | Enforces key custody and signing authorization |
| Receiving service | Trusted enforcement component, subject to misconfiguration | Validates token and independently authorizes operations |
| Human OIDC/Supabase Auth | Separate trust domain | Authenticates humans only; not a workload bootstrap authority by default |
| Registry/revocation/audit stores | Trusted data dependencies; implementation TBD | Provide authoritative state and durable records |
| Build/deployment platform | Privileged infrastructure dependency | Must not expose signing authority to arbitrary jobs or untrusted PR code |

### Trust assumptions requiring evidence
- Platform workload identity assertions are verifiable and bound to the intended runtime/workload.
- Issuer service identity is protected from arbitrary CI jobs and developer workstations.
- Registry/grant changes have authenticated approvers and durable actor attribution.
- KMS/HSM policy can restrict signing to the issuer identity and record privileged operations.
- Receiving services determine their own audience; callers cannot supply authoritative audience values.
- Clock synchronization and maximum skew can be measured and monitored.
- No assumption is made that the current evidence recorder, database, or Supabase configuration already satisfies these properties.

## 6. Data-flow and trust-boundary model

### 6.1 Logical components
- **C1 Workload runtime:** requests service access and authenticates to issuer using a yet-to-be-selected bootstrap method.
- **C2 Issuer API:** accepts bootstrap authentication and token requests.
- **C3 Registry/grant authority:** resolves active workload, environment, audience allowlist, capabilities, and grant version.
- **C4 Signing boundary:** performs asymmetric signing under restricted key custody.
- **C5 Issuer metadata/JWKS:** publishes issuer-bound public verification material.
- **C6 Receiving verifier:** validates token profile, signature, issuer, audience, time, and principal type.
- **C7 Authorization enforcement:** checks operation capability, resource binding, workload state, and revocation/grant version.
- **C8 Revocation authority:** answers authoritative token/workload/key/grant revocation checks.
- **C9 Security audit sink:** records issuance, administration, verification, revocation, and authorization events.
- **C10 Human identity provider:** separate human-only trust domain.

### 6.2 Logical data-flow diagram

    Workload Runtime
       | F1: bootstrap proof + token request
       v
    NAEOS Issuer API <------> Workload Registry / Grant Authority
       | F2: resolve active identity, audience, grants, version
       |
       +---- F3: signing request ----> Signing Boundary (KMS/HSM TBD)
       |                                  |
       |<----------- F4: signature -------+
       |
       +---- F5: issuance event --------> Security Audit
       |
       +---- F6: access token ----------> Workload Runtime
                                               |
                                               | F7: token + service request
                                               v
    Issuer Metadata / JWKS ----------> Receiving Service Verifier
                                               |
                       F8: revocation/grant check
                                               v
                                      Revocation Authority
                                               |
                       F9: operation/resource authorization
                                               v
                                      Policy Enforcement
                                               |
                       F10: decision/verifier event
                                               v
                                         Security Audit

    Human OIDC / Supabase Auth ---> Human Verifier
    (separate trust domain; no workload-token trust or implicit exchange)

### 6.3 Flow inventory

| Flow | From → To | Data | Required control |
|---|---|---|---|
| F1 | Workload → Issuer | Bootstrap assertion, requested audience, optional attenuation | Verify proof; reject caller-asserted identity/authority; replay protection |
| F2 | Issuer ↔ Registry | Workload lookup and grant state | Authenticated channel; integrity and consistency contract |
| F3/F4 | Issuer ↔ Signing boundary | Canonical claims/sign request and signature | Issuer-only signing permission; key never leaves custody boundary |
| F5 | Issuer → Audit | Issuance outcome and attribution | Durable event; no bearer token or secret |
| F6 | Issuer → Workload | Access token | Confidential authenticated transport; no token in logs |
| F7 | Workload → Receiving service | Token and operation request | TLS; strict verifier; request cannot override principal |
| F8 | Verifier → Revocation authority | Token/workload/key/grant identifiers | Authoritative lookup; fail closed on unknown/indeterminate |
| F9 | Verifier → Policy enforcement | Typed principal, operation, resource, policy version | Independent final-boundary authorization |
| F10 | Verifier/enforcement → Audit | Authentication and authorization outcomes | Durable, redacted, attributable records |
| Separate | Human IdP → Human verifier | Human OIDC token | Must never be accepted as workload proof or workload access token |

### 6.4 Trust boundaries

| Boundary | Threats | Mandatory design control |
|---|---|---|
| TB-01 Workload → Issuer | Spoofing, replay, request tampering | Verified platform identity/mTLS; server-side workload mapping |
| TB-02 Issuer → Registry | Tampering, stale grants, confused deputy | Authenticated service identity, integrity, explicit consistency |
| TB-03 Issuer → Signing boundary | Key misuse, privilege escalation | Non-exportable key, narrow signing identity, operation audit |
| TB-04 Issuer → Workload | Token theft/leakage | TLS, no logs, bounded TTL/audience |
| TB-05 Workload → Service | Replay, substitution, cross-service use | Exact audience, strict verifier, revocation |
| TB-06 Verifier → JWKS | SSRF, substitution, amplification | Pinned issuer metadata, no token-supplied key URLs, limits/cache |
| TB-07 Verifier → Revocation | Fail-open, stale cache | Authoritative lookup, measured cache bound, fail closed |
| TB-08 Security components → Audit | Repudiation, data leakage, event loss | Integrity controls, redaction, retention, outage policy |
| TB-09 Environment boundary | Cross-environment acceptance | Independent issuer, keys, audiences, registries |
| TB-10 Human/workload boundary | Token confusion | Dedicated verifier configuration and principal types |

## 7. STRIDE threat register

Severity is an initial qualitative design assessment, not a measured risk score. Likelihood remains unquantified until deployment topology and provider choices are known.

| Threat ID | STRIDE | Scenario | Impact | Required mitigation | Tests |
|---|---|---|---|---|---|
| WID-TH-001 | Spoofing | Caller supplies another workload's subject/registry ID | Critical | Resolve identity only from authenticated bootstrap and pre-approved registry binding | TM-001, 002 |
| WID-TH-002 | Spoofing | Human token presented to workload verifier | High | Separate issuer, verifier, audience, principal type; no fallback | TM-003 |
| WID-TH-003 | Spoofing | Workload token presented to human verifier | High | Human verifier pins human profile; reject workload token | TM-004 |
| WID-TH-004 | Tampering | Caller changes subject, audience, issuer, grant version, or capabilities | Critical | Server-derived claims, signature, strict schema, immutable principal context | TM-005, 006 |
| WID-TH-005 | Elevation | Workload requests wildcard/admin/ungranted capability | Critical | Finite catalogue, server-side intersection, resource binding, deny unknown | TM-007, 008 |
| WID-TH-006 | Elevation | Model output, prompt injection, or user metadata influences grants | Critical | Never derive authority from model/caller/user metadata | TM-009 |
| WID-TH-007 | Repudiation | Issuance/admin action lacks attributable actor or can be altered | High | Durable actor-attributed audit and integrity contract | TM-010 |
| WID-TH-008 | Information disclosure | Token/bootstrap secret/signing material appears in logs/artifacts | Critical | Structured redaction; no secret logging; artifact controls | TM-011 |
| WID-TH-009 | Denial of service | Unknown key IDs cause unbounded JWKS fetches | High | Rate-limited refresh, response limits, bounded cache | TM-012 |
| WID-TH-010 | Denial of service | Registry/revocation outage triggers unsafe fallback | Critical | Fail closed for issuance and protected actions | TM-013, 014 |
| WID-TH-011 | Tampering | Attacker supplies jku, x5u, or embedded jwk to substitute keys | Critical | Ignore/reject token-controlled key references; pin issuer/JWKS | TM-015 |
| WID-TH-012 | Spoofing/Elevation | Staging token accepted in production or vice versa | Critical | Separate issuer, keys, audience, registry, deployment identity | TM-016 |
| WID-TH-013 | Elevation | Old token works after grant reduction or suspension | Critical | Online revocation/grant-version check or proven stale-authority bound | TM-017 |
| WID-TH-014 | Spoofing/Tampering | Bootstrap assertion is replayed, cloned, or not runtime-bound | Critical | Freshness, audience/subject binding, replay protection, sender constraint | TM-018 |
| WID-TH-015 | Tampering | Duplicate claims, ambiguous JSON, malformed JWT, algorithm confusion | High | Strict parser; reject duplicate security claims; pin asymmetric algorithm | TM-019 |
| WID-TH-016 | Elevation | Compromised issuer identity uses signing API outside intended path | Critical | KMS policy scoped to issuer identity; audit, rate/authorization controls, emergency disable | TM-020 |
| WID-TH-017 | Repudiation/Tampering | Audit outage or mutation hides issuance/revocation | High | Explicit durability/integrity contract; fail closed for sensitive mutations | TM-021 |
| WID-TH-018 | Denial of service | Clock/time-source failure causes inconsistent acceptance | Medium–High | Defined skew/lifetime policy, trusted time, deterministic tests | TM-022 |
| WID-TH-019 | Elevation | Receiving service treats authentication as authorization | Critical | Independent operation/resource policy at final boundary | TM-023 |
| WID-TH-020 | Information disclosure/Elevation | Broad/shared audience enables lateral movement | High | One exact receiving-service audience per token | TM-024 |

## 8. Abuse cases

### AC-01 — Obtain a token as another workload
1. Attacker submits a victim workload identifier.
2. Attacker supplies forged or replayed bootstrap proof.
3. Issuer trusts caller-provided identity instead of trusted platform identity.
4. Issuer mints a token for the victim.

**Breakpoints:** authenticated bootstrap; immutable platform identity mapping; active registry check; replay protection; no caller-authoritative subject; issuance audit.

### AC-02 — Escalate capabilities
1. Workload requests admin, wildcard, or an ungranted capability.
2. Attacker places the capability in body, headers, metadata, or model output.
3. Issuer copies caller values into claims or verifier ignores current grant state.
4. Receiving service executes an unauthorized operation.

**Breakpoints:** server-side capability intersection; finite catalogue; resource binding; current grant version; final-boundary authorization; negative escalation tests.

### AC-03 — Reuse token across service or environment
1. Attacker obtains a token for service A or staging.
2. Attacker presents it to service B or production.
3. Verifier accepts a shared/wildcard audience or shared trust material.

**Breakpoints:** exact audience; separate issuer/key/registry per environment; pinned verifier config; cross-service and cross-environment rejection tests.

### AC-04 — Retain authority after revocation
1. Workload is suspended, grant reduced, or token revoked.
2. Attacker replays an already-issued token.
3. Verifier relies only on signature/expiry or stale cache without a measured bound.
4. Protected operation remains available.

**Breakpoints:** authoritative revocation/grant-version checks; measured propagation/cache bound; fail-closed outage behavior; stale-token tests.

### AC-05 — Forge verifier trust through token headers
1. Attacker constructs a token with attacker-controlled key URL/header data.
2. Verifier follows caller-controlled key reference.
3. Attacker signs with corresponding private key.
4. Verifier accepts forged identity.

**Breakpoints:** issuer-pinned key source; token header cannot select remote trust; strict key ID lookup; malicious-header tests.

## 9. Unresolved decisions and required evidence

| Dependency | State | Risk if guessed | Required evidence |
|---|---|---|---|
| Issuer URI and DNS ownership | TBD | Issuer collision/spoofing/environment confusion | NAEOS domain control, HTTPS, environment mapping, ownership record |
| Signing algorithm/key type | TBD | Crypto incompatibility or downgrade | Go/JWT library compatibility, provider support, independent review |
| KMS/HSM provider and policy | TBD | Exportable or broadly accessible signing key | Non-secret provider docs, non-exportability, IAM policy, audit/recovery proof |
| Bootstrap method | TBD | Impersonation, replay, cloned workload | Platform federation/mTLS proof, trust chain, threat analysis |
| Token lifetime and clock skew | TBD | Excessive stale-authority window or unstable verification | Threat-based TTL rationale, clock behavior, measured revocation propagation |
| Registry source | TBD | Unauthorized or stale identity/grant records | Ownership, availability, consistency, access control, audit evidence |
| Revocation source/cache | TBD | Revoked token remains accepted | Authority, consistency model, measured propagation/cache bounds, outage tests |
| Capability vocabulary | Conceptual | Ambiguous or overbroad grants | Finite catalogue, operation mapping, resource-binding rules |
| Audit persistence | TBD | Missing or mutable security evidence | Integrity, attribution, access, retention, redaction, outage behavior |
| Operational ownership | TBD | Unreviewed privileged changes | Accountable roles, approval separation, runbooks, access review |

No value may be inferred from a product default or copied from the human token profile without evidence and explicit decision.

## 10. Security test plan and traceability

These are proposed acceptance tests, not claims that tests already exist or pass.

| Test ID | Objective / threat | Scenario | Expected result |
|---|---|---|---|
| WID-TM-001 | SO-01 / TH-001 | Caller supplies victim workload ID with own bootstrap identity | Issuer resolves own registered identity or rejects; victim identity never minted |
| WID-TM-002 | SO-01 / TH-014 | Replay bootstrap assertion or use it from another runtime | Reject replay/runtime mismatch |
| WID-TM-003 | SO-02 / TH-002 | Valid human RS256 token sent to workload verifier | Reject; no fallback |
| WID-TM-004 | SO-02 / TH-003 | Valid workload token sent to human verifier | Reject; no fallback |
| WID-TM-005 | SO-04 / TH-004 | Tamper with signed subject, issuer, audience, grant version, or capabilities | Reject signature/claim validation |
| WID-TM-006 | SO-04 / TH-004 | Caller supplies privileged claims in issuance request | Ignore/reject caller authority; server-derived values only |
| WID-TM-007 | SO-06 / TH-005 | Request wildcard, unknown, or ungranted capability | Deny or intersect to authorized subset; never broaden |
| WID-TM-008 | SO-06 / TH-005 | Use valid capability against out-of-scope resource | Deny at resource authorization boundary |
| WID-TM-009 | SO-04 / TH-006 | Inject grants through prompt, model output, metadata, or generic role | No grant change; deny by default |
| WID-TM-010 | SO-10 / TH-007 | Administrative change without attributable actor | Reject/quarantine mutation; no silent success |
| WID-TM-011 | SO-10 / TH-008 | Exercise issuance/error paths with secret-canary values | No token/key/bootstrap secret/auth header in logs/artifacts |
| WID-TM-012 | SO-03 / TH-009 | Flood verifier with random key IDs | Bounded refresh rate, time, and resource use |
| WID-TM-013 | SO-07 / TH-010 | Registry unavailable during issuance | No token issued |
| WID-TM-014 | SO-07 / TH-010 | Revocation service unavailable/indeterminate during protected request | Protected operation denied |
| WID-TM-015 | SO-03 / TH-011 | Token contains attacker key URL or embedded key | Header references ignored/rejected; no attacker fetch |
| WID-TM-016 | SO-11 / TH-012 | Staging token presented to production and reverse | Both directions rejected |
| WID-TM-017 | SO-08 / TH-013 | Reduce grant/revoke workload, then replay old token | Rejected within measured stale-authority bound |
| WID-TM-018 | SO-01 / TH-014 | Forged, stale, wrong-audience, or cloned bootstrap assertion | Reject |
| WID-TM-019 | SO-03 / TH-015 | Duplicate claims, alg=none, symmetric algorithm, malformed JWT, key mismatch | Reject deterministically |
| WID-TM-020 | SO-09 / TH-016 | Non-issuer identity attempts signing API use | Deny and emit attributable event |
| WID-TM-021 | SO-10 / TH-017 | Audit persistence fails during issuance or privileged grant mutation | Follow explicit fail-closed policy; no unrecorded privileged success |
| WID-TM-022 | SO-03 / TH-018 | Clock skew, future iat, invalid ordering, boundary expiry | Reject outside explicit skew/lifetime policy |
| WID-TM-023 | SO-06 / TH-019 | Authenticated workload calls operation without mapped capability | Deny at final enforcement boundary |
| WID-TM-024 | SO-05 / TH-020 | Token for service A presented to service B | Reject exact audience mismatch |

### Test evidence rules
- Each implemented test must link to a stable requirement and threat ID.
- Positive tests alone do not satisfy a security requirement.
- Include missing, malformed, stale, duplicated, revoked, unavailable, and adversarial inputs.
- Failure injection must prove fail-closed behavior, not merely error logging.
- CI success is necessary but not sufficient; reviewers must inspect test intent, assertions, and execution boundary.
- No test may use real production credentials or private keys in repository artifacts.

## 11. Residual risk and go/no-go assessment

| Risk | Current assessment | Gate |
|---|---|---|
| Signing-key compromise | Unresolved until custody/provider policy proven | Blocks issuer implementation |
| Bootstrap impersonation/replay | Unresolved until platform trust chain selected/tested | Blocks issuer implementation |
| Revocation stale-authority window | Unquantified | Blocks protected service integration |
| Registry/grant integrity | Source and governance TBD | Blocks issuance |
| Cross-domain verifier separation | Requirement only; no workload verifier evidence | Blocks endpoint activation |
| Capability-to-operation mapping | Not yet catalogued | Blocks authorization integration |
| Audit integrity/outage semantics | Not yet proven | Blocks sensitive issuance/admin mutations |
| CI vulnerability scan failure on earlier PR head | Run #689 failed at govulncheck before remaining checks | Must be resolved and rerun on current head |

**WID-1 decision:** threat model baseline documented; implementation readiness is **NO-GO**. TBD dependencies and evidence gates remain open. No risk is accepted by this document.

## 12. WID-1 exit criteria

WID-1 may be accepted for design progression only after:
1. independent security review of this threat model and assumptions;
2. confirmation of system owners and operational responsibility;
3. architecture/data-flow review against actual hosting/runtime topology;
4. threat-to-requirement-to-test traceability review;
5. prioritization of critical/high threats and explicit residual-risk owners;
6. evidence plan for every TBD item in Section 9;
7. review of incident response for key compromise, bootstrap compromise, registry/revocation outage, and audit outage.

WID-1 acceptance does not authorize WID-2 schema/API implementation, WID-3 key integration, or environment changes. Those require separate explicit authorization.

## 13. Review record

| Reviewer | Outcome | Date | Evidence |
|---|---|---|---|
| Maintainer | Draft prepared for review; no implementation authorization | 2026-12-13 | PR #91 |
| Independent security reviewer | Pending | Pending | Required before design acceptance |

**Current status: WID-1 DRAFT — architecture-level threats and proposed tests documented; evidence and independent review pending.**
