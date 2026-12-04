#!/usr/bin/env python3
"""Build MISRA coverage matrices from the in-repo C:2023 id list.

Classifications name published clang-tidy or clang-tidy-automotive checks.
Guideline statements are not stored.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from misra_tidy.dynamic import dynamic_rules  # noqa: E402
from misra_tidy.engine import rules_for  # noqa: E402
SRC = ROOT / "compliance" / "MISRA_C_2023_compliance.json"

# id -> (classification, check or None, reason)
# full: the named check decides the mechanically checkable obligation.
# partial: the named check covers only some of the patterns.
C_CHECKS: dict[str, tuple[str, str | None, str]] = {
    "D1.1": ("not-statically-checkable", None, "Documentation of implementation-defined behavior is a process record."),
    "D2.1": ("not-statically-checkable", None, "Proving which translation units are compiled is a build-process record."),
    "D3.1": ("not-statically-checkable", None, "Assembly documentation is a process record."),
    "D4.1": ("not-statically-checkable", None, "Minimizing runtime failures is not a single static check."),
    "D4.2": ("not-statically-checkable", None, "Documented assembly use is a process record."),
    "D4.3": ("not-statically-checkable", None, "Proof or additional analysis is a process record."),
    "D4.4": ("not-statically-checkable", None, "Choosing a language subset is a project decision."),
    "D4.5": ("not-statically-checkable", None, "Human distinguishability of identifiers is not decided by a published check."),
    "D4.10": ("partial", "llvm-header-guard", "A header-guard check covers the common multiple-inclusion precaution only."),
    "D4.11": ("not-statically-checkable", None, "Library preconditions are not decided by a published check."),
    "D4.13": ("not-statically-checkable", None, "Resource lifetime across a whole program is not decided by a published check."),
    "D4.15": ("not-statically-checkable", None, "External-identifier comparison across a project is a process record."),
    "D5.1": ("not-statically-checkable", None, "Absence of data races is not decided by a published clang-tidy check."),
    "D5.2": ("not-statically-checkable", None, "Absence of deadlock is not decided by a published clang-tidy check."),
    "R1.1": ("not-statically-checkable", None, "Conformance to a C standard is a compiler and project setting, not one tidy check."),
    "R1.2": ("not-statically-checkable", None, "Language-extension policy is a process record."),
    "R1.3": ("not-statically-checkable", None, "Absence of undefined behavior is not decided by one published check."),
    "R1.4": ("not-statically-checkable", None, "Emergent-language-feature policy is a process record."),
    "R2.1": ("partial", "clang-analyzer-alpha.deadcode.UnreachableCode", "The analyzer reports some unreachable code and misses computed control flow."),
    "R2.2": ("partial", "clang-analyzer-deadcode.DeadStores", "Dead-store analysis covers some unused writes, not every dead operation."),
    "R2.3": ("full", "automotive-unused-type", "The Automotive unused-type check matches the fixture under test/checkers/misra."),
    "R2.4": ("partial", "automotive-unused-type", "The mapped Automotive check and the local-tag fixture cover unused tags, not every tag case."),
    "R2.5": ("full", "misra-c2023-adv-2.5", "The repository fixture runs the advisory 2.5 diagnostic for unused macros."),
    "R2.6": ("full", "misra-c2023-adv-2.6", "The repository fixture runs the advisory 2.6 diagnostic for unused labels."),
    "R2.7": ("partial", "misc-unused-parameters", "clang-tidy reports unused parameters and does not cover every unused-label-or-parameter exception."),
    "R2.8": ("full", "misra-c2023-adv-2.8", "The repository fixtures run the advisory 2.8 diagnostic for unused object definitions."),
    "R3.1": ("full", "automotive-avoid-comment-within-comment", "The existing mapping names the Automotive nested-comment check."),
    "R3.2": ("full", "automotive-avoid-line-splicing-within-comment", "The existing mapping and the line-splicing fixture name this check."),
    "R4.1": ("full", "automotive-unterminated-escape-sequence", "The existing mapping names the Automotive escape-sequence check."),
    "R6.1": ("full", "automotive-wrong-bitfield-type", "The existing mapping names the Automotive bit-field type check."),
    "R6.2": ("full", "automotive-avoid-signed-single-bitfield", "The existing mapping names the Automotive single-bit signed bit-field check."),
    "R6.3": ("partial", "automotive-avoid-bitfield-in-union", "The existing mapping names this Automotive check. Coverage is partial because the check name is narrower than every bit-field case."),
    "R7.1": ("full", "automotive-avoid-octal-number", "The existing mapping names the Automotive octal-constant check."),
    "R7.3": ("full", "automotive-avoid-lowercase-literal-suffix", "The existing mapping names the Automotive literal-suffix check."),
    "R8.1": ("full", "automotive-implicit-int", "The existing mapping names the Automotive implicit-int check."),
    "R8.3": ("full", "misra-c2023-req-8.3", "The repository fixture runs the required 8.3 diagnostic for parameter mismatches."),
    "R8.10": ("full", "misra-c2023-req-8.10", "The repository fixture runs the required 8.10 diagnostic for inline definitions."),
    "R8.14": ("full", "misra-c2023-req-8.14", "The repository fixture runs the required 8.14 diagnostic for restrict."),
    "R11.9": ("partial", "misra-c2023-req-11.3", "The null-pointer fixture runs required 11.3, so the directory and the diagnostic id disagree. Treat as partial."),
    "R12.3": ("full", "misra-c2023-adv-12.3", "The repository fixture runs the advisory 12.3 diagnostic for the comma operator."),
    "R14.3": ("partial", "misra-invariant-control", "The fixture runs misra-invariant-control. Invariant control is only partly decidable."),
    "R15.1": ("full", "misra-c2023-adv-15.1", "The repository fixture runs the advisory 15.1 diagnostic that rejects goto."),
    "R15.2": ("full", "misra-c2023-req-15.2", "The repository fixture runs the required 15.2 diagnostic for backward goto."),
    "R15.6": ("full", "automotive-missing-compound", "The existing mapping and the compound-statement fixtures name this check."),
    "R16.3": ("full", "automotive-missing-break-in-case", "The existing mapping names the Automotive missing-break check."),
    "R16.4": ("partial", "bugprone-switch-missing-default-case", "The tidy check reports a missing default and does not cover every switch-structure constraint."),
    "R16.7": ("full", "misra-c2023-req-16.7", "The repository fixture runs the required 16.7 diagnostic for boolean switch conditions."),
    "R17.1": ("full", "misra-c2023-req-17.1", "The repository fixtures run the required 17.1 diagnostic for stdarg use."),
    "R17.3": ("partial", "clang-diagnostic-implicit-function-declaration", "The compiler diagnostic covers implicit declarations. The fixture RUN line names advisory 15.1, so the test is not evidence."),
    "R17.6": ("partial", "clang-diagnostic-error", "The previous matrix recorded a compiler diagnostic. The fixture RUN line names advisory 20.5, so coverage stays partial."),
    "R17.7": ("partial", "bugprone-unused-return-value", "The tidy check reports some discarded return values."),
    "R20.3": ("partial", "clang-diagnostic-error", "The previous matrix recorded a compiler diagnostic for a malformed include. The fixture RUN line names advisory 20.5."),
    "R20.7": ("partial", "bugprone-macro-parentheses", "The tidy check covers unparenthesized macro parameters, not every macro-expansion case."),
    "R21.1": ("partial", "bugprone-reserved-identifier", "The tidy check flags many reserved identifiers and not every reserved-name pattern."),
    "R21.3": ("partial", "misra-c2023-req-21.5", "The memory-function fixture runs required 21.5, so the directory and the diagnostic id disagree."),
    "R21.5": ("partial", "misra-c2023-req-21.5", "The signal-header fixture runs required 21.5. The same diagnostic id is also used by the 21.3 fixture."),
    "R21.7": ("partial", "cert-err34-c", "CERT ERR34-C covers the atoi family and not every library conversion constraint."),
    "R21.18": ("partial", "bugprone-not-null-terminated-result", "The tidy check covers some library functions that drop a terminator."),
    "R21.21": ("partial", "cert-env33-c", "CERT ENV33-C covers system() and not every surrounding constraint."),
    "R21.24": ("partial", "cert-msc30-c", "CERT MSC30-C covers rand and not every pseudo-random generator."),
    "R22.1": ("partial", "clang-analyzer-unix.Malloc", "Malloc analysis covers some allocated resources and misses custom allocators."),
}

UNMAPPED_REASON = (
    "No published clang-tidy or clang-tidy-automotive check is recorded for this guideline."
)

# Confirmed MISRA C++:2023 ids from the Cppcheck Solutions public coverage index.
# Kind is Directive only where that index marks Dir. Categories come from the
# SciTools public coverage sheet where the extracted row names the category.
CPP_GUIDELINES: list[tuple[str, str, str]] = [
    ("Rule", "0.0.1", "Required"),
    ("Rule", "0.0.2", "Advisory"),
    ("Rule", "0.1.1", "Required"),
    ("Rule", "0.1.2", "Advisory"),
    ("Rule", "0.2.1", "Advisory"),
    ("Rule", "0.2.2", "Required"),
    ("Rule", "0.2.3", "Advisory"),
    ("Rule", "0.2.4", "Advisory"),
    ("Directive", "0.3.1", "Advisory"),
    ("Directive", "0.3.2", "Required"),
    ("Rule", "4.1.1", "Advisory"),
    ("Rule", "4.1.2", "Required"),
    ("Rule", "4.1.3", "Required"),
    ("Rule", "4.6.1", "Required"),
    ("Rule", "5.0.1", "Advisory"),
    ("Rule", "5.7.1", "Required"),
    ("Directive", "5.7.2", "Advisory"),
    ("Rule", "5.7.3", "Required"),
    ("Rule", "5.10.1", "Required"),
    ("Rule", "5.13.1", "Required"),
    ("Rule", "5.13.2", "Required"),
    ("Rule", "5.13.3", "Required"),
    ("Rule", "5.13.4", "Required"),
    ("Rule", "5.13.5", "Required"),
    ("Rule", "5.13.6", "Required"),
    ("Rule", "5.13.7", "Required"),
    ("Rule", "6.0.1", "Required"),
    ("Rule", "6.0.2", "Advisory"),
    ("Rule", "6.0.3", "Advisory"),
    ("Rule", "6.0.4", "Required"),
    ("Rule", "6.2.1", "Required"),
    ("Rule", "6.2.2", "Required"),
    ("Rule", "6.2.3", "Required"),
    ("Rule", "6.2.4", "Required"),
    ("Rule", "6.4.1", "Required"),
    ("Rule", "6.4.2", "Required"),
    ("Rule", "6.4.3", "Required"),
    ("Rule", "6.5.1", "Advisory"),
    ("Rule", "6.5.2", "Advisory"),
    ("Rule", "6.7.1", "Required"),
    ("Rule", "6.7.2", "Required"),
    ("Rule", "6.8.1", "Required"),
    ("Rule", "6.8.2", "Required"),
    ("Rule", "6.8.3", "Required"),
    ("Rule", "6.8.4", "Advisory"),
    ("Rule", "6.9.1", "Required"),
    ("Rule", "6.9.2", "Advisory"),
    ("Rule", "7.0.1", "Required"),
    ("Rule", "7.0.2", "Required"),
    ("Rule", "7.0.3", "Required"),
    ("Rule", "7.0.4", "Required"),
    ("Rule", "7.0.5", "Required"),
    ("Rule", "7.0.6", "Required"),
    ("Rule", "7.11.1", "Required"),
    ("Rule", "7.11.2", "Required"),
    ("Rule", "7.11.3", "Required"),
    ("Rule", "8.0.1", "Advisory"),
    ("Rule", "8.1.1", "Required"),
    ("Rule", "8.1.2", "Advisory"),
    ("Rule", "8.2.1", "Required"),
    ("Rule", "8.2.2", "Required"),
    ("Rule", "8.2.3", "Required"),
    ("Rule", "8.2.4", "Required"),
    ("Rule", "8.2.5", "Required"),
    ("Rule", "8.2.6", "Required"),
    ("Rule", "8.2.7", "Advisory"),
    ("Rule", "8.2.8", "Required"),
    ("Rule", "8.2.9", "Required"),
    ("Rule", "8.2.10", "Required"),
    ("Rule", "8.2.11", "Required"),
    ("Rule", "8.3.1", "Advisory"),
    ("Rule", "8.3.2", "Advisory"),
    ("Rule", "8.7.1", "Required"),
    ("Rule", "8.7.2", "Required"),
    ("Rule", "8.9.1", "Required"),
    ("Rule", "8.14.1", "Advisory"),
    ("Rule", "8.18.1", "Required"),
    ("Rule", "8.18.2", "Advisory"),
    ("Rule", "8.19.1", "Advisory"),
    ("Rule", "8.20.1", "Advisory"),
    ("Rule", "9.2.1", "Required"),
    ("Rule", "9.3.1", "Required"),
    ("Rule", "9.4.1", "Required"),
    ("Rule", "9.4.2", "Required"),
    ("Rule", "9.5.1", "Advisory"),
    ("Rule", "9.5.2", "Required"),
    ("Rule", "9.6.1", "Advisory"),
    ("Rule", "9.6.2", "Required"),
    ("Rule", "9.6.3", "Required"),
    ("Rule", "9.6.4", "Required"),
    ("Rule", "9.6.5", "Required"),
    ("Rule", "10.0.1", "Advisory"),
    ("Rule", "10.1.1", "Advisory"),
    ("Rule", "10.1.2", "Required"),
    ("Rule", "10.2.1", "Required"),
    ("Rule", "10.2.2", "Advisory"),
    ("Rule", "10.2.3", "Required"),
    ("Rule", "10.3.1", "Advisory"),
    ("Rule", "10.4.1", "Required"),
    ("Rule", "11.3.1", "Advisory"),
    ("Rule", "11.3.2", "Advisory"),
    ("Rule", "11.6.1", "Advisory"),
    ("Rule", "11.6.2", "Required"),
    ("Rule", "11.6.3", "Required"),
    ("Rule", "12.2.1", "Advisory"),
    ("Rule", "12.2.2", "Required"),
    ("Rule", "12.2.3", "Required"),
    ("Rule", "12.3.1", "Required"),
    ("Rule", "13.1.1", "Advisory"),
    ("Rule", "13.1.2", "Required"),
    ("Rule", "13.3.1", "Required"),
    ("Rule", "13.3.2", "Required"),
    ("Rule", "13.3.3", "Required"),
    ("Rule", "13.3.4", "Required"),
    ("Rule", "14.1.1", "Advisory"),
    ("Rule", "15.0.1", "Required"),
    ("Rule", "15.0.2", "Advisory"),
    ("Rule", "15.1.1", "Required"),
    ("Rule", "15.1.2", "Advisory"),
    ("Rule", "15.1.3", "Required"),
    ("Rule", "15.1.4", "Advisory"),
    ("Rule", "15.1.5", "Required"),
    ("Directive", "15.8.1", "Required"),
    ("Rule", "16.5.1", "Required"),
    ("Rule", "16.5.2", "Required"),
    ("Rule", "16.6.1", "Advisory"),
    ("Rule", "17.8.1", "Required"),
    ("Rule", "18.1.1", "Required"),
    ("Rule", "18.1.2", "Required"),
    ("Rule", "18.3.1", "Advisory"),
    ("Rule", "18.3.2", "Required"),
    ("Rule", "18.3.3", "Required"),
    ("Rule", "18.4.1", "Required"),
    ("Rule", "18.5.1", "Advisory"),
    ("Rule", "18.5.2", "Advisory"),
    ("Rule", "19.0.1", "Required"),
    ("Rule", "19.0.2", "Required"),
    ("Rule", "19.0.3", "Advisory"),
    ("Rule", "19.0.4", "Advisory"),
    ("Rule", "19.1.1", "Required"),
    ("Rule", "19.1.2", "Required"),
    ("Rule", "19.1.3", "Required"),
    ("Rule", "19.2.1", "Required"),
    ("Rule", "19.2.2", "Required"),
    ("Rule", "19.2.3", "Required"),
    ("Rule", "19.3.1", "Advisory"),
    ("Rule", "19.3.2", "Required"),
    ("Rule", "19.3.3", "Required"),
    ("Rule", "19.3.4", "Required"),
    ("Rule", "19.3.5", "Advisory"),
    ("Rule", "19.6.1", "Advisory"),
    ("Rule", "21.2.1", "Required"),
    ("Rule", "21.2.2", "Required"),
    ("Rule", "21.2.3", "Required"),
    ("Rule", "21.2.4", "Required"),
    ("Rule", "21.6.1", "Advisory"),
    ("Rule", "21.6.2", "Required"),
    ("Rule", "21.6.3", "Required"),
    ("Rule", "21.6.4", "Required"),
    ("Rule", "21.6.5", "Required"),
    ("Rule", "21.10.1", "Required"),
    ("Rule", "21.10.2", "Required"),
    ("Rule", "21.10.3", "Required"),
    ("Rule", "22.3.1", "Required"),
    ("Rule", "22.4.1", "Required"),
    ("Rule", "23.11.1", "Advisory"),
    ("Rule", "24.5.1", "Required"),
    ("Rule", "24.5.2", "Required"),
    ("Rule", "25.5.1", "Required"),
    ("Rule", "25.5.2", "Mandatory"),
    ("Rule", "25.5.3", "Mandatory"),
    ("Rule", "26.3.1", "Advisory"),
    ("Rule", "28.3.1", "Required"),
    ("Rule", "28.6.1", "Required"),
    ("Rule", "28.6.2", "Required"),
    ("Rule", "28.6.3", "Required"),
    ("Rule", "28.6.4", "Required"),
    ("Rule", "30.0.1", "Required"),
    ("Rule", "30.0.2", "Required"),
]

CPP_CHECKS: dict[str, tuple[str, str | None, str]] = {
    "R0.0.1": ("partial", "clang-analyzer-alpha.deadcode.UnreachableCode", "The analyzer reports some unreachable statements."),
    "R0.0.2": ("partial", "bugprone-redundant-branch-condition", "The tidy check reports some invariant branches."),
    "R0.1.2": ("partial", "bugprone-unused-return-value", "The tidy check reports some discarded return values."),
    "R0.2.1": ("partial", "bugprone-unused-local-non-trivial-variable", "The tidy check reports some unused local objects."),
    "R0.2.2": ("partial", "misc-unused-parameters", "The tidy check reports unused named parameters."),
    "D0.3.2": ("not-statically-checkable", None, "Function preconditions are not decided by one published check."),
    "R4.1.1": ("not-statically-checkable", None, "C++17 conformance is a compiler setting, not one tidy check."),
    "R4.1.3": ("not-statically-checkable", None, "Absence of undefined behavior is not decided by one published check."),
    "R4.6.1": ("partial", "clang-diagnostic-unsequenced", "The compiler diagnostic covers some unsequenced accesses."),
    "R7.11.1": ("partial", "modernize-use-nullptr", "The tidy check rewrites null pointer constants and does not cover every context."),
    "R8.2.2": ("partial", "cppcoreguidelines-pro-type-cstyle-cast", "The tidy check reports C-style casts. Functional-notation casts need a separate check."),
    "R8.2.3": ("partial", "cppcoreguidelines-pro-type-const-cast", "The tidy check reports const_cast and not every qualification removal."),
    "R8.2.5": ("full", "cppcoreguidelines-pro-type-reinterpret-cast", "The tidy check reports every reinterpret_cast."),
    "R8.7.1": ("partial", "cppcoreguidelines-pro-bounds-pointer-arithmetic", "The tidy check reports pointer arithmetic and does not prove the resulting pointer is valid."),
    "R9.3.1": ("full", "readability-braces-around-statements", "The tidy check requires a compound statement for selection and iteration bodies."),
    "R9.4.2": ("partial", "bugprone-switch-missing-default-case", "The tidy check covers a missing default and not every switch-structure constraint."),
    "R9.6.1": ("full", "cppcoreguidelines-avoid-goto", "The tidy check reports goto statements."),
    "R9.6.5": ("partial", "clang-diagnostic-return-type", "The compiler diagnostic covers missing returns on some paths."),
    "R10.4.1": ("full", "hicpp-no-assembler", "The tidy check reports asm declarations."),
    "R11.3.1": ("partial", "cppcoreguidelines-avoid-c-arrays", "The tidy check reports C arrays and allows the exceptions that check documents."),
    "R11.6.2": ("partial", "clang-analyzer-core.uninitialized.Assign", "The analyzer reports some reads of uninitialized values."),
    "R12.3.1": ("partial", "cppcoreguidelines-pro-type-union-access", "The tidy check reports union access and not every union declaration."),
    "R15.0.1": ("partial", "cppcoreguidelines-special-member-functions", "The tidy check covers the rule of five and not every special-member case."),
    "R15.1.1": ("partial", "clang-analyzer-optin.cplusplus.VirtualCall", "The analyzer reports some virtual calls during construction or destruction."),
    "R15.1.3": ("partial", "google-explicit-constructor", "The tidy check reports converting constructors that are not explicit."),
    "D15.8.1": ("partial", "bugprone-unhandled-self-assignment", "The tidy check reports some assignment operators that ignore self-assignment."),
    "R18.3.2": ("partial", "misc-throw-by-value-catch-by-reference", "The tidy check reports catch-by-value and not every handler form."),
    "R18.5.1": ("partial", "bugprone-exception-escape", "The tidy check reports some exceptions leaving a noexcept function."),
    "R19.2.1": ("partial", "llvm-header-guard", "A header-guard check covers the common multiple-inclusion precaution only."),
    "R19.3.4": ("partial", "bugprone-macro-parentheses", "The tidy check covers unparenthesized macro parameters."),
    "R28.6.1": ("partial", "performance-move-const-arg", "The tidy check reports some const objects passed to std::move."),
    "R28.6.2": ("partial", "cppcoreguidelines-missing-std-forward", "The tidy check reports some forwarding references that are not forwarded."),
    "R28.6.3": ("partial", "bugprone-use-after-move", "The tidy check reports some uses of moved-from objects."),
    "R28.6.4": ("partial", "bugprone-unused-return-value", "The tidy check can report a discarded algorithm result when the function is configured."),
}


_C_ITEMS: list[dict] | None = None


def load_c_items() -> list[dict]:
    if _C_ITEMS is not None:
        return _C_ITEMS
    return _read_c_items()


def _read_c_items() -> list[dict]:
    data = json.loads(SRC.read_text(encoding="utf-8"))
    items: list[dict] = []

    def walk(node: dict) -> None:
        if "status" in node or "classification" in node:
            items.append(
                {
                    "type": node["type"],
                    "id": node["id"],
                    "category": node["category"],
                    "languages": node.get("languages", []),
                }
            )
        for child in node.get("chapters", []):
            walk(child)
        for child in node.get("guidelines", []):
            walk(child)

    for chapter in data["chapters"]:
        walk(chapter)
    return items


def tests_for(standard: str, guideline_id: str) -> list[str]:
    folder = {"MISRA C:2012": "c2012", "MISRA C:2023": "c2023"}.get(standard)
    if folder is None:
        return []
    path = ROOT / "test" / "checkers" / "misra" / folder / guideline_id
    if not path.is_dir():
        return []
    return sorted(
        str(p.relative_to(ROOT))
        for p in path.rglob("*")
        if p.suffix in {".c", ".cpp", ".h"}
    )


def classify_c(item: dict, standard: str) -> dict:
    key = ("D" if item["type"] == "Directive" else "R") + item["id"]
    if key in dynamic_rules("c2023"):
        classification, check, reason = (
            "full",
            "misra-tidy-dynamic",
            dynamic_rules("c2023")[key].reason,
        )
    elif key in rules_for("c2023"):
        classification, check, reason = (
            "full",
            "misra-tidy",
            "misra-tidy reports the violation in the paired sample and stays quiet on the clean sample.",
        )
    else:
        classification, check, reason = C_CHECKS.get(
            key,
            ("not-statically-checkable", None, "No single static check decides this guideline."),
        )
    row = {
        "type": item["type"],
        "id": item["id"],
        "category": item["category"],
        "languages": item["languages"],
        "classification": classification,
        "check": check,
        "reason": reason,
    }
    tests = tests_for(standard, item["id"])
    if tests:
        row["tests"] = tests
    return row


def group_rows(rows: list[dict]) -> list[dict]:
    chapters: list[dict] = []
    index: dict[tuple[str, str], dict] = {}
    for row in rows:
        major = row["id"].split(".")[0]
        key = (row["type"], major)
        chapter = index.get(key)
        if chapter is None:
            chapter = {"type": row["type"], "id": major, "guidelines": []}
            index[key] = chapter
            chapters.append(chapter)
        chapter["guidelines"].append(row)
    return chapters


def write_c(standard: str, version: str, description: str, path: Path) -> None:
    rows = [classify_c(item, standard) for item in load_c_items()]
    document = {
        "name": standard,
        "version": version,
        "description": description,
        "note": "Guideline statements are omitted. Ids and categories come from the in-repo C:2023 inventory, which is the MISRA C:2012 set after Amendments 1-4 and the technical corrigenda consolidated by MISRA C:2023.",
        "chapters": group_rows(rows),
    }
    path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


def write_cpp(path: Path) -> None:
    rows = []
    for kind, guideline_id, category in CPP_GUIDELINES:
        key = ("D" if kind == "Directive" else "R") + guideline_id
        if key in dynamic_rules("cpp2023"):
            classification, check, reason = (
                "full",
                "misra-tidy-dynamic",
                dynamic_rules("cpp2023")[key].reason,
            )
        elif key in rules_for("cpp2023"):
            classification, check, reason = (
                "full",
                "misra-tidy",
                "misra-tidy reports the violation in the paired sample and stays quiet on the clean sample.",
            )
        else:
            classification, check, reason = CPP_CHECKS.get(
                key,
                ("not-statically-checkable", None, "No single static check decides this guideline."),
            )
        rows.append(
            {
                "type": kind,
                "id": guideline_id,
                "category": category,
                "classification": classification,
                "check": check,
                "reason": reason,
                "inventory": "confirmed",
            }
        )
    document = {
        "name": "MISRA C++:2023",
        "version": "2023",
        "description": "Ids confirmed by the Cppcheck Solutions public coverage index. Categories are taken from the SciTools public coverage sheet. Guideline statements are omitted.",
        "inventory_note": "The Cppcheck Solutions index lists 179 guidelines and this file contains the ids that index publishes. SciTools reports 177. The two unpublished extra ids are not invented; no inventory-unconfirmed row is added for an unknown id.",
        "chapters": group_rows(rows),
    }
    path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


def write_mapping(source: Path, destination: Path, diagnostic_prefix: str) -> None:
    data = json.loads(source.read_text(encoding="utf-8"))
    mappings = []
    for chapter in data["chapters"]:
        for row in chapter["guidelines"]:
            if not row.get("check"):
                continue
            level = {"Mandatory": "man", "Required": "req", "Advisory": "adv"}[row["category"]]
            mappings.append(
                {
                    "guideline": f"{row['type']} {row['id']}",
                    "diagnostic": f"{diagnostic_prefix}-{level}-{row['id']}",
                    "check": row["check"],
                    "coverage": row["classification"],
                }
            )
    document = {
        "name": data["name"],
        "diagnostic-mappings": mappings,
    }
    destination.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    global _C_ITEMS
    _C_ITEMS = load_c_items()
    write_c(
        "MISRA C:2023",
        "April 2023",
        "Classification of every directive and rule id in the consolidated C:2023 inventory.",
        ROOT / "compliance" / "MISRA_C_2023_compliance.json",
    )
    write_c(
        "MISRA C:2012",
        "Third Edition plus Amendments 1-4",
        "Same consolidated guideline ids as MISRA C:2023. MISRA C:2023 incorporates this amended C:2012 set.",
        ROOT / "compliance" / "MISRA_C_2012_compliance.json",
    )
    write_cpp(ROOT / "compliance" / "MISRA_CPP_2023_compliance.json")
    write_mapping(
        ROOT / "compliance" / "MISRA_C_2012_compliance.json",
        ROOT / "config" / "MISRA_C_2012_mapping.json",
        "misra-c2012",
    )
    write_mapping(
        ROOT / "compliance" / "MISRA_C_2023_compliance.json",
        ROOT / "config" / "MISRA_C_2023_mapping.json",
        "misra-c2023",
    )
    write_mapping(
        ROOT / "compliance" / "MISRA_CPP_2023_compliance.json",
        ROOT / "config" / "MISRA_CPP_2023_mapping.json",
        "misra-cpp2023",
    )


if __name__ == "__main__":
    main()
