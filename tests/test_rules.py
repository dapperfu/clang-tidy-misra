"""Every decidable guideline fires on its bad sample and stays quiet on its good sample."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from misra_tidy.engine import check_source, not_static, rules_for  # noqa: E402
from misra_tidy.strip import strip_code  # noqa: E402


def guideline_ids(filename: str) -> set[str]:
    document = json.loads((ROOT / "compliance" / filename).read_text(encoding="utf-8"))
    found = set()
    for chapter in document["chapters"]:
        for row in chapter["guidelines"]:
            prefix = "D" if row["type"] == "Directive" else "R"
            found.add(prefix + row["id"])
    return found


class RuleTests(unittest.TestCase):
    def assert_rules(self, standard: str, filename: str) -> None:
        rules = rules_for(standard)
        expected = guideline_ids(filename) - not_static(standard)
        self.assertEqual(expected, set(rules), f"rule table mismatch for {standard}")
        problems: list[str] = []
        for rule_id, rule in sorted(rules.items()):
            bad = check_source(standard, rule.bad, only=rule_id)
            good = check_source(standard, rule.good, only=rule_id)
            if not bad:
                problems.append(f"{rule_id} missed {strip_code(rule.bad)!r}")
            if good:
                problems.append(f"{rule_id} flagged {strip_code(rule.good)!r}: {good}")
        self.assertFalse(problems, "\n".join(problems))

    def test_c2023(self) -> None:
        self.assert_rules("c2023", "MISRA_C_2023_compliance.json")

    def test_cpp2023(self) -> None:
        self.assert_rules("cpp2023", "MISRA_CPP_2023_compliance.json")


if __name__ == "__main__":
    unittest.main()
