#!/usr/bin/env python3
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    source = parser.parse_args().source
    if not source.is_absolute() or not (source / 'wirth' / '__main__.py').is_file():
        parser.error('source must be an absolute path to the Wirth source tree')

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / 'contracts').mkdir()
        tests = root / 'tests' / 'delivery'
        tests.mkdir(parents=True)
        (tests / 'check.py').write_text('def test_delivery():\n    pass\n', encoding='utf-8')
        (root / 'contracts' / 'one.md').write_text(
            '# Delivery contract\n'
            '\n'
            '## [delivery] I receive a receipt.\n'
            'Issue: https://github.com/example/store/issues/1\n'
            'Tests: [tests/delivery/](../tests/delivery/)\n'
            '### First order\n'
            '- I receive a receipt for my first order. `check.py::test_delivery`\n'
            '### Retry\n'
            '- I receive a receipt after retrying.\n',
            encoding='utf-8',
        )
        command = [sys.executable, '-B', '-S', '-m', 'wirth', 'validate']
        env = dict(os.environ, PYTHONPATH=str(source))
        print('Validator command:', command, flush=True)
        result = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True, timeout=10)
        print('Exit status:', result.returncode)
        print('Stdout:', repr(result.stdout))
        print('Stderr:', repr(result.stderr))

    expected = 'contracts/one.md:8: group must have at least one evidence item'
    if result.returncode != 0 and not result.stdout and expected in result.stderr.splitlines():
        return 0
    print('Expected an empty-group diagnostic at the Retry heading on line 8.', file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main())
