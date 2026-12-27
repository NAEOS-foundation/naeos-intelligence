#!/usr/bin/env python3
"""Read-only structural and split-integrity audit for the packaged NEVD dataset.

This tool does not certify semantic labels. It reports reproducible counts,
checks explicit structural invariants, and exposes fields for human review.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import pathlib
import sys
from typing import Any


def get_path(value: Any, *parts: str) -> Any:
    for part in parts:
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]
    return value


def walk(value: Any, prefix: str = "$"):
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{prefix}.{key}"
            yield path, child
            yield from walk(child, path)
    elif isinstance(value, list):
        for index, child in enumerate(value[:1]):
            yield from walk(child, f"{prefix}[{index}]")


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


def schema_outline(node: Any) -> Any:
    if not isinstance(node, dict):
        return {}
    result: dict[str, Any] = {}
    for key in ("type", "description", "enum", "const", "format"):
        if key in node:
            result[key] = node[key]
    if isinstance(node.get("required"), list):
        result["required"] = node["required"]
    properties = node.get("properties")
    if isinstance(properties, dict):
        result["properties"] = {
            name: schema_outline(child) for name, child in sorted(properties.items())
        }
    items = node.get("items")
    if isinstance(items, dict):
        result["items"] = schema_outline(items)
    for keyword in ("oneOf", "anyOf", "allOf"):
        if isinstance(node.get(keyword), list):
            result[keyword] = [schema_outline(child) for child in node[keyword]]
    return result


def collect_underspecified_objects(node: Any, path: str = "$") -> list[str]:
    findings: list[str] = []
    if not isinstance(node, dict):
        return findings
    if node.get("type") == "object" and not isinstance(node.get("properties"), dict):
        findings.append(path)
    properties = node.get("properties")
    if isinstance(properties, dict):
        for name, child in sorted(properties.items()):
            findings.extend(collect_underspecified_objects(child, f"{path}.{name}"))
    items = node.get("items")
    if isinstance(items, dict):
        findings.extend(collect_underspecified_objects(items, f"{path}[]"))
    for keyword in ("oneOf", "anyOf", "allOf"):
        for index, child in enumerate(node.get(keyword, [])):
            findings.extend(collect_underspecified_objects(child, f"{path}.{keyword}[{index}]"))
    return findings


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
    records: list[dict[str, Any]] = []
    field_counts: collections.Counter[str] = collections.Counter()
    type_counts: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    record_hashes: collections.Counter[str] = collections.Counter()
    parse_errors: list[dict[str, Any]] = []

    with source.open("r", encoding="utf-8") as handle:
        for line_number, raw in enumerate(handle, 1):
            if not raw.strip():
                continue
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as exc:
                parse_errors.append({"line": line_number, "error": str(exc)})
                continue
            if not isinstance(record, dict):
                parse_errors.append({"line": line_number, "error": "record is not a JSON object"})
                continue
            records.append(record)
            canonical = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            record_hashes[hashlib.sha256(canonical.encode("utf-8")).hexdigest()] += 1
            for path, value in walk(record):
                field_counts[path] += 1
                type_counts[path][kind(value)] += 1

    label_counts: collections.Counter[str] = collections.Counter()
    split_counts: collections.Counter[str] = collections.Counter()
    label_by_split: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    lineage_splits: dict[str, set[str]] = collections.defaultdict(set)
    lineage_record_counts: collections.Counter[str] = collections.Counter()
    evidence_debt_counts: collections.Counter[str] = collections.Counter()
    reason_code_counts: collections.Counter[str] = collections.Counter()
    malformed_label_records: list[int] = []
    missing_scenario_records: list[int] = []

    for index, record in enumerate(records, 1):
        label_obj = record.get("label")
        validity = label_obj.get("validity") if isinstance(label_obj, dict) else None
        split = get_path(record, "scenario", "split")
        scenario_id = get_path(record, "scenario", "scenario_id")

        if validity not in {"VALID", "INVALID", "INDETERMINATE"}:
            malformed_label_records.append(index)
        else:
            label_counts[validity] += 1
            if isinstance(split, str):
                label_by_split[split][validity] += 1

        if isinstance(split, str):
            split_counts[split] += 1
        if isinstance(scenario_id, str) and scenario_id:
            lineage_splits[scenario_id].add(split if isinstance(split, str) else "<missing>")
            lineage_record_counts[scenario_id] += 1
        else:
            missing_scenario_records.append(index)

        if isinstance(label_obj, dict):
            for code in label_obj.get("evidence_debt", []) if isinstance(label_obj.get("evidence_debt", []), list) else []:
                evidence_debt_counts[str(code)] += 1
            for code in label_obj.get("reason_codes", []) if isinstance(label_obj.get("reason_codes", []), list) else []:
                reason_code_counts[str(code)] += 1

    overlapping_lineages = {
        lineage: sorted(splits)
        for lineage, splits in lineage_splits.items()
        if len(splits) > 1
    }
    lineage_size_distribution = collections.Counter(lineage_record_counts.values())
    split_lineage_counts: dict[str, int] = collections.Counter()
    for lineage, splits in lineage_splits.items():
        for split in splits:
            split_lineage_counts[split] += 1

    schema_summaries = []
    underspecified_schema_objects: list[str] = []
    for schema_path in schema_files:
        try:
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
            properties = schema.get("properties", {}) if isinstance(schema, dict) else {}
            underspecified_schema_objects.extend(collect_underspecified_objects(schema))
            schema_summaries.append({
                "path": str(schema_path.relative_to(root)),
                "top_level_keys": sorted(schema.keys()) if isinstance(schema, dict) else [],
                "required_fields": schema.get("required", []) if isinstance(schema, dict) else [],
                "record_properties": sorted(properties.keys()) if isinstance(properties, dict) else [],
                "json_schema_version": schema.get("$schema") if isinstance(schema, dict) else None,
                "title": schema.get("title") if isinstance(schema, dict) else None,
                "schema_structure": schema_outline(schema),
            })
        except (OSError, json.JSONDecodeError) as exc:
            schema_summaries.append({"path": str(schema_path.relative_to(root)), "error": str(exc)})

    expected_labels = {"VALID": 500, "INVALID": 500, "INDETERMINATE": 500}
    expected_splits = {"train": 900, "validation": 300, "test": 300}
    structural_checks = {
        "jsonl_parse_clean": len(parse_errors) == 0,
        "expected_label_balance": dict(label_counts) == expected_labels,
        "expected_split_sizes": dict(split_counts) == expected_splits,
        "scenario_ids_present": len(missing_scenario_records) == 0,
        "scenario_lineages_do_not_cross_splits": len(overlapping_lineages) == 0,
        "no_exact_duplicate_records": all(count == 1 for count in record_hashes.values()),
        "all_labels_recognized": len(malformed_label_records) == 0,
    }

    report = {
        "audit_type": "structural_and_split_integrity_profile",
        "semantic_labels_approved": False,
        "root_relative_jsonl": str(source.relative_to(root)),
        "record_count": len(records),
        "parse_error_count": len(parse_errors),
        "parse_errors_sample": parse_errors[:25],
        "exact_duplicate_record_groups": sum(1 for count in record_hashes.values() if count > 1),
        "exact_duplicate_record_excess_count": sum(count - 1 for count in record_hashes.values() if count > 1),
        "label_counts": dict(label_counts),
        "split_counts": dict(split_counts),
        "label_by_split": {split: dict(counts) for split, counts in sorted(label_by_split.items())},
        "lineage_count": len(lineage_splits),
        "lineage_size_distribution": dict(lineage_size_distribution),
        "lineage_counts_by_split": dict(split_lineage_counts),
        "cross_split_lineage_count": len(overlapping_lineages),
        "cross_split_lineage_examples": dict(list(sorted(overlapping_lineages.items()))[:25]),
        "missing_scenario_record_count": len(missing_scenario_records),
        "malformed_label_record_count": len(malformed_label_records),
        "evidence_debt_counts": dict(evidence_debt_counts),
        "reason_code_counts": dict(reason_code_counts),
        "structural_checks": structural_checks,
        "structural_checks_pass": all(structural_checks.values()),
        "field_paths": [
            {"path": path, "present_records": count, "types": dict(type_counts[path])}
            for path, count in sorted(field_counts.items())
        ],
        "schema_files": schema_summaries,
        "underspecified_schema_object_count": len(underspecified_schema_objects),
        "underspecified_schema_objects": underspecified_schema_objects,
        "limitations": [
            "A passing split check uses scenario.scenario_id as the lineage key; confirm this is the intended leakage-control unit.",
            "Balanced labels and clean parsing do not prove semantic correctness or evidence sufficiency.",
            "Expected-versus-observed comparisons and adjudication against source evidence remain separate required audits.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "audit_type": report["audit_type"],
        "jsonl": report["root_relative_jsonl"],
        "record_count": report["record_count"],
        "label_counts": report["label_counts"],
        "split_counts": report["split_counts"],
        "label_by_split": report["label_by_split"],
        "lineage_count": report["lineage_count"],
        "lineage_size_distribution": report["lineage_size_distribution"],
        "lineage_counts_by_split": report["lineage_counts_by_split"],
        "cross_split_lineage_count": report["cross_split_lineage_count"],
        "evidence_debt_counts": report["evidence_debt_counts"],
        "reason_code_counts": report["reason_code_counts"],
        "structural_checks": report["structural_checks"],
        "field_path_count": len(report["field_paths"]),
        "field_paths": report["field_paths"],
        "schema_files": schema_summaries,
        "underspecified_schema_object_count": report["underspecified_schema_object_count"],
        "underspecified_schema_objects": report["underspecified_schema_objects"],
        "semantic_labels_approved": False,
    }, indent=2, ensure_ascii=False))
    return 1 if not report["structural_checks_pass"] else 0


if __name__ == "__main__":
    sys.exit(main())
