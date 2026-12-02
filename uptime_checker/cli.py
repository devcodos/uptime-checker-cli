"""Command-line interface for uptime-checker."""

import argparse
import json
import sys
from pathlib import Path

from .checks import run_target


def read_targets_file(path: str) -> list[str]:
    lines = Path(path).read_text().splitlines()
    return [
        line.strip()
        for line in lines
        if line.strip() and not line.strip().startswith("#")
    ]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="uptime-checker",
        description="Check URLs and TCP ports and report their status.",
        epilog="Exit codes: 0 all up, 1 something down, 2 bad input.",
    )
    parser.add_argument(
        "targets", nargs="*", help="http://..., https://... or tcp:HOST:PORT"
    )
    parser.add_argument(
        "-f", "--file", help="read targets from a file, one per line (# for comments)"
    )
    parser.add_argument(
        "-t", "--timeout", type=float, default=5.0, help="seconds per check (default 5)"
    )
    parser.add_argument("--json", action="store_true", help="print results as JSON")
    return parser


def print_table(results) -> None:
    width = max(len(r.target) for r in results)
    for r in results:
        status = "UP  " if r.ok else "DOWN"
        print(f"{status}  {r.target:<{width}}  {r.detail}  ({r.seconds:.2f}s)")


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)

    targets = list(args.targets)
    if args.file:
        try:
            targets += read_targets_file(args.file)
        except OSError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2
    if not targets:
        print("Error: give at least one target or --file", file=sys.stderr)
        return 2
    if args.timeout <= 0:
        print("Error: timeout must be greater than 0", file=sys.stderr)
        return 2

    results = []
    try:
        for target in targets:
            results.append(run_target(target, args.timeout))
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps([r.to_dict() for r in results], indent=2))
    else:
        print_table(results)

    return 0 if all(r.ok for r in results) else 1
