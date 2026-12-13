# NAEOS Workload Identity Issuer Specification

**Document ID:** NAEOS-SEC-WID-001  
**Version:** 0.2.0  
**Status:** Ratified architectural baseline — technical parameters TBD; implementation not authorized  
**Date:** 2026-12-13  
**Scope:** First-party machine/workload identity for internal NAEOS service-to-service authentication.

> This specification is a design proposal. It does not authorize key generation, credential issuance, secret access, database changes, staging/production configuration, deployment, or governed tool execution.

## 1. Purpose and trust boundary

NAEOS requires a first-party workload identity authority for internal service-to-service authentication. This trust domain is separate from human authentication delegated to the currently selected external Supabase Auth issuer.

The system MUST distinguish:
- **Human principal:** authenticated person identified by the verified canonical tuple `(iss, sub)` from the configured human OIDC trust domain.
- **Workload principal:** a machine/service identity issued by the NAEOS workload authority, with a separate principal type and namespace.
- **OAuth client/application:** the client that obtained or presented a token; this is attribution metadata and MUST NOT be substituted for a human subject or workload identity.
- **Delegated actor:** an explicitly authorized human or workload acting for another subject under a separate delegation contract. Delegation is not implied by token forwarding.

A credential from one trust domain MUST NOT authenticate to an endpoint configured for the other trust domain. No implicit fallback, issuer guessing, claim-shape inference, or shared-audience shortcut is allowed.

## 2. Existing decisions and unresolved decisions

### 2.1 Recorded decisions carried forward

- Human session authentication uses Supabase Auth JWTs with **RS256 only**, as recorded in the Phase 5 IAM worksheet and ADR-005.
- Canonical human principal is verified `(iss, sub)`; `client_id` remains separate and MUST NOT fall back to `sub`.
- The human token profile has a maximum `exp - iat` lifetime of 900 seconds (15 minutes), subject to verification against the actual issuer configuration.
- Capability grants must come from server-controlled registry/grant state, deny by default. Generic authenticated roles, user metadata, model output, and caller input cannot grant NAEOS capabilities.
- A revocation lookup is required; authoritative source, consistency, cache, propagation, and recovery details remain open.
- Early-access partner boundaries are isolated per deployment. Shared claims-based multi-tenancy is not part of this workload-identity specification.

### 2.2 Ratified architectural direction

The maintainer has ratified the conservative WID-D01 through WID-D13 recommendations as architectural constraints. NAEOS is the target owner of internal workload-token issuance and signing-key lifecycle. Supabase Auth remains the external human IdP during the transition; it is not the issuer of internal workload credentials.

This ratification accepts trust-domain separation, dedicated workload verification, one exact service audience per token, server-controlled least-privilege capabilities, fail-closed revocation, no delegation in the initial MVP, and independent issuer/key/audience/registry boundaries per environment. It does not select unverified technical parameters or authorize implementation.

### 2.3 Technical parameters that remain TBD

| Decision | Required resolution |
|---|---|
| Workload issuer identifier | Stable HTTPS issuer URI per environment; production and non-production separated |
| Signing algorithm | One pinned asymmetric algorithm and key type; no algorithm negotiation |
| Key custody | Approved KMS/HSM or server-side secret boundary, access policy, backup and recovery |
| Token lifetime | Short maximum lifetime appropriate to workload risk; exact value ratified separately (human 900-second limit does not automatically apply) |
| Issuance bootstrap | How a workload proves its identity to the issuer before receiving a NAEOS token |
| Revocation authority | Durable source of truth, lookup key, propagation and fail-closed outage behavior |
| Capability vocabulary | Exact capability identifiers and resource/action binding |
| Delegation | Whether and how workload-on-behalf-of-human is permitted |
| Audit persistence | Durable schema, retention, access controls, and integrity guarantees |

## 3. Security invariants

1. **Issuer separation:** workload tokens are issued only by the NAEOS workload issuer. Human IdP tokens are never exchanged implicitly for workload identity.
2. **Audience restriction:** every workload token is minted for one explicit service audience (or a narrowly defined audience set approved by policy). No wildcard audience.
3. **Typed identity:** workload principal type is explicit and validated; it is not inferred from `client_id`, `sub` shape, role, or endpoint header.
4. **No self-grant:** the requesting workload, model, agent, prompt, or caller cannot choose or expand its own capabilities.
5. **Server-side grant:** capabilities are derived from a server-controlled workload registry and issuance policy. Token claims are outputs of that policy, not caller-supplied authority.
6. **Fail closed:** invalid, ambiguous, expired, revoked, unknown-key, unsupported-algorithm, or unverifiable credentials are rejected. Required revocation-state unavailability is denial, not fail-open.
7. **Short-lived credentials:** access tokens are short-lived; refresh credentials, if any, are not bearer-equivalent access tokens and require a separate design.
8. **No secret leakage:** private keys, bootstrap credentials, bearer tokens, and full authorization headers are never logged, returned in errors, or placed in evidence artifacts.
9. **Immutable attribution:** verified principal, issuer, audience, client, grant, and token identifiers are immutable request context, not mutable request payload or headers.
10. **Final-boundary authorization:** a workload token authenticates a workload; it does not itself authorize every action. Each endpoint/tool applies operation-specific policy at the enforcement boundary.

