"""Launch a command template over a declared seed list.

This script is a platform placeholder. It prints the resolved commands without
executing them unless --dry-run is removed in a future implementation.
"""

from __future__ import annotations

import argparse


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare seeded experiment commands.")
    parser.add_argument("--command", required=True, help="Command template containing {seed}.")
    parser.add_argument("--seeds", nargs="+", type=int, required=True, help="Seed list.")
    parser.add_argument("--dry-run", action="store_true", default=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    for seed in args.seeds:
        print(args.command.format(seed=seed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
