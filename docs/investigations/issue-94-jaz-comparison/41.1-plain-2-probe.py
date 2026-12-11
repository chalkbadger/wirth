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
    if not source.is_absolute() or not (source / 'wirth/__main__.py').is_file():
        parser.error('source must be an absolute path to a Wirth source tree')

    with tempfile.TemporaryDirectory(prefix='wirth-group-probe-') as directory:
        root = Path(directory)
        (root / 'contracts').mkdir()
        tests = root / 'tests/receipts'
        tests.mkdir(parents=True)
        (tests / 'check.py').write_text('def test_receipt():\n    pass\n', encoding='utf-8')
        (root / 'contracts/one.md').write_text(
            '# Receipts\n'
            '\n'
            '## [receipts] I receive a receipt.\n'
            'Issue: https://github.com/example/store/issues/1\n'
            'Tests: [tests/receipts/](../tests/receipts/)\n'
            '### Receipt  format `a b`\n'
            '- I see the receipt. `check.py::test_receipt`\n'
            '### Receipt format ` a b `\n'
            '- I see the receipt format. `check.py::test_receipt`\n',
            encoding='utf-8',
        )
        command = [sys.executable, '-B', '-s', '-m', 'wirth', 'validate']
        env = dict(os.environ, PYTHONPATH=str(source))
        print('command', repr(command), flush=True)
        result = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True)
        print('exit status', result.returncode)
        print('stdout', repr(result.stdout))
        print('stderr', repr(result.stderr))

    diagnostics = result.stderr.splitlines()
    return 0 if (
        result.returncode == 1
        and result.stdout == ''
        and len(diagnostics) == 1
        and diagnostics[0].startswith('contracts/one.md:8: duplicate group name')
    ) else 1


if __name__ == '__main__':
    raise SystemExit(main())