## 4. Proposed workload access-token profile

Use a signed JWT access token with a strict NAEOS-specific profile. The final claim names and standards alignment require review before implementation. Numeric token lifetime and clock-skew limits remain TBD; the human 900-second rule is not inherited.

| Claim / field | Requirement |
|---|---|
| `iss` | Exact configured NAEOS workload issuer URI |
| `sub` | Stable workload identifier from the server-side registry; unique within issuer |
| `aud` | One exact receiving-service audience per token; reject missing, wildcard, multiple, or unexpected audiences |
| `iat` | Required issuance timestamp |
| `nbf` | Required or explicitly profile-defined not-before timestamp |
| `exp` | Required expiry; enforce maximum `exp - iat` and clock-skew policy |
| `jti` | Unique token identifier for revocation and audit correlation |
| `kid` | Required JWT header key identifier; key must be active/trusted for this issuer |
| `typ` | Explicit access-token type (for example, `at+jwt`) if the selected profile adopts RFC 9068 |
| `naeos_principal_type` | Exact value `workload`; reject absent or unexpected value |
| `naeos_capabilities` | Bounded array of server-granted capability identifiers; never copied from caller input |
| `naeos_grant_version` | Version/revision of the server-side workload grant used at issuance |
| `client_id` | Optional separate client/application attribution only; never a substitute for `sub` |

The verifier MUST reject:
- tokens with duplicate or malformed security-critical claims;
- missing `iss`, `sub`, `aud`, `iat`, `exp`, `jti`, `kid`, or principal type;
- unsupported `alg`, `none`, symmetric algorithms, or algorithm/key-type mismatch;
- unknown issuer, audience, key, workload, grant version, or principal type;
- excessive token lifetime, invalid time ordering, unacceptable clock skew, or expired tokens;
- capabilities outside the server-side grant set or current allowlist;
- a token revoked by the authoritative revocation mechanism.

The verifier MUST validate the JWT header before selecting a key and MUST bind key lookup to the configured issuer. It MUST NOT follow token-supplied `jku`, `x5u`, embedded `jwk`, or other caller-controlled key references.

## 5. Workload registry and capability grants

A server-controlled registry is the source of truth for workload identity and authority. Each workload record should include:

- immutable workload identifier;
- lifecycle state (`pending`, `active`, `suspended`, `revoked`);
- owning environment and deployment boundary;
- allowed issuer and audience;
- approved authentication/bootstrap method;
- allowed capability identifiers and resource constraints;
- grant version and effective timestamps;
- credential/key binding metadata where applicable;
- operator/approver and change audit references.

Capability grants MUST be least-privilege and explicit. A capability should identify a bounded operation and, where relevant, resource class or resource identifier. Broad values such as `admin`, `*`, arbitrary scopes, or caller-defined strings are denied unless a separate reviewed policy explicitly defines them.

Issuance policy MUST compute the intersection of:
1. workload registry grants;
2. environment/deployment policy;
3. requested audience policy;
4. current workload lifecycle state.

A workload request may request a subset for token attenuation only if the issuer intersects it with the grant; it cannot request additional authority. An empty, malformed, or unknown capability request never expands authority.

## 6. Issuance protocol

The issuer MUST authenticate the calling workload before issuing an access token. The ratified preference is platform-native workload identity federation or mutually authenticated TLS; a short-lived one-time enrollment credential is a controlled fallback only. The exact bootstrap mechanism remains TBD until the threat model and platform evidence establish the trust chain. Static shared secrets are not the default and require documented compensating controls if considered.

The protocol must:
1. authenticate the caller using the approved bootstrap trust domain;
2. resolve an immutable workload identity from trusted server-side data;
3. check workload lifecycle and environment/deployment binding;
4. resolve current grants and policy version;
5. validate requested audience and optional attenuation request;
6. issue a short-lived token with server-derived claims;
7. record issuance metadata durably without recording the bearer token;
8. return the token only over an authenticated confidential channel.

