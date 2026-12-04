"""Non-static checks for guidelines a source pattern cannot decide.

Runtime guidelines are compiled and executed under UndefinedBehaviorSanitizer
or ThreadSanitizer. Documentation guidelines are decided by an evidence record
supplied with the translation unit.
"""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_WORK = _ROOT / ".tmp"


def _oracle(source: str, language: str, flags: list[str], execute: bool) -> str:
    _WORK.mkdir(exist_ok=True)
    suffix = ".cpp" if language == "c++" else ".c"
    compiler = "clang++" if language == "c++" else "clang"
    with tempfile.TemporaryDirectory(dir=_WORK) as directory:
        folder = Path(directory)
        src = folder / f"unit{suffix}"
        binary = folder / "unit"
        src.write_text(source, encoding="utf-8")
        environment = os.environ.copy()
        environment["TMPDIR"] = str(_WORK)
        compile_run = subprocess.run(
            [compiler, *flags, "-o", str(binary), str(src)],
            capture_output=True,
            text=True,
            env=environment,
            check=False,
        )
        output = compile_run.stdout + compile_run.stderr
        if compile_run.returncode != 0 or not execute or not binary.exists():
            return output
        run = subprocess.run(
            [str(binary)],
            capture_output=True,
            text=True,
            env=environment,
            check=False,
        )
        output += run.stdout + run.stderr
        if run.returncode < 0 or run.returncode > 127:
            output += f"\nsignal {run.returncode}\n"
        return output


def _runtime(pattern: str, language: str, flags: list[str]):
    def detect(source: str, evidence: dict | None = None) -> list[str]:
        del evidence
        output = _oracle(source, language, flags, execute=True)
        if re.search(pattern, output):
            return [pattern]
        return []

    return detect


def _compile_fails(language: str, flags: list[str]):
    def detect(source: str, evidence: dict | None = None) -> list[str]:
        del evidence
        output = _oracle(source, language, flags, execute=False)
        if re.search(r"error:", output):
            return ["compile error"]
        return []

    return detect


def _evidence_required(key: str, source_pattern: str | None = None):
    compiled = re.compile(source_pattern) if source_pattern else None

    def detect(source: str, evidence: dict | None = None) -> list[str]:
        if compiled is not None and compiled.search(source) is None:
            return []
        record = evidence or {}
        if record.get(key):
            return []
        return [f"missing evidence {key}"]

    return detect


def _extensions(language: str, flags: list[str]):
    def detect(source: str, evidence: dict | None = None) -> list[str]:
        output = _oracle(source, language, flags, execute=False)
        if not re.search(r"error:", output):
            return []
        if (evidence or {}).get("extensions"):
            return []
        return ["undocumented extension"]

    return detect


