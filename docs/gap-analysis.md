# MISRA coverage gap analysis

This catalog classifies every guideline id the repository can confirm. It does not add checker implementations. A row is complete when it is `full`, `partial`, or `not-statically-checkable`, or when it is `unmapped` with an explicit reason. Unmapped rows are the remainder: closing them needs a clang-tidy or Automotive check this repository does not own.

MISRA C:2012 in this matrix is the Third Edition plus Amendments 1-4, which is the guideline set MISRA C:2023 consolidated. The two C matrices therefore share ids and classifications. C++:2008 is out of scope.

## Counts

| Standard | Guidelines | Full | Partial | Not statically checkable | Unmapped |
| --- | ---: | ---: | ---: | ---: | ---: |
| MISRA C:2012 | 221 | 22 | 22 | 17 | 160 |
| MISRA C:2023 | 221 | 22 | 22 | 17 | 160 |
| MISRA C++:2023 | 179 | 4 | 27 | 3 | 145 |

Mapped rows name a published clang-tidy check, a clang-tidy-automotive check, or a `misra-c2023-*` diagnostic that a fixture in this repository already runs. Cppcheck identifiers are not used as mappings.

## Tests

This repository owns no checker sources, so no new positive or negative tests were added. Existing fixtures under `test/checkers/misra/` are linked from the C matrices by directory id.

Several fixtures invoke a diagnostic id that does not match the directory:

- `c2023/11.9` runs `misra-c2023-req-11.3`
- `c2023/17.3` and `c2012/17.6` and `c2012/20.3` run `misra-*-adv-15.1`
- `c2023/17.6` and `c2023/20.3` run `misra-c2023-adv-20.5`
- `c2023/21.3` runs `misra-c2023-req-21.5`, the same id as `c2023/21.5`

Those rows stay `partial` because the fixture is not evidence for the directory id.

## C++ inventory

The C++ matrix has 179 ids from the Cppcheck Solutions public coverage index. SciTools reports 177 guidelines. The two ids that would make the counts differ are not published as ids, so they are not invented and there is no `inventory-unconfirmed` row.

## Unmapped remainder

Each unmapped id has the reason: no published clang-tidy or clang-tidy-automotive check is recorded for it. The ids are:

### MISRA C:2023 and MISRA C:2012

Dir 4.6, Dir 4.7, Dir 4.8, Dir 4.9, Dir 4.12, Dir 4.14, Dir 5.3, 1.5, 4.2, 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8, 5.9, 7.2, 7.4, 7.5, 7.6, 8.2, 8.4, 8.5, 8.6, 8.7, 8.8, 8.9, 8.11, 8.12, 8.13, 8.15, 8.16, 8.17, 9.1, 9.2, 9.3, 9.4, 9.5, 9.6, 9.7, 10.1, 10.2, 10.3, 10.4, 10.5, 10.6, 10.7, 10.8, 11.1, 11.2, 11.3, 11.4, 11.5, 11.6, 11.7, 11.8, 11.10, 12.1, 12.2, 12.4, 12.5, 12.6, 13.1, 13.2, 13.3, 13.4, 13.5, 13.6, 14.1, 14.2, 14.4, 15.3, 15.4, 15.5, 15.7, 16.1, 16.2, 16.5, 16.6, 17.2, 17.4, 17.5, 17.8, 17.9, 17.10, 17.11, 17.12, 17.13, 18.1, 18.2, 18.3, 18.4, 18.5, 18.6, 18.7, 18.8, 18.9, 18.10, 19.1, 19.2, 20.1, 20.2, 20.4, 20.5, 20.6, 20.8, 20.9, 20.10, 20.11, 20.12, 20.13, 20.14, 21.2, 21.4, 21.6, 21.8, 21.9, 21.10, 21.11, 21.12, 21.13, 21.14, 21.15, 21.16, 21.17, 21.19, 21.20, 21.22, 21.23, 21.25, 21.26, 22.2, 22.3, 22.4, 22.5, 22.6, 22.7, 22.8, 22.9, 22.10, 22.11, 22.12, 22.13, 22.14, 22.15, 22.16, 22.17, 22.18, 22.19, 22.20, 23.1, 23.2, 23.3, 23.4, 23.5, 23.6, 23.7, 23.8

### MISRA C++:2023

0.1.1, 0.2.3, 0.2.4, Dir 0.3.1, 4.1.2, 5.0.1, 5.7.1, 5.7.3, 5.10.1, 5.13.1, 5.13.2, 5.13.3, 5.13.4, 5.13.5, 5.13.6, 5.13.7, Dir 5.7.2, 6.0.1, 6.0.2, 6.0.3, 6.0.4, 6.2.1, 6.2.2, 6.2.3, 6.2.4, 6.4.1, 6.4.2, 6.4.3, 6.5.1, 6.5.2, 6.7.1, 6.7.2, 6.8.1, 6.8.2, 6.8.3, 6.8.4, 6.9.1, 6.9.2, 7.0.1, 7.0.2, 7.0.3, 7.0.4, 7.0.5, 7.0.6, 7.11.2, 7.11.3, 8.0.1, 8.1.1, 8.1.2, 8.2.1, 8.2.4, 8.2.6, 8.2.7, 8.2.8, 8.2.9, 8.2.10, 8.2.11, 8.3.1, 8.3.2, 8.7.2, 8.9.1, 8.14.1, 8.18.1, 8.18.2, 8.19.1, 8.20.1, 9.2.1, 9.4.1, 9.5.1, 9.5.2, 9.6.2, 9.6.3, 9.6.4, 10.0.1, 10.1.1, 10.1.2, 10.2.1, 10.2.2, 10.2.3, 10.3.1, 11.3.2, 11.6.1, 11.6.3, 12.2.1, 12.2.2, 12.2.3, 13.1.1, 13.1.2, 13.3.1, 13.3.2, 13.3.3, 13.3.4, 14.1.1, 15.0.2, 15.1.2, 15.1.4, 15.1.5, 16.5.1, 16.5.2, 16.6.1, 17.8.1, 18.1.1, 18.1.2, 18.3.1, 18.3.3, 18.4.1, 18.5.2, 19.0.1, 19.0.2, 19.0.3, 19.0.4, 19.1.1, 19.1.2, 19.1.3, 19.2.2, 19.2.3, 19.3.1, 19.3.2, 19.3.3, 19.3.5, 19.6.1, 21.2.1, 21.2.2, 21.2.3, 21.2.4, 21.6.1, 21.6.2, 21.6.3, 21.6.4, 21.6.5, 21.10.1, 21.10.2, 21.10.3, 22.3.1, 22.4.1, 23.11.1, 24.5.1, 24.5.2, 25.5.1, 25.5.2, 25.5.3, 26.3.1, 28.3.1, 30.0.1, 30.0.2

