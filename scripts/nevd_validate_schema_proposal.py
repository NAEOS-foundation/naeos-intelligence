#!/usr/bin/env python3
"""Non-mutating validation of NEVD records against the v0.3 observed-shape proposal.

This intentionally implements only the JSON Schema keywords used by the proposal:
type, required, properties, and items. It is not a general JSON Schema validator
and does not certify semantic label correctness.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import pathlib
import sys
from typing import Any


def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def matches_type(value: Any, expected: str) -> bool:
    if expected == "null":
        return value is None
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return False


def validate(value: Any, schema: dict[str, Any], path: str, errors: collections.Counter[str]) -> None:
    expected = schema.get("type")
    if expected is not None:
        accepted = expected if isinstance(expected, list) else [expected]
        if not any(matches_type(value, item) for item in accepted):
            errors[f"{path} [type expected {','.join(accepted)}]"] += 1
            return

    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors[f"{path}.{key} [required]"] += 1
        properties = schema.get("properties", {})
        if isinstance(properties, dict):
            for key, child_schema in properties.items():
                if key in value and isinstance(child_schema, dict):
                    validate(value[key], child_schema, f"{path}.{key}", errors)

    if isinstance(value, list) and isinstance(schema.get("items"), dict):
        for index, item in enumerate(value):
            validate(item, schema["items"], f"{path}[{index}]", errors)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=pathlib.Path)
    parser.add_argument("--schema", required=True, type=pathlib.Path)
    parser.add_argument("--output", required=True, type=pathlib.Path)
    args = parser.parse_args()

    root = args.root.resolve()
    schema_path = args.schema.resolve()
    jsonl_files = sorted(root.rglob("*.jsonl"))
    if len(jsonl_files) != 1:
        raise SystemExit(f"Expected exactly one JSONL file; found {len(jsonl_files)}")

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    source = jsonl_files[0]
    errors: collections.Counter[str] = collections.Counter()
    parse_errors = []
    record_count = 0

    with source.open("r", encoding="utf-8") as handle:
        for line_number, raw in enumerate(handle, 1):
            if not raw.strip():
                continue
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as exc:
                parse_errors.append({"line": line_number, "error": str(exc)})
                continue
            record_count += 1
            if not isinstance(record, dict):
                errors["$ [record must be object]"] += 1
                continue
            validate(record, schema, "$", errors)

    report = {
        "audit_type": "non_mutating_observed_shape_schema_proposal_validation",
        "normative_schema": False,
        "semantic_labels_approved": False,
        "record_count": record_count,
        "parse_error_count": len(parse_errors),
        "parse_errors_sample": parse_errors[:20],
        "invalid_record_path_count": len(errors),
        "violations_by_path": dict(sorted(errors.items())),
        "total_violations": sum(errors.values()),
        "source_jsonl_sha256": sha256(source),
        "schema_sha256": sha256(schema_path),
        "schema_path": str(schema_path),
        "keywords_checked": ["type", "required", "properties", "items"],
        "limitations": [
            "This is a bounded checker for the exact keyword subset used by the proposal, not a general JSON Schema implementation.",
            "Passing establishes only compatibility with observed-shape constraints encoded in this non-ratified proposal.",
            "No enum, format, additionalProperties, cardinality, cross-field, evidence, or semantic-label rule is checked.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 1 if parse_errors or errors else 0


if __name__ == "__main__":
    sys.exit(main())
