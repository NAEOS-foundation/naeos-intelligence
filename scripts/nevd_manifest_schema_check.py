#!/usr/bin/env python3
"""Full Draft 2020-12 validation for NEVD manifest entries.

Only synthetic fixtures are used by --self-test. This tool does not verify
external evidence, RFC 8785 digest truth, archive resolution, trusted-clock
claims, or cross-entry supersession invariants.
"""
from __future__ import annotations

import argparse
import copy
import json
import pathlib
import sys
import hashlib
from typing import Any

import rfc8785
from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError, ValidationError


def load_schema(path: pathlib.Path) -> dict[str, Any]:
    schema = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(schema, dict):
        raise ValueError("schema root must be a JSON object")
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        raise ValueError("schema must explicitly declare Draft 2020-12")
    Draft202012Validator.check_schema(schema)
    return schema


def make_validator(schema: dict[str, Any]) -> Draft202012Validator:
    checker = FormatChecker()
    if "date-time" not in checker.checkers or "uuid" not in checker.checkers:
        raise RuntimeError("required date-time/uuid format checkers are unavailable")
    return Draft202012Validator(schema, format_checker=checker)



def jcs_canonical_bytes(value: Any) -> bytes:
    """Return RFC 8785 canonical UTF-8 bytes for a JSON-compatible value."""
    return rfc8785.dumps(value)


def jcs_sha256(value: Any) -> str:
    """SHA-256 of the RFC 8785 canonical representation of a JSON value."""
    return hashlib.sha256(jcs_canonical_bytes(value)).hexdigest()


def entry_integrity_payload(entry: dict[str, Any]) -> dict[str, Any]:
    """Copy an entry and exclude the complete integrity member from its digest scope."""
    if not isinstance(entry, dict) or "integrity" not in entry:
        raise ValueError("entry must be an object containing integrity")
    payload = copy.deepcopy(entry)
    del payload["integrity"]
    return payload


def verify_entry_integrity(entry: dict[str, Any]) -> tuple[bool, str]:
    """Verify a synthetic entry's ratified SHA-256/JCS integrity assertion."""
    integrity = entry.get("integrity") if isinstance(entry, dict) else None
    if not isinstance(integrity, dict):
        return False, "integrity must be an object"
    if integrity.get("algorithm") != "sha-256":
        return False, "unsupported integrity algorithm"
    digest = integrity.get("digest")
    if not isinstance(digest, str) or len(digest) != 64:
        return False, "integrity digest must be a 64-character SHA-256 hex string"
    try:
        expected = jcs_sha256(entry_integrity_payload(entry))
    except (TypeError, ValueError, rfc8785.CanonicalizationError) as exc:
        return False, f"canonicalization failed: {exc}"
    return (digest == expected, "" if digest == expected else "integrity digest mismatch")


def run_jcs_self_test() -> dict[str, Any]:
    """Run fixed canonical-byte and digest vectors plus integrity-scope tests."""
    vectors = [
        (
            "object_property_order",
            {"b": 2, "a": 1},
            b'{"a":1,"b":2}',
            "43258cff783fe7036d8a43033f830adfc60ec037382473548ac742b888292777",
        ),
        (
            "ecmascript_number_serialization",
            {"numbers": [333333333.33333329, 1e30, 4.50, 2e-3, 1e-27]},
            b'{"numbers":[333333333.3333333,1e+30,4.5,0.002,1e-27]}',
            "7c892d3452ad85ad65857a43e8dcac93b79475d2334fc3e85bac5c599142c158",
        ),
        (
            "utf8_unicode_values",
            {"z": "☃", "a": "é"},
            '{"a":"é","z":"☃"}'.encode("utf-8"),
            "0fcf4c0109471d0accfecedf4dc423dea7bf35e94388293cba07dc89e2a481f6",
        ),
    ]
    results = []
    for name, value, expected_bytes, expected_digest in vectors:
        actual_bytes = jcs_canonical_bytes(value)
        actual_digest = hashlib.sha256(actual_bytes).hexdigest()
        results.append({
            "case": name,
            "passed": actual_bytes == expected_bytes and actual_digest == expected_digest,
            "canonical_utf8": actual_bytes.decode("utf-8"),
            "sha256": actual_digest,
        })

    base = synthetic_entry()
    payload = entry_integrity_payload(base)
    expected_integrity = jcs_sha256(payload)
    valid_entry = copy.deepcopy(base)
    valid_entry["integrity"]["digest"] = expected_integrity
    valid_ok, valid_error = verify_entry_integrity(valid_entry)

    tampered = copy.deepcopy(valid_entry)
    tampered["producer_version"] = "tampered"
    tampered_ok, tampered_error = verify_entry_integrity(tampered)

    integrity_mutation = copy.deepcopy(valid_entry)
    # Mutate a member inside the integrity object while preserving the digest.
    # The complete object is excluded from the entry-digest payload by contract.
    integrity_mutation["integrity"]["fixture_annotation"] = "outside-digest-scope"
    excluded_ok, excluded_error = verify_entry_integrity(integrity_mutation)

    results.extend([
        {"case": "entry_integrity_valid", "passed": valid_ok, "error": valid_error},
        {"case": "entry_integrity_detects_payload_tampering", "passed": not tampered_ok and tampered_error == "integrity digest mismatch", "error": tampered_error},
        {"case": "complete_integrity_object_excluded_from_payload", "passed": excluded_ok, "error": excluded_error},
    ])
    return {
        "fixture_type": "synthetic_only",
        "canonicalization": "RFC 8785 JSON Canonicalization Scheme",
        "digest": "SHA-256 lowercase hex",
        "entry_digest_scope": "complete integrity object excluded",
        "case_count": len(results),
        "passed_count": sum(item["passed"] for item in results),
        "failed_count": sum(not item["passed"] for item in results),
        "passed": all(item["passed"] for item in results),
        "results": results,
    }


