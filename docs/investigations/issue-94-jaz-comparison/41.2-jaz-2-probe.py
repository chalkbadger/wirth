#!/usr/bin/env python3
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        raise SystemExit("usage: script.py /absolute/path/to/wirth")
    source = Path(sys.argv[1])
    if not (source / "wirth" / "__main__.py").is_file():
        raise SystemExit("Wirth CLI missing from the supplied source tree")

    first = "- [I get a receipt.](#receipt-i-get-a-receipt)"
    second = "- [b c](#a-b-c)"
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "contracts").mkdir()
        for claim_id in ("receipt", "a"):
            folder = root / "tests" / claim_id
            folder.mkdir(parents=True)
            (folder / "check.py").write_text(
                "def test_observation():\n    pass\n", encoding="utf-8"
            )

        (root / "contracts" / "one.md").write_text(
            f"# Delivery\n\n{first}\n{second}\n\n"
            "## [receipt] I get a receipt.\n"
            "Issue: https://github.com/example/store/issues/1\n"
            "Tests: [tests/receipt/](../tests/receipt/)\n\n"
            "### A b c\n\n"
            "- I see a receipt. `check.py::test_observation`\n\n"
            "## [a] b c\n"
            "Issue: https://github.com/example/store/issues/2\n"
            "Tests: [tests/a/](../tests/a/)\n\n"
            "- I see a result. `check.py::test_observation`\n",
            encoding="utf-8",
        )

        command = [sys.executable, "-B", "-m", "wirth", "validate"]
        env = dict(os.environ, PYTHONPATH=str(source))
        env.pop("PYTHONHOME", None)
        print("command (argv):", repr(command), flush=True)
        result = subprocess.run(
            command, cwd=root, env=env, capture_output=True, text=True, timeout=10
        )
        print("exit status:", result.returncode)
        print("stdout:", repr(result.stdout))
        print("stderr:", repr(result.stderr))

    expected = (
        "contracts/one.md:4: contents list does not match the claims; the list should be:\n"
        f"{first}\n"
        "- [b c](#a-b-c-1)\n"
    )
    return 0 if (result.returncode, result.stdout, result.stderr) == (1, "", expected) else 1


if __name__ == "__main__":
    raise SystemExit(main())
