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
        parser.error('provide an absolute Wirth source tree path')

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / 'contracts').mkdir()
        tests = root / 'tests' / 'delivery'
        tests.mkdir(parents=True)
        (tests / 'check.py').write_text('def test_delivery():\n    pass\n\ndef test_receipt():\n    pass\n', encoding='utf-8')
        (root / 'contracts' / 'one.md').write_text(
            '# Delivery\n\n'
            '## [delivery] I receive my order and receipt.\n'
            'Issue: https://github.com/example/store/issues/1\n'
            'Tests: [tests/delivery/](../tests/delivery/)\n'
            '### Orders\n'
            '- I receive my order. `check.py::test_delivery`\n'
            '### Receipts\n'
            '- I receive my receipt. `check.py::test_receipt`\n', encoding='utf-8')
        command = [sys.executable, '-B', '-m', 'wirth', 'validate']
        env = dict(os.environ, PYTHONPATH=str(source))
        print('Validator command:', command, flush=True)
        result = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True)
        print('Exit status:', result.returncode)
        print('Stdout:', repr(result.stdout))
        print('Stderr:', repr(result.stderr))
        return 0 if result.returncode == 0 and result.stderr == '' else 1


if __name__ == '__main__':
    sys.exit(main())