def synthetic_entry() -> dict[str, Any]:
    stamp = "2026-12-22T12:00:00.123456Z"
    return {
        "manifest_entry_id": "123e4567-e89b-42d3-a456-426614174000",
        "manifest_version": "1.0.0",
        "source_archive_sha256": "a" * 64,
        "source_record_id": "synthetic-record-001",
        "source_json_pointer": "/evidence/items/0",
        "source_value_sha256": "b" * 64,
        "source_artifact_sha256": None,
        "source_artifact_ref": None,
        "producer": {"producer_id": "synthetic-producer", "producer_type": "SYSTEM"},
        "producer_version": "fixture-1",
        "event_time_utc": stamp,
        "available_at_utc": stamp,
        "captured_at_utc": stamp,
        "clock_evidence_ref": "synthetic://clock/evidence-1",
        "uncertainty": {
            "absolute_bound": 0.001,
            "unit": "seconds",
            "method": "synthetic-fixture",
            "evidence_ref": "synthetic://clock/measurement-1",
        },
        "derivation_ref": None,
        "evidence_refs": ["synthetic://evidence/1"],
        "verification_status": "VERIFIED",
        "field_contract_ref": "synthetic://contract/field-1",
        "reviewer_ref": None,
        "supersedes_entry_id": None,
        "integrity": {"algorithm": "sha-256", "digest": "c" * 64},
    }


def error_messages(validator: Draft202012Validator, instance: Any) -> list[str]:
    errors = sorted(
        validator.iter_errors(instance),
        key=lambda error: (list(map(str, error.absolute_path)), error.message),
    )
    return [
        f"{'/'.join(map(str, error.absolute_path)) or '$'}: {error.message}"
        for error in errors
    ]


def run_self_test(validator: Draft202012Validator) -> dict[str, Any]:
    base = synthetic_entry()
    nullable = copy.deepcopy(base)
    nullable.update({
        "source_value_sha256": None,
        "available_at_utc": None,
        "clock_evidence_ref": None,
        "uncertainty": None,
        "evidence_refs": [],
        "verification_status": "UNVERIFIED",
    })

    cases: list[tuple[str, dict[str, Any], bool]] = [
        ("valid_verified_entry", base, True),
        ("valid_nonverified_nullable_fields", nullable, True),
        ("missing_required_field", {k: v for k, v in base.items() if k != "captured_at_utc"}, False),
        ("malformed_source_archive_digest", {**base, "source_archive_sha256": "xyz"}, False),
        ("malformed_source_value_digest", {**base, "source_value_sha256": "xyz"}, False),
        ("malformed_timestamp_precision", {**base, "captured_at_utc": "2026-12-22T12:00:00Z"}, False),
        ("impossible_calendar_timestamp", {**base, "captured_at_utc": "2026-02-30T12:00:00.123456Z"}, False),
        ("timestamp_with_non_utc_offset", {**base, "captured_at_utc": "2026-12-22T12:00:00.123456+00:00"}, False),
        ("verified_unknown_producer", {**base, "producer": {"producer_id": "unknown", "producer_type": "UNKNOWN"}}, False),
        ("verified_without_availability_time", {**base, "available_at_utc": None}, False),
        ("verified_without_clock_evidence", {**base, "clock_evidence_ref": None}, False),
        ("verified_without_uncertainty", {**base, "uncertainty": None}, False),
        ("verified_incomplete_uncertainty", {**base, "uncertainty": {"absolute_bound": 0.001}}, False),
        ("verified_without_evidence", {**base, "evidence_refs": []}, False),
        ("invalid_uuid", {**base, "manifest_entry_id": "not-a-uuid"}, False),
        ("malformed_json_pointer_escape", {**base, "source_json_pointer": "/evidence/bad~2token"}, False),
        ("root_json_pointer", {**base, "source_json_pointer": ""}, False),
        ("extra_top_level_property", {**base, "unexpected": True}, False),
        ("extra_nested_property", {**base, "producer": {**base["producer"], "unexpected": True}}, False),
        ("negative_uncertainty", {**base, "uncertainty": {**base["uncertainty"], "absolute_bound": -0.1}}, False),
    ]

    results = []
    for name, fixture, expected_valid in cases:
        errors = error_messages(validator, fixture)
        actual_valid = not errors
        results.append({
            "case": name,
            "expected_valid": expected_valid,
            "actual_valid": actual_valid,
            "passed": actual_valid == expected_valid,
            "errors": errors[:5],
        })
    return {
        "fixture_type": "synthetic_only",
        "validator": "python-jsonschema Draft202012Validator",
        "format_assertions": ["date-time", "uuid"],
        "case_count": len(results),
        "passed_count": sum(item["passed"] for item in results),
        "failed_count": sum(not item["passed"] for item in results),
        "passed": all(item["passed"] for item in results),
        "results": results,
    }



