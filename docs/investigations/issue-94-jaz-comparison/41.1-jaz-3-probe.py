#!/usr/bin/env python3
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        print("Usage: python3 SCRIPT /absolute/path/to/wirth", file=sys.stderr)
        return 2
    source = Path(sys.argv[1]).resolve()
    if not (source / "wirth" / "__main__.py").is_file():
        print("The source path must contain wirth/__main__.py.", file=sys.stderr)
        return 2

    command = [sys.executable, "-B", "-m", "wirth", "validate"]
    env = dict(os.environ, PYTHONPATH=str(source))
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        contracts = root / "contracts"
        contracts.mkdir()
        tests = root / "tests" / "grouped"
        tests.mkdir(parents=True)
        (tests / "check.py").write_text(
            "def test_first():\n    pass\n\ndef test_second():\n    pass\n",
            encoding="utf-8",
        )
        (contracts / "one.md").write_text(
            "# Local contract\n"
            "\n"
            "## [grouped] I see the results by topic.\n"
            "Issue: https://github.com/example/project/issues/1\n"
            "Tests: [tests/grouped/](../tests/grouped/)\n"
            "### Run checks `a  b`\n"
            "- I see the first result. `check.py::test_first`\n"
            "### Run  checks `a  b`\n"
            "- I see the second result. `check.py::test_second`\n",
            encoding="utf-8",
        )
        print("Command:", repr(command), flush=True)
        result = subprocess.run(
            command, cwd=root, env=env, capture_output=True, text=True, timeout=10
        )
        print("Exit status:", result.returncode)
        print("Stdout:", repr(result.stdout))
        print("Stderr:", repr(result.stderr))

    diagnostics = result.stderr.splitlines()
    matched = (
        result.returncode == 1
        and result.stdout == ""
        and len(diagnostics) == 1
        and diagnostics[0].startswith("contracts/one.md:8: ")
        and "duplicate group name" in diagnostics[0].lower()
    )
    if not matched:
        print("Expected a duplicate group name diagnostic at contracts/one.md:8.", file=sys.stderr)
    return 0 if matched else 1


if __name__ == "__main__":
    raise SystemExit(main())
