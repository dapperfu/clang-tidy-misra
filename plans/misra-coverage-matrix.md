# MISRA coverage matrix

Saved from the approved coverage-matrix plan before other edits.

## What complete means

This repository stays a mapping and status catalog. Checker implementations stay in Clang-Tidy and clang-tidy-automotive.

A guideline is done when the matrix records:

- standard, kind (directive or rule), id, category (Mandatory / Required / Advisory)
- classification: `full`, `partial`, `not-statically-checkable`, or `unmapped`
- a published clang-tidy or Automotive check when one is known, otherwise an explicit unmapped rationale
- a short classification reason that does not quote MISRA normative text

This repository owns no checker sources. Existing fixtures under `test/checkers/misra/` stay as external-check examples and are linked from the matrix when the directory exists. No new tests are added.

MISRA C++ in this plan means MISRA C++:2023. C++:2008 is out of scope.

## Work

1. Normalize the C:2023 matrix already in `compliance/MISRA_C_2023_compliance.json`.
2. Add the same consolidated id set for MISRA C:2012 (Third Edition plus the amendments C:2023 incorporated).
3. Add MISRA C++:2023 ids confirmed by a public coverage index. Do not invent ids the index does not list.
4. Write per-standard mapping JSON. Do not store guideline headings.
5. Validate that every id has a classification, a category, and either a check or a rationale.
6. Summarize counts in `docs/gap-analysis.md`.

Copyright: ids, categories, and check names only.
