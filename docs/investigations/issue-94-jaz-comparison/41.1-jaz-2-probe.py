#!/usr/bin/env python3
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        raise SystemExit("Usage: python SCRIPT /absolute/path/to/wirth")
    source = Path(sys.argv[1]).resolve()
    if not (source / "wirth" / "__main__.py").is_file():
        raise SystemExit("The supplied path must contain wirth/__main__.py")

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "contracts").mkdir()
        tests = root / "tests" / "group_names"
        tests.mkdir(parents=True)
        (tests / "check.py").write_text(
            "def test_first():\n    pass\n\n"
            "def test_second():\n    pass\n",
            encoding="utf-8",
        )
        (root / "contracts" / "one.md").write_text(
            "# Group names\n"
            "\n"
            "## [group_names] I see the results grouped by topic.\n"
            "Issue: https://github.com/chalkbadger/wirth/issues/39\n"
            "Tests: [tests/group_names/](../tests/group_names/)\n"
            "### Saved  cases `a b`\n"
            "- I see the first result. `check.py::test_first`\n"
            "### Saved cases ` a b `\n"
            "- I see the second result. `check.py::test_second`\n",
            encoding="utf-8",
        )
        env = dict(os.environ, PYTHONPATH=str(source))
        command = [sys.executable, "-B", "-S", "-m", "wirth", "validate"]
        print("Command:", command, flush=True)
        result = subprocess.run(
            command, cwd=root, env=env, capture_output=True, text=True, timeout=10
        )
        print("Exit status:", result.returncode)
        print("Stdout:", repr(result.stdout))
        print("Stderr:", repr(result.stderr))
        diagnostics = result.stderr.splitlines()
        matches = (
            result.returncode == 1
            and result.stdout == ""
            and len(diagnostics) == 1
            and diagnostics[0].startswith("contracts/one.md:8: duplicate group name ")
        )
        return 0 if matches else 1


if __name__ == "__main__":
    raise SystemExit(main())
