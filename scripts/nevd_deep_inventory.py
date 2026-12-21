#!/usr/bin/env python3
"""Read-only deep inventory of NEVD records; never assigns or changes labels."""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import re
from typing import Any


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


def walk(value: Any, prefix: str = "$"):
    """Walk every array element, normalizing indices to [] in field paths."""
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{prefix}.{key}"
            yield path, child
            yield from walk(child, path)
    elif isinstance(value, list):
        for child in value:
            item_path = f"{prefix}[]"
            yield item_path, child
            yield from walk(child, item_path)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=pathlib.Path)
    parser.add_argument("--output", required=True, type=pathlib.Path)
    args = parser.parse_args()

    root = args.root.resolve()
    files = sorted(root.rglob("*.jsonl"))
    if len(files) != 1:
        raise SystemExit(f"Expected exactly one JSONL file; found {len(files)}")

    path_presence: collections.Counter[str] = collections.Counter()
    type_counts: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    scalar_values: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    array_lengths: dict[str, collections.Counter[int]] = collections.defaultdict(collections.Counter)
    array_item_types: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    object_shapes: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    record_count = 0
    parse_errors = []

    with files[0].open("r", encoding="utf-8") as handle:
        for line_number, raw in enumerate(handle, 1):
            if not raw.strip():
                continue
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as exc:
                parse_errors.append({"line": line_number, "error": str(exc)})
                continue
            if not isinstance(record, dict):
                parse_errors.append({"line": line_number, "error": "record is not an object"})
                continue
            record_count += 1
            seen = set()
            for field_path, value in walk(record):
                seen.add(field_path)
                value_kind = kind(value)
                type_counts[field_path][value_kind] += 1
                if isinstance(value, list):
                    array_lengths[field_path][len(value)] += 1
                    for item in value:
                        array_item_types[field_path][kind(item)] += 1
                elif isinstance(value, dict):
                    shape = json.dumps(sorted(value.keys()), separators=(",", ":"))
                    object_shapes[field_path][shape] += 1
                elif isinstance(value, (bool, int, float)):
                    scalar_values[field_path][json.dumps(value)] += 1
                elif isinstance(value, str):
                    # Expose only enum-like tokens, not free text or arbitrary identifiers.
                    if re.fullmatch(r"[A-Z][A-Z0-9_]{2,63}", value):
                        scalar_values[field_path][value] += 1
            for field_path in seen:
                path_presence[field_path] += 1

    def counter_rows(counter):
        return [{"value": key, "count": count} for key, count in sorted(counter.items())]

    report = {
        "audit_type": "deep_structural_inventory",
        "semantic_labels_approved": False,
        "record_count": record_count,
        "parse_error_count": len(parse_errors),
        "parse_errors_sample": parse_errors[:20],
        "field_paths": [
            {
                "path": field_path,
                "present_records": path_presence[field_path],
                "types": dict(type_counts[field_path]),
                "enum_like_or_primitive_values": counter_rows(scalar_values[field_path])[:100],
                "array_length_distribution": dict(array_lengths[field_path]),
                "array_item_types": dict(array_item_types[field_path]),
                "object_key_shapes": counter_rows(object_shapes[field_path])[:20],
            }
            for field_path in sorted(path_presence)
        ],
        "limitations": [
            "Array traversal covers every element and normalizes indices to [] paths; occurrence type counts may exceed record counts.",
            "Only booleans and numbers plus uppercase enum-like strings are value-profiled; free-text strings and arbitrary identifiers are not emitted.",
            "Observed values do not establish approved enums, requiredness, nullability policy, or semantic invariants.",
            "Object key shapes are descriptive only and do not prove a stable contract.",
            "No source record or label is modified and no semantic label is approved.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "audit_type": report["audit_type"],
        "record_count": record_count,
        "parse_error_count": len(parse_errors),
        "field_path_count": len(report["field_paths"]),
        "field_paths": report["field_paths"],
        "semantic_labels_approved": False,
    }, indent=2, ensure_ascii=False))
    return 1 if parse_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
