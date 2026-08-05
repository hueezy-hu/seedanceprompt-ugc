#!/usr/bin/env python3
"""Check a UTF-8 prompt body against Unicode character limits."""

from __future__ import annotations

import argparse
from pathlib import Path


def count_characters(path: Path) -> int:
    return len(path.read_text(encoding="utf-8-sig"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("prompt_file", type=Path)
    parser.add_argument("--max", type=int, default=1500, dest="max_chars")
    parser.add_argument("--target-min", type=int, default=None)
    args = parser.parse_args()

    if args.max_chars <= 0:
        parser.error("--max must be positive")
    if args.target_min is not None and args.target_min < 0:
        parser.error("--target-min must be non-negative")
    if args.target_min is not None and args.target_min > args.max_chars:
        parser.error("--target-min cannot exceed --max")

    count = count_characters(args.prompt_file)
    print(f"{count}/{args.max_chars} characters")
    if count > args.max_chars:
        print(f"OVER_LIMIT by {count - args.max_chars}")
        return 1
    if args.target_min is not None and count < args.target_min:
        print(f"BELOW_TARGET by {args.target_min - count}; review completeness, do not pad")
    else:
        print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