def logical_source_key(entry: dict[str, Any]) -> tuple[str, str, str]:
    fields = ("source_archive_sha256", "source_record_id", "source_json_pointer")
    values = tuple(entry.get(field) for field in fields)
    if any(not isinstance(value, str) or not value for value in values):
        raise ValueError("logical source key fields must be non-empty strings")
    return values  # type: ignore[return-value]


def validate_supersession_graph(entries: list[dict[str, Any]]) -> list[str]:
    """Validate append-only linear supersession chains across synthetic entries."""
    errors: list[str] = []
    by_id: dict[str, dict[str, Any]] = {}
    keys: dict[str, tuple[str, str, str]] = {}
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            errors.append(f"entry[{index}]: entry must be an object")
            continue
        entry_id = entry.get("manifest_entry_id")
        if not isinstance(entry_id, str) or not entry_id:
            errors.append(f"entry[{index}]: missing/invalid manifest_entry_id")
            continue
        try:
            keys[entry_id] = logical_source_key(entry)
        except ValueError as exc:
            errors.append(f"{entry_id}: {exc}")
            continue
        if entry_id in by_id:
            errors.append(f"duplicate manifest_entry_id: {entry_id}")
        else:
            by_id[entry_id] = entry

    successors: dict[str, list[str]] = {entry_id: [] for entry_id in by_id}
    for entry_id, entry in by_id.items():
        predecessor = entry.get("supersedes_entry_id")
        if predecessor is None:
            continue
        if not isinstance(predecessor, str) or predecessor not in by_id:
            errors.append(f"{entry_id}: supersession target missing: {predecessor}")
            continue
        if predecessor == entry_id:
            errors.append(f"{entry_id}: self-cycle is prohibited")
            continue
        if keys[entry_id] != keys[predecessor]:
            errors.append(f"{entry_id}: supersession crosses logical source key")
            continue
        successors[predecessor].append(entry_id)

    for predecessor, children in successors.items():
        if len(children) > 1:
            errors.append(
                f"{predecessor}: branching supersession has {len(children)} successors"
            )

    # Iterative traversal avoids Python recursion limits on long valid chains.
    completed: set[str] = set()
    for start in by_id:
        if start in completed:
            continue
        path: set[str] = set()
        node = start
        while node not in completed:
            if node in path:
                errors.append(f"supersession cycle detected at {node}")
                break
            path.add(node)
            children = successors.get(node, [])
            if len(children) != 1:
                break
            node = children[0]
        completed.update(path)

    grouped: dict[tuple[str, str, str], list[str]] = {}
    for entry_id, key in keys.items():
        if entry_id in by_id:
            grouped.setdefault(key, []).append(entry_id)

    for key, ids in grouped.items():
        roots = [entry_id for entry_id in ids if by_id[entry_id].get("supersedes_entry_id") is None]
        heads = [entry_id for entry_id in ids if len(successors.get(entry_id, [])) == 0]
        if len(roots) != 1:
            errors.append(f"logical source {key}: expected one chain root, found {len(roots)}")
        if len(heads) != 1:
            errors.append(f"logical source {key}: expected one active head, found {len(heads)}")

        if len(roots) == 1:
            reached: set[str] = set()
            stack = [roots[0]]
            while stack:
                node = stack.pop()
                if node in reached:
                    continue
                reached.add(node)
                stack.extend(successors.get(node, []))
            if set(ids) != reached:
                errors.append(f"logical source {key}: supersession chain is disconnected")

    return sorted(set(errors))


