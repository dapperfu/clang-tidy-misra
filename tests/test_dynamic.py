"""Non-static guidelines fire on their bad sample and stay quiet on the clean sample."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from misra_tidy.dynamic import check_dynamic, dynamic_rules  # noqa: E402
from misra_tidy.engine import not_static  # noqa: E402


class DynamicTests(unittest.TestCase):
    def assert_dynamic(self, standard: str) -> None:
        rules = dynamic_rules(standard)
        self.assertEqual(not_static(standard), set(rules))
        problems: list[str] = []
        for rule_id, rule in sorted(rules.items()):
            bad = check_dynamic(standard, rule.bad, rule.bad_evidence, only=rule_id)
            good = check_dynamic(standard, rule.good, rule.good_evidence, only=rule_id)
            if not bad:
                problems.append(f"{rule_id} missed")
            if good:
                problems.append(f"{rule_id} flagged {good}")
        self.assertFalse(problems, "\n".join(problems))

    def test_c(self) -> None:
        self.assert_dynamic("c2023")

    def test_cpp(self) -> None:
        self.assert_dynamic("cpp2023")


if __name__ == "__main__":
    unittest.main()
