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
        parser.error('provide an absolute path to the Wirth source tree')

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / 'contracts').mkdir()
        lines = ['# Probe', '', '- [b c](#a-b-c)', '- [c](#a-b-c)', '']
        for claim_id, sentence in [('a', 'b c'), ('a-b', 'c')]:
            folder = f'tests/{claim_id}/'
            (root / folder).mkdir(parents=True)
            (root / folder / 'check.py').write_text('def test_result():\n    pass\n', encoding='utf-8')
            lines.extend([
                f'## [{claim_id}] {sentence}',
                'Issue: https://github.com/example/project/issues/1',
                f'Tests: [{folder}](../{folder})',
                '- I see the result. `check.py::test_result`',
                '',
            ])
        (root / 'contracts/claims.md').write_text('\n'.join(lines), encoding='utf-8')
        command = [sys.executable, '-B', '-m', 'wirth', 'validate']
        env = dict(os.environ, PYTHONPATH=str(source))
        result = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True, timeout=10)
        print('Command:', command)
        print('Exit status:', result.returncode)
        print('Stdout:', repr(result.stdout))
        print('Stderr:', repr(result.stderr))
        expected = [
            'contracts/claims.md:4: contents list does not match the claims; the list should be:',
            '- [b c](#a-b-c)',
            '- [c](#a-b-c-1)',
        ]
        return 0 if result.returncode == 1 and result.stdout == '' and result.stderr.splitlines() == expected else 1


if __name__ == '__main__':
    sys.exit(main())
