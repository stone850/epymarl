"""Aggregate scalar result files.

This placeholder keeps result aggregation separate from learner code. The
schema will be finalized with docs/EXPERIMENT_PROTOCOL.md.
"""

from __future__ import annotations

import argparse


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Aggregate experiment outputs.")
    parser.add_argument("paths", nargs="+", help="Result directories or files.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    for path in args.paths:
        print(f"queued: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
