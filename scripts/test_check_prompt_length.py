#!/usr/bin/env python3
"""Regression checks for check_prompt_length.py."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path


SCRIPT = Path(__file__).with_name("check_prompt_length.py")


def run_case(text: str, *args: str) -> subprocess.CompletedProcess[str]:
    with tempfile.TemporaryDirectory() as temp_dir:
        prompt_path = Path(temp_dir) / "prompt.txt"
        prompt_path.write_text(text, encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(prompt_path), *args],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )


def main() -> None:
    exact = run_case("中" * 1500)
    assert exact.returncode == 0, exact.stdout + exact.stderr
    assert "1500/1500" in exact.stdout and "OK" in exact.stdout, exact.stdout

    over = run_case("a" * 1501)
    assert over.returncode == 1, over.stdout + over.stderr
    assert "OVER_LIMIT by 1" in over.stdout, over.stdout

    short = run_case("真实UGC", "--target-min", "20")
    assert short.returncode == 0, short.stdout + short.stderr
    assert "BELOW_TARGET" in short.stdout, short.stdout

    print("All prompt-length regression checks passed.")


if __name__ == "__main__":
    main()
