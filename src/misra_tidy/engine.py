"""Run the in-repo checks for one translation unit."""

from __future__ import annotations

NOT_STATIC = {
    "c": {
        "D1.1", "D2.1", "D3.1", "D4.1", "D4.2", "D4.3", "D4.4", "D4.5",
        "D4.11", "D4.13", "D4.14", "D4.15", "D5.1", "D5.2",
        "R1.1", "R1.2", "R1.3", "R1.4",
    },
    "cpp": {"D0.3.1", "D0.3.2", "R4.1.1", "R4.1.3"},
}


def rules_for(standard: str) -> dict:
    if standard in {"c2012", "c2023"}:
        from misra_tidy.c_rules import RULES
        return RULES
    if standard == "cpp2023":
        from misra_tidy.cpp_rules import RULES
        return RULES
    raise ValueError(standard)


def not_static(standard: str) -> set[str]:
    if standard in {"c2012", "c2023"}:
        return NOT_STATIC["c"]
    return NOT_STATIC["cpp"]


def check_source(standard: str, source: str, only: str | None = None) -> list[str]:
    findings: list[str] = []
    for rule_id, rule in rules_for(standard).items():
        if only is not None and rule_id != only:
            continue
        for hit in rule.detect(source):
            findings.append(f"{rule_id} {hit}")
    return findings


