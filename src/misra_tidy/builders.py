"""Constructors shared by the C and C++ rule tables."""

from __future__ import annotations

import re


class Rule:
    def __init__(self, bad: str, good: str, detect) -> None:
        self.bad = bad
        self.good = good
        self._detect = detect

    def detect(self, stripped: str) -> list[str]:
        return self._detect(stripped)


def pattern(bad: str, good: str, regex: str) -> Rule:
    compiled = re.compile(regex)

    def detect(stripped: str) -> list[str]:
        return [match.group(0) for match in compiled.finditer(stripped)]

    return Rule(bad, good, detect)


def call_any(bad: str, good: str, names: tuple[str, ...]) -> Rule:
    compiled = re.compile(r"\b(" + "|".join(names) + r")\s*\(")

    def detect(stripped: str) -> list[str]:
        return [match.group(1) for match in compiled.finditer(stripped)]

    return Rule(bad, good, detect)


def include_any(bad: str, good: str, headers: tuple[str, ...]) -> Rule:
    compiled = re.compile(
        r"#\s*include\s*[<\"](" + "|".join(re.escape(header) for header in headers) + r")[>\"]"
    )

    def detect(stripped: str) -> list[str]:
        return [match.group(1) for match in compiled.finditer(stripped)]

    return Rule(bad, good, detect)
