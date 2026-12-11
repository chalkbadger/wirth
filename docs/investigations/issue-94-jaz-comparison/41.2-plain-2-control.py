#!/usr/bin/env python3
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        raise SystemExit('Usage: control.py /absolute/path/to/wirth')
    source = Path(sys.argv[1])
    if not (source / 'wirth' / '__main__.py').is_file():
        raise SystemExit('Expected a Wirth source tree')

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        contracts = root / 'contracts'
        contracts.mkdir()
        document = ['# Anchor collision', '', '- [b c](#a-b-c)', '- [c](#a-b-c-1)', '']
        for claim_id, sentence in [('a', 'b c'), ('a-b', 'c')]:
            folder = root / 'tests' / claim_id
            folder.mkdir(parents=True)
            (folder / 'check.py').write_text('def test_observation():\n    pass\n', encoding='utf-8')
            document.extend([
                f'## [{claim_id}] {sentence}',
                'Issue: https://github.com/example/project/issues/1',
                f'Tests: [tests/{claim_id}/](../tests/{claim_id}/)',
                '- An observation `check.py::test_observation`',
                '',
            ])
        (contracts / 'one.md').write_text('\n'.join(document), encoding='utf-8')
        command = [sys.executable, '-B', '-m', 'wirth', 'validate']
        env = dict(os.environ, PYTHONPATH=str(source))
        result = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True, timeout=10)
        print(json.dumps({'command': command, 'exit_status': result.returncode,
                          'stdout': result.stdout, 'stderr': result.stderr}, indent=2))

    success = 'contract structure valid; checks were not run and evidence adequacy was not assessed'
    return 0 if result.returncode == 0 and result.stdout.splitlines() == [success] and not result.stderr else 1


if __name__ == '__main__':
    sys.exit(main())
