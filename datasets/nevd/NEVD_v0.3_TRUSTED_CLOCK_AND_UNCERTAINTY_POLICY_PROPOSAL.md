# NEVD v0.3 Trusted Clock and Uncertainty Policy — Proposal

**Status:** PROPOSAL — NOT RATIFIED  
**Scope:** temporal provenance manifest v1  
**Related ratifications:** SHA-256 integrity baseline; RFC 3339 UTC serialization with literal `Z` and exactly six fractional digits.  
**Non-goals:** this document does not create provenance assertions, timestamp values, model-input approvals, or benchmark-release approval.

## 1. Decision sought

Ratify a conservative policy for (a) the clock/evidence source supporting each timestamp and (b) the treatment of clock uncertainty relative to the prediction-time cutoff.

## 2. Timestamp classes and authority

The three timestamp classes remain distinct:

- `event_time_utc`: time the source system says the underlying event occurred. Prefer the originating system's event record and its documented clock provenance. A source-provided timestamp is not automatically trusted merely because it is syntactically valid.
- `available_at_utc`: earliest time the exact evidence value was demonstrably accessible to the prediction process. Require an immutable or tamper-evident availability record (for example, an append-only ingestion/audit log, message-broker receipt record, or versioned object-store access/creation record) tied to the exact evidence identity and content digest. Event time alone cannot establish availability.
- `captured_at_utc`: time the manifest collector observed and recorded the assertion. Require a controlled collector identity, synchronized clock, and retained clock-health/offset evidence.

Do not substitute file modification time, Git commit time, ZIP member order, line order, manually entered dates, or current time for any of these values.

## 3. Clock trust hierarchy — proposed

Accept a timestamp only when its source and clock controls are documented and independently inspectable:

1. **Primary:** timestamp from the system of record, accompanied by immutable/tamper-evident event or audit evidence and documented clock synchronization/monitoring.
2. **For collector-generated capture time:** a managed time service or NTP deployment with authenticated time synchronization (prefer NTS where supported), plus retained synchronization state, measured offset, and health telemetry at capture.
3. **Specialized high-precision environments:** PTP may be used where the deployment requires it, provided the grandmaster/source identity, synchronization state, and measured error bound are retained.
4. **Unverified source:** manually supplied, timezone-naive, undocumented, or otherwise unbounded timestamps are not eligible for temporal eligibility decisions.

A protocol name (NTP, NTS, or PTP) by itself is not proof that a particular timestamp is accurate. Record the actual source, configuration/policy version, observation, and error bound.

## 4. Required clock evidence

Each provenance assertion must reference enough evidence to reproduce the trust decision:

- clock/source identifier and source type;
- system/service identity and environment;
- synchronization mechanism and policy/configuration version;
- synchronization status at the relevant time;
- measured offset and uncertainty/error bound, with units;
- measurement time and monitoring/evidence reference;
- evidence digest and immutable locator;
- collector identity for `captured_at_utc`.

If the source cannot provide a defensible uncertainty bound, mark temporal status `UNVERIFIED`; do not silently assume zero uncertainty.

## 5. Uncertainty model and cutoff rule

Represent the timestamp estimate as (t) and its defensible absolute uncertainty bound as (u). Its conservative interval is:

`[t - u, t + u]`

For prediction cutoff (c):

- **PRE_CUTOFF:** only if `t + u <= c`.
- **POST_CUTOFF:** only if `t - u > c`.
- **CUTOFF_OVERLAP:** if the interval intersects or straddles the cutoff without proving either side.
- **UNVERIFIED:** if (u), the clock source, or the timestamp's provenance is missing or not defensible.

Only `PRE_CUTOFF` may satisfy the temporal-availability requirement. `CUTOFF_OVERLAP` and `UNVERIFIED` fail closed and cannot authorize a feature as available at prediction time. Preserve the raw estimate, uncertainty, cutoff, and computed status so the decision is auditable.

Boundary equality is intentionally conservative: `t + u = c` is accepted as not later than the cutoff only if the underlying clock contract defines the bound as inclusive and all timestamps share the same canonical time basis. Otherwise mark unresolved.

## 6. No arbitrary universal tolerance

Do not ratify one global millisecond/second tolerance for all sources. Instead:

- every source class must publish a maximum permitted uncertainty appropriate to its timestamp semantics and capture mechanism;
- every assertion must include a measured or otherwise defensibly bounded uncertainty no greater than that source-class maximum;
- the source-class maximum and its rationale must be versioned and approved before use;
- regardless of the source-class maximum, the interval must satisfy the cutoff rule above.

If no source-class bound has been approved, the source remains ineligible. This avoids inventing a precision guarantee and prevents a broad tolerance from allowing post-cutoff evidence to leak into model inputs.

## 7. Failure handling

Fail closed on missing clock telemetry, unsynchronized/holdover state without a valid bound, clock step or rollback without reconciliation evidence, conflicting time sources, unknown leap-second handling, invalid timestamp serialization, or uncertainty that overlaps the cutoff. Do not repair or round timestamps to make them pass.

## 8. Manifest and audit requirements

Keep the approved serialization format: RFC 3339 UTC, literal `Z`, exactly six fractional digits. Store uncertainty separately with explicit units and a defined representation; do not encode uncertainty by changing timestamp precision. The manifest's SHA-256 digest protects integrity only and does not authenticate the assertion author or prove clock accuracy.

## 9. Owner decisions still required

1. Ratify or amend the source hierarchy and evidence requirements.
2. Ratify or amend the interval-based cutoff rule.
3. Approve source-class maximum uncertainty values only after the actual source systems and their telemetry are identified.
4. Decide whether equality at the cutoff is accepted under an inclusive-bound contract.
5. Define clock rollback, holdover, leap-second, and source-conflict handling for the selected deployment.

Until those decisions and source evidence exist, do not implement an operational provenance validator or populate manifest entries. No field is approved as a model input (current audit: 0/55).

## 10. Change-control boundary

This is a non-normative proposal. It does not modify the NEVD v0.2 archive, records, labels, or split assignments. It does not approve benchmark release, PR merge, or operational timestamp generation.