def run_supersession_self_test() -> dict[str, Any]:
    base = synthetic_entry()
    def entry(entry_id: str, supersedes: str | None = None, record_id: str | None = None) -> dict[str, Any]:
        item = copy.deepcopy(base)
        item["manifest_entry_id"] = entry_id
        item["supersedes_entry_id"] = supersedes
        if record_id is not None:
            item["source_record_id"] = record_id
        return item

    a = "123e4567-e89b-42d3-a456-426614174001"
    b = "123e4567-e89b-42d3-a456-426614174002"
    c = "123e4567-e89b-42d3-a456-426614174003"
    d = "123e4567-e89b-42d3-a456-426614174004"
    cases: list[tuple[str, list[dict[str, Any]], bool]] = [
        ("single_entry_root_and_active_head", [entry(a)], True),
        ("valid_linear_supersession_chain", [entry(a), entry(b, a), entry(c, b)], True),
        ("missing_supersession_target", [entry(b, a)], False),
        ("self_supersession_cycle", [entry(a, a)], False),
        ("two_entry_cycle", [entry(a, b), entry(b, a)], False),
        ("branching_supersession", [entry(a), entry(b, a), entry(c, a)], False),
        ("cross_logical_source_supersession", [entry(a), entry(b, a, "different-record")], False),
        ("duplicate_entry_id", [entry(a), entry(a)], False),
        ("disconnected_chains_same_source", [entry(a), entry(b, None), entry(c, a)], False),
        ("two_independent_source_keys", [entry(a), entry(b, None, "record-002")], True),
        ("missing_logical_source_key_fails_closed", [{**entry(a), "source_record_id": None}], False),
        ("long_chain_avoids_recursion_limit", [entry(f"123e4567-e89b-42d3-a456-{i:012d}", None if i == 0 else f"123e4567-e89b-42d3-a456-{i-1:012d}") for i in range(1200)], True),
    ]
    results = []
    for name, fixtures, expected_valid in cases:
        errors = validate_supersession_graph(fixtures)
        actual_valid = not errors
        results.append({
            "case": name,
            "expected_valid": expected_valid,
            "actual_valid": actual_valid,
            "passed": actual_valid == expected_valid,
            "errors": errors,
        })
    return {
        "fixture_type": "synthetic_only",
        "invariants": [
            "unique manifest_entry_id",
            "supersession target exists",
            "no self-reference or cycles",
            "same logical source key across a supersession edge",
            "at most one successor per entry",
            "exactly one root and one active head per logical source key",
            "all entries for a logical source key form one connected chain",
        ],
        "case_count": len(results),
        "passed_count": sum(item["passed"] for item in results),
        "failed_count": sum(not item["passed"] for item in results),
        "passed": all(item["passed"] for item in results),
        "results": results,
    }

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--schema", type=pathlib.Path, required=True)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--input", type=pathlib.Path)
    parser.add_argument("--output", type=pathlib.Path)
    args = parser.parse_args()

    report: dict[str, Any] = {
        "validator": "python-jsonschema Draft202012Validator",
        "schema_path": str(args.schema),
        "scope": "Draft 2020-12 schema validation with explicit date-time and uuid format assertions",
        "synthetic_only": bool(args.self_test),
        "operational_manifest_authorized": False,
    }
    try:
        schema = load_schema(args.schema)
        validator = make_validator(schema)
        if args.self_test:
            report["self_test"] = run_self_test(validator)
            report["supersession_self_test"] = run_supersession_self_test()
            report["jcs_self_test"] = run_jcs_self_test()
            status = 0 if report["self_test"]["passed"] and report["supersession_self_test"]["passed"] and report["jcs_self_test"]["passed"] else 1
        else:
            if args.input is None:
                parser.error("--input is required unless --self-test is used")
            instance = json.loads(args.input.read_text(encoding="utf-8"))
            errors = error_messages(validator, instance)
            report.update({"valid": not errors, "errors": errors})
            status = 0 if not errors else 1
    except (OSError, json.JSONDecodeError, SchemaError, ValueError, RuntimeError) as exc:
        report.update({"valid": False, "fatal_error": str(exc)})
        status = 2

    rendered = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return status


if __name__ == "__main__":
    sys.exit(main())
