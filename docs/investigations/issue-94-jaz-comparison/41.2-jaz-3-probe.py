import argparse
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    source = args.source
    if not source.is_absolute() or not (source / "wirth" / "__main__.py").is_file():
        parser.error("source must be an absolute Wirth source tree path")

    expected_rows = [
        "- [b c](#a-b-c)",
        "- [c](#a-b-c-1)",
    ]
    rows = expected_rows.copy()
    rows[1] = "- [c](#a-b-c)"
    with TemporaryDirectory(prefix="wirth-anchors-") as directory:
        root = Path(directory)
        (root / "contracts").mkdir()
        lines = ["# Probe", "", *rows, ""]
        for claim_id, claim in (("a", "b c"), ("a-b", "c")):
            folder = f"tests/{claim_id}/"
            (root / folder).mkdir(parents=True)
            (root / folder / "check.py").write_text(
                "def test_observation():\n    pass\n", encoding="utf-8"
            )
            lines.extend([
                f"## [{claim_id}] {claim}",
                "Issue: https://github.com/chalkbadger/wirth/issues/38",
                f"Tests: [{folder}](../{folder})",
                "",
                "- I see the result. `check.py::test_observation`",
                "",
            ])
        (root / "contracts" / "one.md").write_text("\n".join(lines), encoding="utf-8")

        command = [sys.executable, "-B", "-m", "wirth", "validate"]
        env = dict(os.environ, PYTHONPATH=str(source), PYTHONNOUSERSITE="1")
        print("Command:", repr(command), flush=True)
        print("Working directory:", root, flush=True)
        print("PYTHONPATH:", source, flush=True)
        result = subprocess.run(
            command, cwd=root, env=env, capture_output=True, text=True, timeout=10
        )
        print("Exit status:", result.returncode)
        print("Stdout:", repr(result.stdout))
        print("Stderr:", repr(result.stderr))

    expected_stderr = [
        "contracts/one.md:4: contents list does not match the claims; the list should be:",
        *expected_rows,
    ]
    matches = (
        result.returncode == 1
        and result.stdout == ""
        and result.stderr.splitlines() == expected_stderr
    )
    if not matches:
        print("Validator result differed from the requirement.", file=sys.stderr)
    return 0 if matches else 1


if __name__ == "__main__":
    sys.exit(main())
