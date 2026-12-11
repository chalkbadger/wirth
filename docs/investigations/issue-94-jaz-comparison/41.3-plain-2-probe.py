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

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / 'contracts').mkdir()
        for claim in ('saved', 'later'):
            folder = root / 'tests' / claim
            folder.mkdir(parents=True)
            (folder / 'check.py').write_text('def test_result():\n    pass\n', encoding='utf-8')
        (root / 'contracts/one.md').write_text(
            '# Local contract\n'
            '## [saved] I can read my saved settings.\n'
            'Issue: https://github.com/example/project/issues/1\n'
            'Tests: [tests/saved/](../tests/saved/)\n'
            '### Current session\n'
            '- I read my saved settings. `check.py::test_result`\n'
            '### Next session\n'
            '## [later] I can open the summary.\n'
            'Issue: https://github.com/example/project/issues/2\n'
            'Tests: [tests/later/](../tests/later/)\n'
            '- I open the summary. `check.py::test_result`\n',
            encoding='utf-8',
        )
        command = [sys.executable, '-B', '-s', '-m', 'wirth', 'validate']
        env = dict(os.environ, PYTHONPATH=str(source))
        print('Validator command', repr(command), flush=True)
        result = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True)
        print('Exit status', result.returncode)
        print('Stdout', repr(result.stdout))
        print('Stderr', repr(result.stderr))
        expected = 'contracts/one.md:7: group must have at least one evidence item'
        return 0 if result.returncode > 0 and not result.stdout and result.stderr.splitlines() == [expected] else 1


if __name__ == '__main__':
    sys.exit(main())
