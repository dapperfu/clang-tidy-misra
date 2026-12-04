# MISRA coverage gap analysis

Every confirmed guideline is decided. Source patterns are checked by `misra-tidy`. The remaining guidelines are checked non-statically by `misra-tidy-dynamic`: compile the program, run it under UndefinedBehaviorSanitizer or ThreadSanitizer, or require an evidence record for a project decision.

There are no partial, unmapped, or not-statically-checkable rows.

## Counts

| Standard | Guidelines | Source check | Dynamic check |

| --- | ---: | ---: | ---: |
| MISRA C:2012 | 221 | 203 | 18 |
| MISRA C:2023 | 221 | 203 | 18 |
| MISRA C++:2023 | 179 | 175 | 4 |

## Dynamic methods

- Compiler: C11 or C++17 with pedantic errors, for conformance, deprecated forms, and a clean translation.
- UndefinedBehaviorSanitizer, for overflow and other runtime undefined behavior.
- ThreadSanitizer, for data races and lock-order inversions.
- Execution of a library call that violates a precondition, which must fault.
- Floating-point divide sanitizer.
- An evidence JSON file, passed with `--evidence`, for implementation-defined behavior, assembly, the language subset, identifier review, resource release, taint validation, external identifiers, and documented extensions.

Run both passes with `PYTHONPATH=src python3 -m misra_tidy --dynamic --std c2023 file.c`.

