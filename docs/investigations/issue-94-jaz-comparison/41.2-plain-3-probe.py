#!/usr/bin/env python3
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        raise SystemExit('usage: probe.py /absolute/path/to/wirth')
    source = Path(sys.argv[1])
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        (root / 'contracts').mkdir()
        folder = root / 'tests/a'
        folder.mkdir(parents=True)
        (folder / 'check.py').write_text('def test_result():\n    pass\n', encoding='utf-8')
        (root / 'contracts/claims.md').write_text(
            '# A B C\n\n'
            '- [B C](#a-b-c)  \n\n'
            '## [a] B C\n'
            'Issue: https://github.com/example/project/issues/1\n'
            'Tests: [tests/a/](../tests/a/)\n'
            '\n- I see the result. `check.py::test_result`\n',
            encoding='utf-8',
        )
        command = [sys.executable, '-B', '-m', 'wirth', 'validate']
        env = dict(os.environ, PYTHONPATH=str(source))
        result = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True, timeout=10)
        print('command:', command)
        print('exit status:', result.returncode)
        print('stdout:', repr(result.stdout))
        print('stderr:', repr(result.stderr))
    expected = (
        'contracts/claims.md:3: contents list does not match the claims; the list should be:\n'
        '- [B C](#a-b-c-1)\n'
    )
    return 0 if result.returncode == 1 and result.stdout == '' and expected in result.stderr else 1


if __name__ == '__main__':
    sys.exit(main())
