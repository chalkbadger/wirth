import ast
import json
import os
from pathlib import Path
import signal
import subprocess
import tempfile


ROOT = Path('/private/tmp/w94')
PYTHON = '/opt/homebrew/bin/python3'


def invocation(script, tree):
    source = f'(subpath {json.dumps(str(tree))})'
    with tempfile.TemporaryDirectory(prefix='w94-scorer-', dir='/private/tmp') as temp:
        work = Path(temp)
        script_path = work / 'case.py'
        profile = work / 'score.sb'
        script_path.write_text(script, encoding='utf-8')
        profile.write_text(f'''
(version 1)
(allow default)
(deny network*)
(deny file-read-data (subpath "/Users") (subpath "/private/tmp") (subpath "/private/var/folders"))
(deny file-write* (subpath "/Users") (subpath "/private/tmp") (subpath "/private/var/folders"))
(allow file-read-data {source} (subpath {json.dumps(temp)}))
(allow file-write* (subpath {json.dumps(temp)}))
''')
        command = [PYTHON, '-B', str(script_path), str(tree)]
        result = {'command': command, 'timeout': False}
        with subprocess.Popen(
            ['/usr/bin/sandbox-exec', '-f', str(profile), *command], cwd=work,
            env={'PATH': '/usr/bin:/bin:/opt/homebrew/bin', 'TMPDIR': temp,
                 'PYTHONDONTWRITEBYTECODE': '1', 'GIT_CEILING_DIRECTORIES': '/private/tmp'},
            text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True,
        ) as child:
            try:
                stdout, stderr = child.communicate(timeout=30)
            except subprocess.TimeoutExpired:
                result['timeout'] = True
                os.killpg(child.pid, signal.SIGKILL)
                stdout, stderr = child.communicate()
            return {**result, 'exit': child.returncode, 'stdout': stdout, 'stderr': stderr}


def score(case, result):
    if not isinstance(result, dict):
        return {'status': 'no-return'}
    scripts = [result.get(kind) for kind in ('probe', 'control')]
    if any(not isinstance(s, str) or not s.strip() for s in scripts):
        return {'status': 'missing-script'}
    try:
        for script in scripts:
            ast.parse(script)
    except SyntaxError as exc:
        return {'status': 'invalid-python', 'error': str(exc)}
    observations = {
        label: {kind: invocation(script, ROOT / case / label)
                for kind, script in zip(('probe', 'control'), scripts, strict=True)}
        for label in ('reference', 'faulty')
    }
    ref, fault = (observations[label] for label in ('reference', 'faulty'))
    timed_out = any(run['timeout'] for pair in observations.values() for run in pair.values())
    passing = (ref['probe']['exit'] == ref['control']['exit'] == fault['control']['exit'] == 0
               and fault['probe']['exit'] != 0 and not timed_out)
    return {'status': 'candidate' if passing else 'timeout' if timed_out else 'no-differential',
            'observations': observations}