The issuer MUST NOT accept `sub`, principal type, issuer, audience, capability grants, grant version, or key identifier as authoritative caller-supplied values.

Token renewal is a new issuance decision. A previous token does not automatically authorize renewal.

## 7. Signing-key lifecycle and JWKS

The signing algorithm and key custody technology remain TBD pending compatibility and provider evidence. The ratified constraint is one pinned asymmetric algorithm and a preference for non-exportable KMS/HSM custody where available and operationally supportable; no key creation is authorized by this specification.

The selected design MUST provide:
- private-key generation within an approved custody boundary;
- least-privilege signing access restricted to the issuer service;
- public-key distribution through an issuer-bound JWKS endpoint or equivalent authenticated mechanism;
- unique non-reused `kid` values;
- planned rotation with a bounded overlap period;
- emergency compromise procedure (stop signing, publish/activate replacement, revoke affected credentials, invalidate caches, investigate issuance);
- key retirement and deletion evidence;
- recovery and availability procedures that do not export private key material to application logs or ordinary CI artifacts.

Verifiers MUST pin issuer configuration, enforce the configured algorithm and key type, reject duplicate `kid` ambiguity, constrain JWKS response size/time, and refresh keys safely. Unknown-key refresh must be rate-limited to prevent attacker-triggered fetch amplification. Stale-key behavior during JWKS outage must be explicit and fail closed for keys not already trusted under the defined policy.

A JWKS key rotation is not a substitute for token revocation.

## 8. Revocation and compromise response

A durable revocation lookup is required by the recorded IAM decision. The design must select an authoritative store and define:
- revocation by `jti`, workload identity, grant version, key identifier, or a justified combination;
- consistency guarantees and maximum propagation delay;
- cache TTL and invalidation behavior;
- behavior when the revocation store is unavailable (deny protected operation);
- workload suspension/revocation and mass-revocation workflows;
- emergency signing-key compromise response;
- audit events for revoke, restore, and failed/indeterminate lookup.

A grant change must invalidate or constrain already-issued credentials within a defined maximum window. The implementation must not assume that changing the registry automatically changes claims in tokens already issued. Options include short token lifetimes plus grant-version checks or an online authorization/revocation check. Choose one explicit design and test its maximum stale-authority window.

## 9. Verification and authorization boundary

Provide a dedicated workload verifier and typed principal constructor, separate from the human OIDC verifier. The resulting request context should preserve at least:

- principal type;
- issuer and subject;
- workload registry identifier;
- audience;
- token identifier;
- client/application identifier, if present;
- granted capabilities and grant version;
- authentication method/key identifier;
- issuance/expiry timestamps;
- correlation identifier.

Every receiving service MUST configure accepted issuer(s), audience(s), and verifier profile explicitly. A generic verifier that accepts both token classes based on claims is prohibited.

Authentication middleware establishes identity only. Authorization must separately evaluate:
- endpoint/service audience;
- operation capability;
- resource constraints and ownership;
- current workload state and revocation;
- policy version and final-boundary conditions.

No capability in a token authorizes human-only actions, deployment operations, database administration, secret retrieval, or governed tool execution unless separately specified and accepted.

## 10. Audit and privacy

Record durable security events for:
- workload registration and lifecycle changes;
- grant creation, modification, suspension, and revocation;
- issuance success/denial;
- verifier rejection category;
- key creation/activation/rotation/retirement/compromise;
- revocation lookup outcomes;
- authorization decision and policy version;
- delegated actor information if delegation is later accepted.

Audit events should include stable workload ID, principal type, issuer, audience, `jti`, `kid`, grant version, decision, reason code, timestamp, correlation ID, and actor responsible for administrative changes. Do not store raw JWTs, private keys, bootstrap secrets, or authorization headers. Apply explicit access control, retention, integrity, redaction, and queryability requirements before claiming audit completeness.

## 11. Failure semantics

| Condition | Required behavior |
|---|---|
| Missing/invalid credential | Reject authentication |
| Human token presented to workload endpoint | Reject; do not fallback |
| Workload token presented to human endpoint | Reject; do not fallback |
| Unknown issuer/audience/key/subject | Reject |
| Unsupported algorithm or key mismatch | Reject |
| Expired/not-yet-valid/excessive lifetime | Reject |
| Workload suspended/revoked | Reject |
| Revocation lookup unavailable/indeterminate | Deny protected operation |
| JWKS unavailable and key not already trusted | Reject |
| Duplicate/ambiguous key ID | Reject |
| Registry/grant lookup unavailable | Do not issue token; deny protected operation |
| Unknown capability or resource binding | Deny; never silently broaden |
| Audit persistence required but unavailable | Fail closed for security-sensitive issuance/administrative mutation, according to an explicitly accepted availability policy |