_VALID = "int main(void) { return 0; }\n"
_VALID_CPP = "int main() { return 0; }\n"
_OVERFLOW = "#include <limits.h>\nint main(void) { int x = INT_MAX; return x + 1; }\n"
_OVERFLOW_CPP = "#include <limits.h>\nint main() { int x = INT_MAX; return x + 1; }\n"
_K_AND_R = "int old(x) int x; { return x; }\nint main(void) { return old(1); }\n"
_ASM = 'int main(void) { __asm__("nop"); return 0; }\n'
_SHIFT = "int main(void) { int x = -1; return x >> 1; }\n"
_ARGV = "int main(int argc, char **argv) { return argv[argc - 1] != 0; }\n"
_MALLOC = "#include <stdlib.h>\nint main(void) { void *p = malloc(8); (void)p; return 0; }\n"
_RACE_BAD = """#include <pthread.h>
int shared;
void *work(void *p) {
  for (int i = 0; i < 100000; i++) shared++;
  return p;
}
int main(void) {
  pthread_t thread;
  pthread_create(&thread, 0, work, 0);
  for (int i = 0; i < 100000; i++) shared++;
  pthread_join(thread, 0);
  return 0;
}
"""
_RACE_GOOD = "int main(void) { int shared = 0; shared++; return shared; }\n"
_DEAD_BAD = """#include <pthread.h>
pthread_mutex_t first = PTHREAD_MUTEX_INITIALIZER;
pthread_mutex_t second = PTHREAD_MUTEX_INITIALIZER;
void *one(void *p) {
  pthread_mutex_lock(&first);
  pthread_mutex_lock(&second);
  pthread_mutex_unlock(&second);
  pthread_mutex_unlock(&first);
  return p;
}
void *two(void *p) {
  pthread_mutex_lock(&second);
  pthread_mutex_lock(&first);
  pthread_mutex_unlock(&first);
  pthread_mutex_unlock(&second);
  return p;
}
int main(void) {
  pthread_t left;
  pthread_t right;
  pthread_create(&left, 0, one, 0);
  pthread_create(&right, 0, two, 0);
  pthread_join(left, 0);
  pthread_join(right, 0);
  return 0;
}
"""
_DEAD_GOOD = """#include <pthread.h>
pthread_mutex_t only = PTHREAD_MUTEX_INITIALIZER;
int main(void) {
  pthread_mutex_lock(&only);
  pthread_mutex_unlock(&only);
  return 0;
}
"""
_NULL_COPY = "#include <string.h>\nint main(void) { memcpy(0, 0, 4); return 0; }\n"
_GOOD_COPY = """#include <string.h>
int main(void) {
  char source[4] = {1, 2, 3, 4};
  char destination[4];
  memcpy(destination, source, 4);
  return destination[0];
}
"""
_FLOAT_BAD = "int main() { volatile float denominator = 0; float value = 1.0f / denominator; return value == 0; }\n"
_FLOAT_GOOD = "int main() { volatile float denominator = 2; float value = 1.0f / denominator; return value == 0; }\n"
_CPP20 = "consteval int value() { return 1; }\nint main() { return value(); }\n"

_UBSAN = ["-fsanitize=undefined", "-fno-sanitize-recover=undefined"]
_TSAN = ["-fsanitize=thread", "-pthread", "-O0"]
_PEDANTIC = ["-std=c11", "-pedantic-errors", "-Werror"]
_CPP17 = ["-std=c++17", "-pedantic-errors", "-Werror"]
_FLOAT = ["-fsanitize=float-divide-by-zero", "-fno-sanitize-recover=float-divide-by-zero"]


class DynamicRule:
    def __init__(self, bad: str, good: str, detect, bad_evidence=None, good_evidence=None, reason: str = "") -> None:
        self.bad = bad
        self.good = good
        self.bad_evidence = bad_evidence or {}
        self.good_evidence = good_evidence or {}
        self.reason = reason
        self._detect = detect

    def detect(self, source: str, evidence: dict | None = None) -> list[str]:
        return self._detect(source, evidence)


def _documented(bad: str, good: str, key: str, source_pattern: str | None, reason: str, waiver: str) -> DynamicRule:
    return DynamicRule(
        bad,
        good,
        _evidence_required(key, source_pattern),
        {},
        {key: [waiver]},
        reason,
    )


