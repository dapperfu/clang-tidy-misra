# Clang-Tidy MISRA support

This repository maps MISRA C:2012, MISRA C:2023, and MISRA C++:2023 guideline ids to checks, and runs those checks with `misra-tidy`.

`misra-tidy` reads a translation unit and reports one line per finding, `path:RULE text`. A clean file exits 0. A file with findings exits 1.

Source patterns live in [src/misra_tidy/c_rules.py](src/misra_tidy/c_rules.py) and [src/misra_tidy/cpp_rules.py](src/misra_tidy/cpp_rules.py). Guidelines that a source pattern cannot decide are checked by [src/misra_tidy/dynamic.py](src/misra_tidy/dynamic.py): pedantic compilation, UndefinedBehaviorSanitizer, ThreadSanitizer, a faulting library call, or an evidence record.

The coverage counts are in [docs/gap-analysis.md](docs/gap-analysis.md).

Official MISRA documents are not included. This project is independent and is not affiliated with or endorsed by the MISRA Consortium.

## Run the checker

Clang 18 or newer is required for the dynamic pass. From the repository root:

```bash
PYTHONPATH=src python3 -m misra_tidy --std c2023 path/to/file.c
PYTHONPATH=src python3 -m misra_tidy --std c2012 path/to/file.c
PYTHONPATH=src python3 -m misra_tidy --dynamic --evidence examples/evidence.json --std c2023 path/to/file.c
PYTHONPATH=src python3 -m misra_tidy --dynamic --std cpp2023 path/to/file.cpp
```

`--std` is `c2012`, `c2023`, or `cpp2023`. `--dynamic` adds the compile-and-run checks. `--evidence` is a JSON object. The C dynamic checks expect the keys in [examples/evidence.json](examples/evidence.json).

## Examples

The files under [examples/](examples/) compile with Clang and show both outcomes.

```bash
clang -std=c11 -Wall -Werror -o /tmp/compliant-c examples/c/compliant.c
clang -std=c11 -Wall -Werror -o /tmp/noncompliant-c examples/c/noncompliant.c
clang++ -std=c++17 -Wall -Werror -o /tmp/compliant-cpp examples/cpp/compliant.cpp
clang++ -std=c++17 -Wall -Werror -o /tmp/noncompliant-cpp examples/cpp/noncompliant.cpp
```

The compliant programs exit 0 from the checker, including the dynamic pass:

```bash
PYTHONPATH=src python3 -m misra_tidy --dynamic --evidence examples/evidence.json --std c2023 examples/c/compliant.c
PYTHONPATH=src python3 -m misra_tidy --dynamic --std cpp2023 examples/cpp/compliant.cpp
```

The noncompliant programs also compile. The checker exits 1. The C file reports octal `012` (`R7.1`), a comma operator (`R12.3`), `goto` (`R15.1`), and `malloc` (`R21.3`, `D4.12`). The C++ file reports `NULL` (`R7.11.1`), `reinterpret_cast` (`R8.2.5`), and `goto` (`R9.6.1`).

```bash
PYTHONPATH=src python3 -m misra_tidy --std c2023 examples/c/noncompliant.c
PYTHONPATH=src python3 -m misra_tidy --std cpp2023 examples/cpp/noncompliant.cpp
```

## Tests

```bash
PYTHONPATH=src python3 tests/test_rules.py
PYTHONPATH=src python3 tests/test_dynamic.py
python3 scripts/validate_matrix.py
``` 

**Note**: Official MISRA documents must be purchased and are protected
by copyright. This project is independent and is not affiliated with or
endorsed by the MISRA Consortium.

## License

Source code in this repository is under the LLVM license. See [LICENSE.TXT](LICENSE.TXT). Guideline statements from the MISRA documents are not included.

## Contributing

Feel free to open issues or pull requests if you'd like to contribute to
this project. Contributions are always welcome!

**Note:** This project is not officially associated with MISRA or LLVM. It is
an independent initiative to develop clang-tidy checks for MISRA C 2023 and
MISRA C 2012. Any contributions or code changes are not officially endorsed
by MISRA or LLVM.
