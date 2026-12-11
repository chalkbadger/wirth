#!/usr/bin/env python3
from pathlib import Path
import subprocess
import sys
import tempfile

if len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
    raise SystemExit("usage: script.py /absolute/path/to/wirth")

source = Path(sys.argv[1]).resolve()
if not (source / "wirth" / "__main__.py").is_file():
    raise SystemExit("Wirth CLI is missing from the supplied source tree")

launcher = (
    "import runpy, sys; "
    "sys.path.insert(0, sys.argv.pop(1)); "
    "runpy.run_module('wirth', run_name='__main__', alter_sys=True)"
)
command = [sys.executable, "-I", "-B", "-S", "-c", launcher, str(source), "validate"]

with tempfile.TemporaryDirectory(prefix="wirth-groups-") as temporary:
    root = Path(temporary)
    (root / "contracts").mkdir()
    (root / "tests" / "groups").mkdir(parents=True)
    (root / "tests" / "groups" / "check.py").write_text(
        "def test_observation():\n    pass\n", encoding="utf-8"
    )
    (root / "contracts" / "one.md").write_text(
        "# Local contract\n"
        "\n"
        "## [groups] I see grouped observations.\n"
        "Issue: https://github.com/chalkbadger/wirth/issues/39\n"
        "Tests: [tests/groups/](../tests/groups/)\n"
        "### Saved  results for ` x y `\n"
        "- I see the first result. `check.py::test_observation`\n"
        "### Saved results for `x y`\n"
        "- I see the second result. `check.py::test_observation`\n",
        encoding="utf-8",
    )
    print("command:", command, flush=True)
    print("cwd:", root, flush=True)
    result = subprocess.run(command, cwd=root, text=True, capture_output=True, timeout=10)
    print("exit status:", result.returncode)
    print("stdout:", repr(result.stdout))
    print("stderr:", repr(result.stderr))

diagnostics = result.stderr.splitlines()
if (
    result.returncode <= 0
    or result.stdout
    or len(diagnostics) != 1
    or not diagnostics[0].startswith("contracts/one.md:8: duplicate group name ")
):
    raise SystemExit("expected a duplicate group name diagnostic at the second heading")
