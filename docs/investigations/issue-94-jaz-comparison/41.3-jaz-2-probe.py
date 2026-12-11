import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        raise SystemExit("Usage: python3 SCRIPT /absolute/path/to/wirth")

    source = Path(sys.argv[1]).resolve()
    command = [sys.executable, "-B", "-m", "wirth", "validate"]
    environment = dict(os.environ, PYTHONPATH=str(source))
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        contracts = root / "contracts"
        contracts.mkdir()
        tests = root / "tests" / "receipts"
        tests.mkdir(parents=True)
        (tests / "check.py").write_text(
            "def test_checkout():\n    pass\n\n"
            "def test_retry():\n    pass\n",
            encoding="utf-8",
        )
        (contracts / "claims.md").write_text(
            "# Receipts\n"
            "\n"
            "## [receipts] I receive one receipt per order.\n"
            "Issue: https://github.com/example/store/issues/1\n"
            "Tests: [tests/receipts/](../tests/receipts/)\n"
            "### Checkout\n"
            "- I complete checkout and receive one receipt. `check.py::test_checkout`\n"
            "### Retry\n",
            encoding="utf-8",
        )
        result = subprocess.run(
            command, cwd=root, env=environment, capture_output=True,
            text=True, timeout=10,
        )

    print("Validator command:", command)
    print("Validator exit status:", result.returncode)
    print("Validator stdout:", repr(result.stdout))
    print("Validator stderr:", repr(result.stderr))
    return 0 if (result.returncode == 1
                 and result.stdout == ''
                 and result.stderr.splitlines() == [
                     'contracts/claims.md:8: group must have at least one evidence item'
                 ]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
