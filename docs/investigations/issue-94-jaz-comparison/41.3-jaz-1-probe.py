#!/usr/bin/env python3
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        raise SystemExit("usage: python3 script.py /absolute/path/to/wirth")
    source = Path(sys.argv[1])
    if not (source / "wirth" / "__main__.py").is_file():
        raise SystemExit("the supplied tree must contain wirth/__main__.py")

    lines = [
        "# Delivery",
        "",
        "## [receipts] I receive a receipt after placing an order.",
        "Issue: https://github.com/example/store/issues/1",
        "Tests: [tests/receipts/](../tests/receipts/)",
        "### First order",
        "- I place an order and receive one receipt. `check.py::test_first`",
        "### Second order",
        '- I place a second order and receive one receipt.',
    ]
    with tempfile.TemporaryDirectory(prefix="wirth-groups-") as directory:
        root = Path(directory)
        (root / "contracts").mkdir()
        tests = root / "tests" / "receipts"
        tests.mkdir(parents=True)
        (tests / "check.py").write_text(
            "def test_first():\n    pass\n\ndef test_second():\n    pass\n",
            encoding="utf-8",
        )
        (root / "contracts" / "one.md").write_text(
            "\n".join(lines) + "\n", encoding="utf-8"
        )
        env = dict(os.environ, PYTHONPATH=str(source))
        command = [sys.executable, "-B", "-s", "-m", "wirth", "validate"]
        print("command argv:", repr(command), flush=True)
        result = subprocess.run(
            command, cwd=root, env=env, text=True, capture_output=True, timeout=10
        )
        print("exit status:", result.returncode)
        print("stdout:", repr(result.stdout))
        print("stderr:", repr(result.stderr))
        expected = (result.returncode == 1 and not result.stdout and any(line.startswith("contracts/one.md:8:") and "group must have at least one evidence item" in line for line in result.stderr.splitlines()))
        if not expected:
            print('expected an empty-group diagnostic at line 8, the Second order heading', file=sys.stderr)
        return 0 if expected else 1


if __name__ == "__main__":
    raise SystemExit(main())