C_DYNAMIC: dict[str, DynamicRule] = {
    "D1.1": _documented(
        _SHIFT, _SHIFT, "implementation-defined", r">>",
        "A signed shift is accepted only when the evidence record documents that implementation-defined behavior.",
        "signed right shift",
    ),
    "D2.1": DynamicRule(
        "int main(void) { return }\n", _VALID, _compile_fails("c", ["-std=c11", "-fsyntax-only"]),
        reason="The translation unit is compiled and any compiler error is a finding.",
    ),
    "D3.1": _documented(_ASM, _ASM, "assembly", r"__asm__", "Assembly is accepted only with an evidence entry.", "nop"),
    "D4.1": DynamicRule(
        _OVERFLOW, _VALID, _runtime(r"runtime error:", "c", _UBSAN),
        reason="The program is executed under UndefinedBehaviorSanitizer.",
    ),
    "D4.2": _documented(_ASM, _ASM, "assembly", r"__asm__", "Assembly is accepted only with an evidence entry.", "nop"),
    "D4.3": _documented(_ASM, _ASM, "assembly", r"__asm__", "Assembly is accepted only with an evidence entry.", "nop"),
    "D4.4": _documented(_VALID, _VALID, "language-subset", None, "The selected language subset is an evidence record.", "c11"),
    "D4.5": _documented(_VALID, _VALID, "identifier-review", None, "Visual identifier review is an evidence record.", "reviewed"),
    "D4.11": DynamicRule(
        _NULL_COPY, _GOOD_COPY, _runtime(r"signal ", "c", ["-std=c11"]),
        reason="A library call that violates its precondition is executed and must fault.",
    ),
    "D4.13": _documented(_MALLOC, _MALLOC, "resources", r"\bmalloc\s*\(", "Allocated resources are accepted only when evidence records their release.", "released"),
    "D4.14": _documented(_ARGV, _ARGV, "taint-validated", r"\bargv\b", "External input is accepted only when evidence records validation.", "argv checked"),
    "D4.15": _documented(_VALID, _VALID, "external-identifiers", None, "External-identifier comparison is an evidence record.", "compared"),
    "D5.1": DynamicRule(
        _RACE_BAD, _RACE_GOOD, _runtime(r"ThreadSanitizer: data race", "c", _TSAN),
        reason="The program is executed under ThreadSanitizer.",
    ),
    "D5.2": DynamicRule(
        _DEAD_BAD, _DEAD_GOOD, _runtime(r"lock-order-inversion", "c", _TSAN),
        reason="The program is executed under ThreadSanitizer, which reports lock-order inversions.",
    ),
    "R1.1": DynamicRule(
        _K_AND_R, _VALID, _compile_fails("c", _PEDANTIC),
        reason="The translation unit is compiled as C11 with pedantic errors.",
    ),
    "R1.2": DynamicRule(
        _K_AND_R, _K_AND_R, _extensions("c", _PEDANTIC), {}, {"extensions": ["old-style definition"]},
        reason="A pedantic failure is waived only by an extensions evidence entry.",
    ),
    "R1.3": DynamicRule(
        _OVERFLOW, _VALID, _runtime(r"runtime error:", "c", _UBSAN),
        reason="The program is executed under UndefinedBehaviorSanitizer.",
    ),
    "R1.4": DynamicRule(
        _K_AND_R, _VALID, _compile_fails("c", _PEDANTIC),
        reason="Deprecated language forms are rejected by a pedantic C11 compile.",
    ),
}

CPP_DYNAMIC: dict[str, DynamicRule] = {
    "D0.3.1": DynamicRule(
        _FLOAT_BAD, _FLOAT_GOOD, _runtime(r"runtime error:", "c++", _FLOAT),
        reason="The program is executed under the floating-point divide sanitizer.",
    ),
    "D0.3.2": DynamicRule(
        _NULL_COPY, _GOOD_COPY, _runtime(r"signal ", "c++", ["-std=c++17"]),
        reason="A library call that violates its precondition is executed and must fault.",
    ),
    "R4.1.1": DynamicRule(
        _CPP20, _VALID_CPP, _compile_fails("c++", _CPP17),
        reason="The translation unit is compiled as C++17 with pedantic errors.",
    ),
    "R4.1.3": DynamicRule(
        _OVERFLOW_CPP, _VALID_CPP, _runtime(r"runtime error:", "c++", ["-std=c++17", *_UBSAN]),
        reason="The program is executed under UndefinedBehaviorSanitizer.",
    ),
}


def dynamic_rules(standard: str) -> dict[str, DynamicRule]:
    if standard in {"c2012", "c2023"}:
        return C_DYNAMIC
    if standard == "cpp2023":
        return CPP_DYNAMIC
    raise ValueError(standard)


def check_dynamic(standard: str, source: str, evidence: dict | None = None, only: str | None = None) -> list[str]:
    findings: list[str] = []
    for rule_id, rule in dynamic_rules(standard).items():
        if only is not None and rule_id != only:
            continue
        for hit in rule.detect(source, evidence):
            findings.append(f"{rule_id} {hit}")
    return findings
