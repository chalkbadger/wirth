#!/usr/bin/env python3
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

EXPECTED_LIST = [
    "- [b c](#a-b-c)",
    "- [c](#a-b-c-1)",
]
VALID_LIST = False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    source = parser.parse_args().source
    if not source.is_absolute() or not (source / "wirth" / "__main__.py").is_file():
        parser.error("provide an absolute Wirth source tree path")

    with tempfile.TemporaryDirectory(prefix="wirth-anchors-") as directory:
        root = Path(directory)
        contracts = root / "contracts"
        contracts.mkdir()
        contents = EXPECTED_LIST if VALID_LIST else [EXPECTED_LIST[0], "- [c](#a-b-c)"]
        lines = ["# Probe", "", *contents, ""]
        for identifier, sentence in [("a", "b c"), ("a-b", "c")]:
            tests = root / "tests" / identifier
            tests.mkdir(parents=True)
            (tests / "check.py").write_text("def test_observation():\n    pass\n", encoding="utf-8")
            label = f"tests/{identifier}/"
            lines.extend([
                f"## [{identifier}] {sentence}",
                "Issue: https://github.com/chalkbadger/wirth/issues/38",
                f"Tests: [{label}](../{label})",
                "- An observation `check.py::test_observation`",
                "",
            ])
        (contracts / "one.md").write_text("\n".join(lines), encoding="utf-8")

        command = [sys.executable, "-B", "-m", "wirth", "validate"]
        env = dict(os.environ, PYTHONPATH=str(source))
        print("Command:", repr(command), flush=True)
        result = subprocess.run(
            command, cwd=root, env=env, capture_output=True, text=True, timeout=10
        )
        print("Exit status:", result.returncode)
        print("Stdout:", repr(result.stdout))
        print("Stderr:", repr(result.stderr))

    if VALID_LIST:
        return 0 if result.returncode == 0 and result.stderr == "" else 1

    expected_stderr = [
        "contracts/one.md:4: contents list does not match the claims; the list should be:",
        *EXPECTED_LIST,
    ]
    return 0 if (
        result.returncode == 1
        and result.stdout == ""
        and result.stderr.splitlines() == expected_stderr
    ) else 1


if __name__ == "__main__":
    sys.exit(main())
