#!/usr/bin/env python3
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        raise SystemExit("Usage: python3 SCRIPT /absolute/path/to/wirth")
    source = Path(sys.argv[1]).resolve()
    if not (source / "wirth" / "__main__.py").is_file():
        raise SystemExit("The source tree must contain wirth/__main__.py")

    contract = (
        "# Delivery contract\n"
        "\n"
        "## [receipt] I receive a receipt for each completed order.\n"
        "Issue: https://github.com/example/store/issues/1\n"
        "Tests: [tests/receipt/](../tests/receipt/)\n"
        "### Initial payment\n"
        "- I pay on my first attempt and receive one receipt. `check.py::test_initial`\n"
        "### Retried payment\n"
    )

    with tempfile.TemporaryDirectory(prefix="wirth-groups-") as directory:
        root = Path(directory)
        contracts = root / "contracts"
        contracts.mkdir()
        (contracts / "one.md").write_text(contract, encoding="utf-8")
        tests = root / "tests" / "receipt"
        tests.mkdir(parents=True)
        (tests / "check.py").write_text(
            "def test_initial():\n    pass\n\n"
            "def test_retry():\n    pass\n",
            encoding="utf-8",
        )

        command = [sys.executable, "-B", "-m", "wirth", "validate"]
        env = dict(os.environ, PYTHONPATH=str(source))
        print(f"Command: {command!r}", flush=True)
        result = subprocess.run(
            command, cwd=root, env=env, capture_output=True, text=True, timeout=10
        )
        print(f"Exit status: {result.returncode}")
        print(f"Stdout: {result.stdout!r}")
        print(f"Stderr: {result.stderr!r}")
        expected = "contracts/one.md:8: group must have at least one evidence item"
        return 0 if (
            result.returncode > 0
            and not result.stdout
            and result.stderr.splitlines() == [expected]
        ) else 1


if __name__ == "__main__":
    raise SystemExit(main())
