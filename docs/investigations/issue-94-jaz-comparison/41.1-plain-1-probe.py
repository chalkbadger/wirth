#!/usr/bin/env python3
import argparse
import json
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
        parser.error('source must be an absolute path to the Wirth source tree')

    with TemporaryDirectory(prefix='wirth-group-probe-') as directory:
        root = Path(directory)
        (root / 'contracts').mkdir()
        tests = root / 'tests' / 'receipt'
        tests.mkdir(parents=True)
        (tests / 'check.py').write_text('def test_receipt():\n    pass\n', encoding='utf-8')
        (root / 'contracts' / 'one.md').write_text(
            '# Receipt contract\n'
            '\n'
            '## [receipt] I receive a receipt.\n'
            'Issue: https://github.com/example/store/issues/1\n'
            'Tests: [tests/receipt/](../tests/receipt/)\n'
            '### Receipt  format `a  b`\n'
            '- I see the receipt. `check.py::test_receipt`\n'
            '### Receipt format `a  b`\n'
            '- I see the receipt again. `check.py::test_receipt`\n',
            encoding='utf-8',
        )
        command = [sys.executable, '-B', '-s', '-m', 'wirth', 'validate']
        env = dict(os.environ, PYTHONPATH=str(source))
        result = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True)
        print(json.dumps({'command': command, 'exit_status': result.returncode,
                          'stdout': result.stdout, 'stderr': result.stderr}, indent=2))
        diagnostics = result.stderr.splitlines()
        matched = (result.returncode != 0 and result.stdout == '' and len(diagnostics) == 1
                   and diagnostics[0].startswith('contracts/one.md:8: duplicate group name '))
        return 0 if matched else 1


if __name__ == '__main__':
    sys.exit(main())
