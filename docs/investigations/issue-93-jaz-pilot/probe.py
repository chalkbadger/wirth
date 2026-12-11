#!/usr/bin/env python3
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile


ISSUE = "Issue: https://github.com/chalkbadger/wirth/issues/6\n"
ITEM = "- An observation `check.py::test_observation`\n"
DEFINITION = "def test_observation():\n    pass\n"


def claim(identifier, title):
    folder = f"tests/{identifier}/"
    return f"## [{identifier}] {title}\n{ISSUE}Tests: [{folder}](../{folder})\n"


def run_case(label, source, trailing_evidence):
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory).resolve()
        (root / "contracts").mkdir()
        for identifier in ("first", "second"):
            folder = root / "tests" / identifier
            folder.mkdir(parents=True)
            (folder / "check.py").write_text(DEFINITION, encoding="utf-8")

        contract = (
            "# Local contract\n\n"
            + claim("first", "A promise")
            + "### Observations\n"
            + ITEM
            + "### Follow-up\n"
            + trailing_evidence
            + claim("second", "Another promise")
            + "### Observations\n"
            + ITEM
        )
        (root / "contracts" / "one.md").write_text(contract, encoding="utf-8")

        command = [sys.executable, "-B", "-m", "wirth", "validate"]
        environment = os.environ.copy()
        environment["PYTHONPATH"] = str(source)
        environment["GIT_CEILING_DIRECTORIES"] = str(root.parent)
        print(label, flush=True)
        print(f"cwd = {str(root)!r}", flush=True)
        print(f"PYTHONPATH = {str(source)!r}", flush=True)
        print(f"command = {command!r}", flush=True)
        result = subprocess.run(
            command, cwd=root, env=environment, capture_output=True, text=True
        )
        print(f"exit status = {result.returncode}")
        print(f"stdout = {result.stdout!r}")
        print(f"stderr = {result.stderr!r}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source_tree", type=Path)
    args = parser.parse_args()
    source = args.source_tree.resolve()
    if not (source / "wirth" / "__main__.py").is_file():
        parser.error("source_tree must contain wirth/__main__.py")

    run_case("empty final group before the next claim", source, "")
    run_case("control with evidence in the final group", source, ITEM)


if __name__ == "__main__":
    main()
