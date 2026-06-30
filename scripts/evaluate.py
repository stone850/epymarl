"""Evaluation entry placeholder.

The platform evaluation implementation will call EPyMARL runners through stable
extension points. This file intentionally does not change runner behavior yet.
"""

from __future__ import annotations

import argparse


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate a trained checkpoint.")
    parser.add_argument("--config", required=True)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--episodes", type=int, default=32)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    raise SystemExit(
        "Evaluation CLI is a placeholder. "
        f"Requested config={args.config}, checkpoint={args.checkpoint}, episodes={args.episodes}."
    )


if __name__ == "__main__":
    main()
