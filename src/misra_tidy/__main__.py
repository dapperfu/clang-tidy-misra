"""Report misra-tidy findings for C or C++ translation units."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from misra_tidy.engine import check_source


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="misra-tidy")
    parser.add_argument("--std", required=True, choices=("c2012", "c2023", "cpp2023"))
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args(argv)
    failed = False
    for path in args.paths:
        text = path.read_text(encoding="utf-8")
        findings = check_source(args.std, text)
        for finding in findings:
            print(f"{path}:{finding}")
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
