#!/usr/bin/env python3
"""Read-only aggregate semantic consistency profile for NEVD JSONL records.

This tool does not decide or alter labels. It emits bounded categorical
cross-tabs and a separate review queue keyed only by source line number.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import pathlib
import re
from typing import Any


LABELS = {"VALID", "INVALID", "INDETERMINATE"}
FIELDS = {
    "claim.expected": ("claim", "expected"),
    "observation.witness_result": ("observation", "witness_result"),
    "observation.observation_complete": ("observation", "observation_complete"),
    "authorization.authorization_evidence": ("authorization", "authorization_evidence"),
    "dependency.verified": ("dependency", "verified"),
    "change_event.changed": ("change_event", "changed"),
    "authorization.decision": ("authorization", "decision"),
    "evidence.provenance_status": ("evidence", "provenance_status"),
}


def get(record: dict[str, Any], path: tuple[str, ...]) -> Any:
    value: Any = record
    for part in path:
        if not isinstance(value, dict):
            return None
        value = value.get(part)
    return value


def bucket(value: Any) -> str:
    if value is None:
        return "null_or_absent"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        token = value.strip().upper()
        if re.fullmatch(r"[A-Z][A-Z0-9_]{1,63}", token):
            return token
        return "other_string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    if isinstance(value, (int, float)):
        return "number"
    return "other"


def digest(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=pathlib.Path)
    parser.add_argument("--output", required=True, type=pathlib.Path)
    parser.add_argument("--queue", required=True, type=pathlib.Path)
    args = parser.parse_args()

    root = args.root.resolve()
    files = sorted(root.rglob("*.jsonl"))
    if len(files) != 1:
        raise SystemExit(f"Expected exactly one JSONL file; found {len(files)}")
    source = files[0]

    label_counts: collections.Counter[str] = collections.Counter()
    label_field_tabs: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    pair_tabs: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    reason_by_label: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    debt_by_label: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    reason_debt_relation: collections.Counter[str] = collections.Counter()
    signal_counts: collections.Counter[str] = collections.Counter()
    queue = []
    parse_errors = []
    record_count = 0
    malformed_label_count = 0

    with source.open("r", encoding="utf-8") as handle:
        for line_no, raw in enumerate(handle, 1):
            if not raw.strip():
                continue
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as exc:
                parse_errors.append({"line": line_no, "error": str(exc)})
                continue
            record_count += 1
            if not isinstance(record, dict):
                malformed_label_count += 1
                continue

            label_obj = record.get("label") if isinstance(record.get("label"), dict) else {}
            label = label_obj.get("validity")
            if label not in LABELS:
                malformed_label_count += 1
                label = "UNRECOGNIZED"
            label_counts[label] += 1

            vals = {name: get(record, path) for name, path in FIELDS.items()}
            for name, value in vals.items():
                label_field_tabs[name][f"{label}|{bucket(value)}"] += 1

            for left, right in [
                ("claim.expected", "observation.witness_result"),
                ("observation.witness_result", "observation.observation_complete"),
                ("authorization.authorization_evidence", "authorization.decision"),
                ("dependency.verified", "evidence.provenance_status"),
            ]:
                pair_tabs[f"{left} × {right}"][f"{label}|{bucket(vals[left])}|{bucket(vals[right])}"] += 1

            reasons = label_obj.get("reason_codes", [])
            debts = label_obj.get("evidence_debt", [])
            if not isinstance(reasons, list):
                reasons = []
            if not isinstance(debts, list):
                debts = []
            reason_set = {x for x in reasons if isinstance(x, str)}
            debt_set = {x for x in debts if isinstance(x, str)}
            for code in reason_set:
                reason_by_label[label][code] += 1
            for code in debt_set:
                debt_by_label[label][code] += 1
            if reason_set == debt_set:
                relation = "same_set"
            elif reason_set.issubset(debt_set):
                relation = "reason_subset_of_debt"
            elif debt_set.issubset(reason_set):
                relation = "debt_subset_of_reason"
            else:
                relation = "different_sets"
            reason_debt_relation[f"{label}|{relation}"] += 1

            signals = []
            if label == "VALID" and (reason_set or debt_set):
                signals.append("VALID_WITH_REASON_OR_DEBT")
            if label == "INVALID" and not reason_set:
                signals.append("INVALID_WITHOUT_REASON_CODE")
            if label == "INDETERMINATE" and not reason_set:
                signals.append("INDETERMINATE_WITHOUT_REASON_CODE")
            if vals["claim.expected"] is None:
                signals.append("CLAIM_EXPECTED_NULL_OR_ABSENT")
            if vals["observation.witness_result"] is None:
                signals.append("WITNESS_RESULT_NULL_OR_ABSENT")
            if vals["observation.observation_complete"] is None:
                signals.append("OBSERVATION_COMPLETENESS_NULL_OR_ABSENT")
            if vals["authorization.authorization_evidence"] is None:
                signals.append("AUTHORIZATION_EVIDENCE_NULL_OR_ABSENT")
            if vals["dependency.verified"] is None:
                signals.append("DEPENDENCY_VERIFICATION_NULL_OR_ABSENT")
            if signals:
                for signal in signals:
                    signal_counts[signal] += 1
                queue.append({
                    "source_line": line_no,
                    "label": label,
                    "signals": signals,
                    "observed": {name: bucket(value) for name, value in vals.items()},
                    "reason_codes": sorted(reason_set),
                    "evidence_debt": sorted(debt_set),
                })

    report = {
        "audit_type": "read_only_semantic_consistency_profile",
        "labels_reassigned": False,
        "semantic_ground_truth_approved": False,
        "source_record_count": record_count,
        "source_jsonl_sha256": digest(source),
        "parse_error_count": len(parse_errors),
        "parse_errors_sample": parse_errors[:20],
        "malformed_or_unrecognized_label_count": malformed_label_count,
        "source_jsonl_sha256": digest(source),
        "label_counts": dict(sorted(label_counts.items())),
        "field_value_counts_by_label": {
            field: dict(sorted(counts.items()))
            for field, counts in sorted(label_field_tabs.items())
        },
        "cross_field_counts_by_label": {
            pair: dict(sorted(counts.items()))
            for pair, counts in sorted(pair_tabs.items())
        },
        "reason_code_counts_by_label": {
            label: dict(sorted(counts.items()))
            for label, counts in sorted(reason_by_label.items())
        },
        "evidence_debt_counts_by_label": {
            label: dict(sorted(counts.items()))
            for label, counts in sorted(debt_by_label.items())
        },
        "reason_code_vs_evidence_debt_set_relation": dict(sorted(reason_debt_relation.items())),
        "review_signal_counts": dict(sorted(signal_counts.items())),
        "review_queue_record_count": len(queue),
        "limitations": [
            "This profile reports distributions and review signals; it does not assign or approve labels.",
            "Claim expected and observation witness are not assumed equivalent without predicate-specific semantics.",
            "Null and absent are combined in this profile; a separate schema-aware missingness audit is required.",
            "String values are emitted only when they are bounded uppercase enum-like tokens; free text and identifiers are suppressed.",
            "Cross-field correlations do not establish causation, correctness, or evidence sufficiency.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    args.queue.parent.mkdir(parents=True, exist_ok=True)
    with args.queue.open("w", encoding="utf-8") as handle:
        for item in queue:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")

    print(json.dumps({
        "audit_type": report["audit_type"],
        "source_record_count": record_count,
        "parse_error_count": len(parse_errors),
        "malformed_or_unrecognized_label_count": malformed_label_count,
        "source_jsonl_sha256": report["source_jsonl_sha256"],
        "label_counts": report["label_counts"],
        "field_value_counts_by_label": report["field_value_counts_by_label"],
        "cross_field_counts_by_label": report["cross_field_counts_by_label"],
        "reason_code_counts_by_label": report["reason_code_counts_by_label"],
        "evidence_debt_counts_by_label": report["evidence_debt_counts_by_label"],
        "reason_code_vs_evidence_debt_set_relation": report["reason_code_vs_evidence_debt_set_relation"],
        "review_signal_counts": report["review_signal_counts"],
        "review_queue_record_count": len(queue),
        "labels_reassigned": False,
        "semantic_ground_truth_approved": False,
    }, indent=2, ensure_ascii=False))
    return 1 if parse_errors or malformed_label_count else 0


if __name__ == "__main__":
    raise SystemExit(main())
