#!/usr/bin/env python3
"""Deterministic bounded Draft 2020-12 checker for NEVD manifest-entry schema.

This checks the schema keywords used by the manifest-entry schema and includes
synthetic-only self-tests. It does not verify external evidence, RFC 8785 digest
truth, archive resolution, or cross-entry supersession; those remain separate gates.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import pathlib
import re
import sys
import uuid
from typing import Any


def is_type(value: Any, kind: str) -> bool:
    return {
        "null": lambda x: x is None,
        "object": lambda x: isinstance(x, dict),
        "array": lambda x: isinstance(x, list),
        "string": lambda x: isinstance(x, str),
        "boolean": lambda x: isinstance(x, bool),
        "integer": lambda x: isinstance(x, int) and not isinstance(x, bool),
        "number": lambda x: isinstance(x, (int, float)) and not isinstance(x, bool),
    }[kind](value)


def resolve_ref(root: dict[str, Any], ref: str) -> dict[str, Any]:
    if not ref.startswith("#/"):
        raise ValueError(f"external schema reference is unsupported: {ref}")
    node: Any = root
    for token in ref[2:].split("/"):
        token = token.replace("~1", "/").replace("~0", "~")
        node = node[token]
    if not isinstance(node, dict):
        raise ValueError(f"schema reference is not an object: {ref}")
    return node


def check(value: Any, schema: dict[str, Any], root: dict[str, Any], path: str = "$") -> list[str]:
    errors: list[str] = []
    if "$ref" in schema:
        return check(value, resolve_ref(root, schema["$ref"]), root, path)

    expected = schema.get("type")
    if expected is not None:
        choices = expected if isinstance(expected, list) else [expected]
        if not any(is_type(value, item) for item in choices):
            return [f"{path}: type mismatch; expected {choices}"]

    if "const" in schema and value != schema["const"]:
        errors.append(f"{path}: const mismatch")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: enum mismatch")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append(f"{path}: minLength")
        if "pattern" in schema and re.search(schema["pattern"], value) is None:
            errors.append(f"{path}: pattern mismatch")
        fmt = schema.get("format")
        if fmt == "uuid":
            try:
                parsed = uuid.UUID(value)
                if str(parsed) != value.lower():
                    errors.append(f"{path}: non-canonical UUID")
            except (ValueError, AttributeError):
                errors.append(f"{path}: invalid UUID")
        elif fmt == "date-time":
            try:
                parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
                if parsed.tzinfo is None or parsed.utcoffset() != dt.timedelta(0):
                    errors.append(f"{path}: timestamp is not UTC")
            except ValueError:
                errors.append(f"{path}: invalid date-time")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if value < schema.get("minimum", float("-inf")):
            errors.append(f"{path}: minimum")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}.{key}: required")
        properties = schema.get("properties", {})
        for key, child in value.items():
            if key in properties:
                errors.extend(check(child, properties[key], root, f"{path}.{key}"))
            elif schema.get("additionalProperties") is False:
                errors.append(f"{path}.{key}: additional property")
            elif isinstance(schema.get("additionalProperties"), dict):
                errors.extend(check(child, schema["additionalProperties"], root, f"{path}.{key}"))
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{path}: minItems")
        if schema.get("uniqueItems") and len({json.dumps(x, sort_keys=True) for x in value}) != len(value):
            errors.append(f"{path}: uniqueItems")
        if isinstance(schema.get("items"), dict):
            for i, item in enumerate(value):
                errors.extend(check(item, schema["items"], root, f"{path}[{i}]"))
    if "allOf" in schema:
        for index, option in enumerate(schema["allOf"]):
            errors.extend(check(value, option, root, f"{path}.allOf[{index}]"))
    if "anyOf" in schema:
        if not any(not check(value, option, root, path) for option in schema["anyOf"]):
            errors.append(f"{path}: anyOf failed")
    if "not" in schema and not check(value, schema["not"], root, path):
        errors.append(f"{path}: not constraint matched")
    if "if" in schema and not check(value, schema["if"], root, path):
        errors.extend(check(value, schema.get("then", {}), root, path))
    return errors


def synthetic_entry() -> dict[str, Any]:
    stamp = "2026-12-22T12:00:00.123456Z"
    return {
        "manifest_entry_id": str(uuid.uuid4()),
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


def self_test(schema: dict[str, Any]) -> dict[str, Any]:
    base = synthetic_entry()
    cases: list[tuple[str, dict[str, Any], bool]] = [
        ("valid_verified_entry", base, True),
        ("nullable_optional_fields", {**base, "source_value_sha256": None, "available_at_utc": None, "clock_evidence_ref": None, "uncertainty": None, "evidence_refs": [], "verification_status": "UNVERIFIED"}, True),
        ("missing_required_field", {k: v for k, v in base.items() if k != "captured_at_utc"}, False),
        ("malformed_source_value_digest", {**base, "source_value_sha256": "xyz"}, False),
        ("malformed_timestamp_precision", {**base, "captured_at_utc": "2026-12-22T12:00:00Z"}, False),
        ("verified_unknown_producer", {**base, "producer": {"producer_id": "unknown", "producer_type": "UNKNOWN"}}, False),
        ("verified_without_availability_time", {**base, "available_at_utc": None}, False),
        ("verified_without_clock_evidence", {**base, "clock_evidence_ref": None}, False),
        ("verified_without_uncertainty", {**base, "uncertainty": None}, False),
        ("verified_incomplete_uncertainty", {**base, "uncertainty": {"absolute_bound": 0.001}}, False),
        ("verified_without_evidence", {**base, "evidence_refs": []}, False),
        ("invalid_uuid", {**base, "manifest_entry_id": "not-a-uuid"}, False),
        ("root_json_pointer", {**base, "source_json_pointer": ""}, False),
        ("extra_top_level_property", {**base, "unexpected": True}, False),
    ]
    results = []
    for name, fixture, expected_valid in cases:
        errors = check(fixture, schema, schema)
        actual_valid = not errors
        results.append({"case": name, "expected_valid": expected_valid, "actual_valid": actual_valid, "passed": actual_valid == expected_valid, "errors": errors[:5]})
    return {"fixture_type": "synthetic_only", "case_count": len(results), "passed": all(x["passed"] for x in results), "results": results}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--schema", type=pathlib.Path, required=True)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--input", type=pathlib.Path)
    parser.add_argument("--output", type=pathlib.Path)
    args = parser.parse_args()
    schema = json.loads(args.schema.read_text(encoding="utf-8"))
    report: dict[str, Any] = {
        "validator": "nevd_manifest_schema_check",
        "schema_path": str(args.schema),
        "scope": "bounded schema conformance; no external evidence or digest truth verification",
        "synthetic_only": True,
    }
    if args.self_test:
        report["self_test"] = self_test(schema)
        if not report["self_test"]["passed"]:
            status = 1
        else:
            status = 0
    else:
        if args.input is None:
            parser.error("--input is required unless --self-test is used")
        entry = json.loads(args.input.read_text(encoding="utf-8"))
        errors = check(entry, schema, schema)
        report.update({"valid": not errors, "errors": errors})
        status = 0 if not errors else 1
    rendered = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return status


if __name__ == "__main__":
    sys.exit(main())
