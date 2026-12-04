#!/usr/bin/env python3
"""Fail unless every guideline row is classified and justified."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MATRICES = [
    ROOT / "compliance" / "MISRA_C_2012_compliance.json",
    ROOT / "compliance" / "MISRA_C_2023_compliance.json",
    ROOT / "compliance" / "MISRA_CPP_2023_compliance.json",
]
CLASSIFICATIONS = {"full", "partial", "not-statically-checkable", "unmapped"}
CATEGORIES = {"Mandatory", "Required", "Advisory"}


def rows(document: dict) -> list[dict]:
    found = []
    for chapter in document["chapters"]:
        found.extend(chapter["guidelines"])
    return found


def main() -> int:
    errors: list[str] = []
    for path in MATRICES:
        if not path.is_file():
            errors.append(f"missing {path}")
            continue
        document = json.loads(path.read_text(encoding="utf-8"))
        seen: set[str] = set()
        for row in rows(document):
            label = f"{path.name} {row.get('type')} {row.get('id')}"
            guideline_id = f"{row.get('type')}:{row.get('id')}"
            if guideline_id in seen:
                errors.append(f"{label}: duplicate id")
            seen.add(guideline_id)
            if row.get("category") not in CATEGORIES:
                errors.append(f"{label}: category {row.get('category')!r}")
            classification = row.get("classification")
            if classification not in CLASSIFICATIONS:
                errors.append(f"{label}: classification {classification!r}")
            check = row.get("check")
            reason = row.get("reason")
            if not isinstance(reason, str) or not reason.strip():
                errors.append(f"{label}: missing reason")
            if classification in {"full", "partial"} and not check:
                errors.append(f"{label}: {classification} row has no check")
            if classification == "unmapped" and check:
                errors.append(f"{label}: unmapped row names a check")
            if classification == "not-statically-checkable" and check:
                errors.append(f"{label}: not-statically-checkable row names a check")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"validated {len(MATRICES)} matrices")
    return 0


if __name__ == "__main__":
    sys.exit(main())
