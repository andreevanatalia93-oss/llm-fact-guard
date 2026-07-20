"""Command-line entry point: `python -m fact_guard`.

Two modes:
  check   <source.txt> <tailored.txt>   — verify existing text (no API key needed)
  tailor  <source.txt> <job.txt>        — generate with Claude, then verify
"""

from __future__ import annotations

import argparse
import pathlib
import sys

from . import check, scrub


def _read(path: str) -> str:
    return pathlib.Path(path).read_text(encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fact_guard")
    sub = parser.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("check", help="verify tailored text against a source (offline)")
    c.add_argument("source")
    c.add_argument("tailored")
    c.add_argument("--scrub", action="store_true", help="print a scrubbed version")

    t = sub.add_parser("tailor", help="generate with Claude, then verify")
    t.add_argument("source")
    t.add_argument("job")

    args = parser.parse_args(argv)

    if args.cmd == "check":
        source, tailored = _read(args.source), _read(args.tailored)
        result = check(source, tailored)
        print(result.summary())
        if args.scrub and not result.ok:
            print("\n--- scrubbed ---\n")
            print(scrub(source, tailored))
        return 0 if result.ok else 1

    if args.cmd == "tailor":
        from . import tailor as run_tailor

        result = run_tailor(_read(args.source), _read(args.job))
        print(result.guard.summary(), file=sys.stderr)
        print(result.text)
        return 0 if result.ok else 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
