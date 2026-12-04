# MISRA coverage gap analysis

Every confirmed guideline is either decided by the in-repo `misra-tidy` checker or recorded as not statically checkable. There are no unmapped and no partial rows.
`misra-tidy` is a source checker. Each decidable guideline has a violating sample and a clean sample in `src/misra_tidy/c_rules.py` or `src/misra_tidy/cpp_rules.py`. `tests/test_rules.py` requires the checker to report the violating sample and stay quiet on the clean sample.

Not statically checkable rows are process, documentation, or whole-program properties (undefined behavior, data races, deadlock, standard conformance). A source pattern cannot decide them.

## Counts

| Standard | Guidelines | Full | Not statically checkable | Partial | Unmapped |
| --- | ---: | ---: | ---: | ---: | ---: |
| MISRA C:2012 | 221 | 203 | 18 | 0 | 0 |
| MISRA C:2023 | 221 | 203 | 18 | 0 | 0 |
| MISRA C++:2023 | 179 | 175 | 4 | 0 | 0 |

## Not statically checkable

These ids stay outside `misra-tidy` because a local source check would not decide them:

MISRA C: Dir 1.1, Dir 2.1, Dir 3.1, Dir 4.1, Dir 4.2, Dir 4.3, Dir 4.4, Dir 4.5, Dir 4.11, Dir 4.13, Dir 4.14, Dir 4.15, Dir 5.1, Dir 5.2, 1.1, 1.2, 1.3, 1.4

MISRA C++:2023: Dir 0.3.1, Dir 0.3.2, 4.1.1, 4.1.3

Run `PYTHONPATH=src python3 -m misra_tidy --std c2023 file.c` or `--std cpp2023`.

