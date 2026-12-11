#!/usr/bin/env python3
import argparse
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    source = parser.parse_args().source
    if not source.is_absolute() or not (source / 'wirth' / '__main__.py').is_file():
        parser.error('source must be an absolute path to a Wirth source tree')

    with TemporaryDirectory() as directory:
        root = Path(directory)
        contracts = root / 'contracts'
        contracts.mkdir()
        tests = root / 'tests' / 'grouping'
        tests.mkdir(parents=True)
        (tests / 'check.py').write_text('def test_observation():\n    pass\n', encoding='utf-8')
        (contracts / 'one.md').write_text(
            '# Local contract\n'
            '\n'
            '## [grouping] I see the recorded results.\n'
            'Issue: https://github.com/example/project/issues/1\n'
            'Tests: [tests/grouping/](../tests/grouping/)\n'
            '### Checks  for `a b`\n'
            '- I see the first result. `check.py::test_observation`\n'
            '### Checks for `a b`\n'
            '- I see the second result. `check.py::test_observation`\n',
            encoding='utf-8',
        )
        command = [sys.executable, '-B', '-s', '-m', 'wirth', 'validate']
        env = dict(os.environ, PYTHONPATH=str(source))
        print('Command:', command, 'cwd=', str(root), 'PYTHONPATH=', str(source), flush=True)
        result = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True, timeout=10)
        print('Exit status:', result.returncode)
        print('stdout:', repr(result.stdout))
        print('stderr:', repr(result.stderr))
        lines = result.stderr.splitlines()
        if (result.returncode > 0 and not result.stdout and len(lines) == 1
                and lines[0].startswith('contracts/one.md:8: duplicate group name ')):
            return 0
        print('Expected a duplicate group name error at the second heading on line 8.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