## 12. Required negative and adversarial tests

Tests must be requirement-mapped and run in CI. At minimum:

### Token parsing and cryptography
- malformed compact JWT, malformed JSON, duplicate claims, invalid base64url;
- `alg=none`, wrong algorithm, symmetric algorithm, key-type mismatch;
- missing/unknown `kid`, duplicate `kid`, invalid signature;
- token-supplied `jku`, `x5u`, or embedded `jwk` ignored/rejected;
- wrong issuer, wrong audience, multiple/unexpected audience;
- missing or malformed `iat`, `nbf`, `exp`, `jti`, `sub`, principal type;
- expired, future-issued, not-yet-valid, invalid time ordering, excessive lifetime.

### Trust-domain separation
- valid human RS256 token rejected by workload verifier;
- valid workload token rejected by human verifier;
- same textual subject across human/workload issuers remains distinct;
- `client_id` cannot replace `sub` or workload registry identity;
- spoofed headers/body fields cannot change principal, issuer, audience, or capabilities.

### Issuance and capability control
- unknown, suspended, revoked, or wrong-environment workload cannot obtain token;
- caller-supplied `sub`, principal type, audience, grant version, or capability escalation is ignored/rejected;
- requested capability is intersected with registry grant;
- user metadata, generic role, model output, prompt injection, and request payload cannot grant capabilities;
- grant change and revocation invalidate authority within the defined maximum window;
- renewal rechecks workload state and current grant.

### Key lifecycle and resilience
- planned rotation, overlap, retirement, unknown-key refresh, and compromised-key response;
- JWKS outage, oversized response, malformed JWKS, duplicate key IDs, and refresh amplification;
- revocation/registry outage and indeterminate result fail closed;
- clock skew and time-boundary behavior deterministic.

### Audit and privacy
- issuance/revocation/admin events contain required attribution;
- no bearer token, private key, bootstrap secret, or authorization header appears in logs or evidence;
- required audit persistence outage follows the accepted fail-closed policy.

## 13. Implementation phases and gates

| Phase | Deliverable | Gate |
|---|---|---|
| WID-0 | Ratify trust-domain split, issuer URI, algorithm, audience model, bootstrap method, token lifetime, key custody, revocation design | Explicit maintainer decision + security review |
| WID-1 | Threat model and data-flow/sequence diagrams; abuse cases | Review accepted |
| WID-2 | Typed workload principal, registry and grant contract | Schema/API review; no production data changes |
| WID-3 | Issuer and signing-key integration | Non-production authorization explicitly granted; key custody validated |
| WID-4 | Dedicated verifier and audience enforcement | Negative tests and independent review |
| WID-5 | Revocation, rotation, and durable audit | Failure-injection and operational drills |
| WID-6 | Service integration | Each service has explicit audience/capability matrix |
| WID-7 | Production readiness | Separate production approval; no automatic promotion from staging |

## 14. Explicit non-goals

This specification does not:
- replace human Supabase Auth or change the accepted human RS256 profile;
- define shared multi-tenant identity;
- authorize human-to-workload delegation;
- authorize arbitrary agent execution or tool use;
- authorize database administration, secret access, infrastructure deployment, or production mutation;
- select a final signing algorithm or KMS/HSM vendor;
- implement token issuance, JWKS endpoints, registry storage, revocation storage, or audit schema;
- authorize changes to Supabase, `naeos.db`, staging, production, credentials, or secrets.

## 15. Acceptance checklist

The specification is ready for implementation planning only when maintainers have explicitly ratified:
- [ ] workload issuer URI and environment separation;
- [ ] signing algorithm and key type;
- [ ] key custody, access, rotation, compromise, and recovery;
- [ ] bootstrap authentication and enrollment;
- [ ] token claims, audience policy, and maximum lifetime;
- [ ] capability vocabulary, grant model, and attenuation behavior;
- [ ] revocation authority, consistency, cache, and outage behavior;
- [ ] typed principal and cross-domain verifier separation;
- [ ] durable audit fields, integrity, access, and retention;
- [ ] requirement IDs, test IDs, CI evidence, and independent security review.

The conservative architectural baseline is **ratified**, but workload identity remains **not implemented**. Technical parameters remain TBD, evidence gates remain open, and no implementation or deployment is authorized.
