# NEVD v0.3 — Trusted Clock Source Inventory and Evidence Collection

**Status:** Operational evidence collection template — not a ratified numeric tolerance policy  
**Purpose:** Identify actual timestamp-producing systems and collect evidence before proposing source-class uncertainty maxima.  
**Policy dependencies:** Trusted clock and uncertainty baseline; cutoff equality policy; RFC 3339 UTC serialization policy.

## 1. Current decision boundary

No numeric maximum uncertainty, universal tolerance, or source-class eligibility threshold is established by this document.

A protocol label (NTP, NTS, PTP, managed time service, or other) is not sufficient evidence of clock accuracy. A source class may be evaluated only after its actual deployment, configuration, monitoring, and observed error bounds are documented.

Do not infer a source system from the dataset, repository timestamps, CI timestamps, file metadata, ZIP ordering, or current time. Do not populate this inventory with assumed systems.

## 2. Inventory unit

Create one inventory row for each distinct clock domain and timestamp-producing component. Split rows when environments, regions, hosts, service configurations, synchronization authorities, or collector implementations differ materially.

Candidate timestamp roles:

- event_time_utc: originating system's event/audit time.
- available_at_utc: time the exact evidence value became available to the prediction process.
- captured_at_utc: manifest collector capture time.
- prediction_cutoff_utc: benchmark prediction boundary.

Do not treat these roles as interchangeable. A clock trusted for capture time is not automatically trusted for evidence availability time.

## 3. Required inventory fields

| Field | Required evidence |
|---|---|
| clock_source_id | Stable non-secret identifier for the clock authority or source. |
| system_id | Producer/collector system, service, component, and deployment environment. |
| timestamp_role | One of the roles listed above. |
| owner_ref | Accountable system owner/team reference. |
| clock_domain | Host, VM, container/node, managed service, or other clock domain. |
| sync_mechanism | Actual configured mechanism and implementation, not merely a protocol family. |
| sync_config_version | Version/digest/reference for relevant time-sync configuration. |
| time_authority_ref | Authoritative upstream time source identity and trust basis. |
| auth_mode | Authentication/protection mode, including NTS where actually configured; never include credentials or keys. |
| sync_state | Synchronized, unsynchronized, holdover, degraded, unknown, or source-native equivalent. |
| offset_observation | Measured offset, sign convention, unit, and measurement method. |
| uncertainty_bound | Defensible absolute error bound, unit, confidence/guarantee semantics, and derivation. |
| observed_at_utc | Canonical time of the offset/uncertainty measurement. |
| telemetry_ref | Retained metrics/log/audit evidence and immutable or tamper-evident locator. |
| telemetry_digest | SHA-256 digest or equivalent integrity reference for retained evidence. |
| clock_step_or_rollback | Evidence of step, slew, rollback, restart, leap handling, and reconciliation policy. |
| holdover_behavior | Maximum documented holdover conditions and how uncertainty grows; if unsupported, state unknown. |
| timestamp_resolution | Actual source resolution and serialization precision; distinguish resolution from accuracy. |
| ordering_support | Whether source-native monotonic/sequence ordering exists; supplemental only under the ratified equality policy. |
| collection_window | Start/end of evidence period, with coverage and gaps. |
| review_status | MISSING, INCOMPLETE, CONFLICTING, REVIEW_READY, REJECTED. |
| reviewer_ref | Accountable reviewer reference and review date. |

## 4. Evidence package per source

Attach or reference, without embedding secrets:

1. Time synchronization configuration and version.
2. Identity of upstream time authority and relevant trust/authentication configuration.
3. Raw or minimally transformed synchronization telemetry over a representative operating period.
4. Offset and uncertainty measurements with units, measurement method, sampling cadence, and worst observed values.
5. Evidence of monitoring coverage, gaps, alarms, and degraded/unsynchronized states.
6. Clock step/slew/rollback and restart handling.
7. Holdover behavior and error-bound growth, where applicable.
8. Timestamp resolution and serialization behavior.
9. Source-system audit/event records demonstrating how timestamp values are produced and retained.
10. Independent validation or calibration evidence, if available.

A summary screenshot without raw measurement context, source identity, time window, and integrity reference is not sufficient by itself to establish a defensible bound.

## 5. Source-class evaluation

Do not set a maximum uncertainty from a single best-case observation. For each proposed source class, the owner/reviewer must assess:

- whether the evidence covers the intended deployment configurations and failure modes;
- whether the claimed bound is guaranteed, statistically estimated, or merely observed;
- whether measurement instrumentation has its own uncertainty;
- whether worst-case offset, holdover, drift, network asymmetry, virtualization effects, and clock corrections are addressed;
- whether monitoring can detect when the bound is exceeded;
- whether the bound is enforced at runtime or only checked retrospectively;
- whether the evidence is recent enough and continuously retained;
- whether each timestamp role needs a different policy.

Only after this assessment may a separate proposal recommend a numeric maximum for a precisely defined source class. Owner ratification is required before such a maximum becomes normative.

## 6. Temporal classification remains unchanged

For estimate t, defensible absolute uncertainty u, and cutoff c:

- PRE_CUTOFF only when t + u <= c, subject to the ratified point-equality precedence below.
- POST_CUTOFF only when t - u > c.
- CUTOFF_OVERLAP when the interval cannot prove one side.
- UNVERIFIED when source, provenance, or uncertainty is missing or indefensible.
- If t == c, classify CUTOFF_EQUALITY_UNRESOLVED regardless of u or supplemental ordering claims; not eligible as pre-cutoff evidence.
- If t < c and t + u == c, the ratified inclusive interval rule permits PRE_CUTOFF only when all baseline trust checks pass.

Only PRE_CUTOFF satisfies temporal availability. Do not round, truncate, or adjust timestamps to pass the cutoff.

## 7. Collection worksheet

Copy this row for each actual clock domain. Leave unknown values explicitly as UNKNOWN; do not guess.

| clock_source_id | system_id/environment | timestamp_role | sync_mechanism/config_version | time_authority_ref | sync_state | offset + unit | uncertainty + unit/semantics | observed_at_utc | telemetry_ref + digest | resolution | review_status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | MISSING |

## 8. Acceptance gate before proposing numeric maxima

A source class is not ready for a numeric maximum proposal unless:

- [ ] Actual source and deployment scope are identified.
- [ ] Owner and timestamp role are identified.
- [ ] Configuration and time authority evidence are retained.
- [ ] Synchronization state and telemetry coverage are demonstrated.
- [ ] Offset and uncertainty measurement method is documented.
- [ ] Error-bound semantics and units are explicit.
- [ ] Degraded, holdover, rollback, restart, and monitoring-gap behavior is addressed.
- [ ] Evidence integrity and retention are established.
- [ ] Independent review is complete.
- [ ] Any proposed maximum is justified by evidence and submitted for explicit owner ratification.

## 9. Current status

- Actual clock sources inventoried in this document: **0**.
- Source-class numeric maximums ratified: **0**.
- Operational provenance entries created: **0**.
- Dataset v0.2 records/labels/splits modified: **No**.
- Model-input fields approved: **0/55**.
- Benchmark release approved: **No**.

This status is intentionally conservative. The next action is to supply actual source-system configuration and telemetry evidence; no numeric tolerance should be invented in its absence.
