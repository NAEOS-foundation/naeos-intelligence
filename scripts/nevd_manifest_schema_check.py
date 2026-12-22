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
from typing import Any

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
            status = 0 if report["self_test"]["passed"] else 1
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
