#!/usr/bin/env python3
"""Read-only structural inventory for the packaged NEVD dataset.

This tool deliberately does not assign or approve semantic labels. It inventories
JSONL records and surfaces candidate fields for a subsequent evidence audit.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import pathlib
import re
import sys
from typing import Any


KEY_HINTS = re.compile(
    r"(label|class|lineage|scenario|split|partition|record.?id|claim|expected|"
    r"evidence|observed|actual|reason|provenance|policy|artifact|digest|"
    r"authorization|observation|build|dependency)",
    re.IGNORECASE,
)


def walk(value: Any, prefix: str = "$"):
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{prefix}.{key}"
            yield path, child
            yield from walk(child, path)
    elif isinstance(value, list):
        for index, child in enumerate(value[:1]):
            yield from walk(child, f"{prefix}[{index}]")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=pathlib.Path)
    parser.add_argument("--output", required=True, type=pathlib.Path)
    args = parser.parse_args()

    root = args.root.resolve()
    jsonl_files = sorted(root.rglob("*.jsonl"))
    schema_files = sorted(root.rglob("*.schema.json")) + sorted(root.rglob("schema.json"))
    if len(jsonl_files) != 1:
        raise SystemExit(f"Expected exactly one JSONL file; found {len(jsonl_files)}")

    source = jsonl_files[0]
    field_counts: collections.Counter[str] = collections.Counter()
    type_counts: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    candidate_values: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    label_candidates: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    split_candidates: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    lineage_candidates: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    record_hashes: collections.Counter[str] = collections.Counter()
    parse_errors: list[dict[str, Any]] = []
    record_count = 0

    def kind(value: Any) -> str:
        if value is None:
            return "null"
        if isinstance(value, bool):
            return "boolean"
        if isinstance(value, (int, float)):
            return "number"
        if isinstance(value, str):
            return "string"
        if isinstance(value, list):
            return "array"
        if isinstance(value, dict):
            return "object"
        return type(value).__name__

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
            canonical = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            record_hashes[hashlib.sha256(canonical.encode("utf-8")).hexdigest()] += 1
            for path, value in walk(record):
                field_counts[path] += 1
                type_counts[path][kind(value)] += 1
                leaf = path.rsplit(".", 1)[-1].lower()
                if KEY_HINTS.search(leaf):
                    rendered = json.dumps(value, ensure_ascii=False, sort_keys=True)
                    candidate_values[path][rendered[:180]] += 1
                    if re.search(r"(label|class)", leaf):
                        label_candidates[path][str(value)[:100]] += 1
                    if re.search(r"(split|partition)", leaf):
                        split_candidates[path][str(value)[:100]] += 1
                    if re.search(r"(lineage|scenario)", leaf):
                        lineage_candidates[path][str(value)[:100]] += 1

    schema_summaries = []
    for schema_path in schema_files:
        try:
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
            schema_summaries.append({
                "path": str(schema_path.relative_to(root)),
                "top_level_keys": sorted(schema.keys()) if isinstance(schema, dict) else [],
                "json_schema_version": schema.get("$schema") if isinstance(schema, dict) else None,
                "title": schema.get("title") if isinstance(schema, dict) else None,
            })
        except (OSError, json.JSONDecodeError) as exc:
            schema_summaries.append({"path": str(schema_path.relative_to(root)), "error": str(exc)})

    report = {
        "audit_type": "structural_inventory_only",
        "semantic_labels_approved": False,
        "root_relative_jsonl": str(source.relative_to(root)),
        "record_count": record_count,
        "parse_error_count": len(parse_errors),
        "parse_errors_sample": parse_errors[:25],
        "duplicate_record_groups": sum(1 for count in record_hashes.values() if count > 1),
        "duplicate_record_excess_count": sum(count - 1 for count in record_hashes.values() if count > 1),
        "field_paths": [
            {"path": path, "present_records": count, "types": dict(type_counts[path])}
            for path, count in sorted(field_counts.items())
        ],
        "candidate_label_fields": {path: dict(counts) for path, counts in sorted(label_candidates.items())},
        "candidate_split_fields": {path: dict(counts) for path, counts in sorted(split_candidates.items())},
        "candidate_lineage_fields": {path: dict(counts) for path, counts in sorted(lineage_candidates.items())},
        "candidate_evidence_values": {
            path: dict(counts.most_common(12))
            for path, counts in sorted(candidate_values.items())
        },
        "schema_files": schema_summaries,
        "limitations": [
            "Field names are discovered heuristically and are not treated as an approved schema mapping.",
            "This report does not determine whether labels are correct or evidence is sufficient.",
            "Lineage isolation, expected-versus-observed semantics, and human adjudication require explicit review.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "audit_type": report["audit_type"],
        "jsonl": report["root_relative_jsonl"],
        "record_count": record_count,
        "parse_error_count": len(parse_errors),
        "duplicate_record_groups": report["duplicate_record_groups"],
        "candidate_label_fields": report["candidate_label_fields"],
        "candidate_split_fields": report["candidate_split_fields"],
        "candidate_lineage_fields": report["candidate_lineage_fields"],
        "schema_files": schema_summaries,
        "semantic_labels_approved": False,
    }, indent=2, ensure_ascii=False))
    return 1 if parse_errors else 0


if __name__ == "__main__":
    sys.exit(main())
