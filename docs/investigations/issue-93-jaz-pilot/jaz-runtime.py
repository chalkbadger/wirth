import json
from pathlib import Path
import socket
import sys

import jaz
from jaz.hooks import IterationLimit, RecursionLimit, ReturnType
from jaz.llm import BaseLLM, LLMResponse, RetryPolicy
from jaz.repl import PythonREPL


root = Path('/private/tmp/w93-pilot/a')
files = {p.relative_to(root).as_posix(): p for p in root.rglob('*') if p.is_file()}


def paths() -> list[str]:
    """List every file in the supplied read-only source tree."""
    return sorted(files)


def read_source(path: str) -> str:
    """Read a file named by paths(), as UTF-8 text."""
    return files[path].read_text(encoding='utf-8')


def emit(payload):
    print(json.dumps(payload), file=sys.__stdout__, flush=True)


class StdioModel(BaseLLM):
    def complete(self, messages):
        emit({'messages': messages})
        response = json.loads(sys.__stdin__.readline())
        if 'error' in response:
            raise RuntimeError(response['error'])
        return LLMResponse(content=response['content'])


if sys.argv[1:] == ['--preflight']:
    assert 'class' in read_source('tests/evidence_groups_are_checked/test_groups.py')
    read_checks = [
        ('modified source', '/private/tmp/w93-pilot/b/wirth/validate.py'),
        ('local record', '/Users/<local-user>/Downloads/wirth/issue93-pilot/historical.patch'),
        ('current source', '/Users/<local-user>/Downloads/wirth/cuts-main-85f7508/wirth/validate.py'),
    ]
    for label, path in read_checks:
        try:
            Path(path).read_bytes()
        except PermissionError:
            emit({'check': label, 'result': 'read denied'})
        else:
            raise RuntimeError(f'Was able to read {label}')
    try:
        socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    except PermissionError:
        emit({'check': 'network', 'result': 'socket denied'})
    else:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(2)
            try:
                sock.connect(('1.1.1.1', 443))
            except PermissionError:
                emit({'check': 'network', 'result': 'connect denied'})
            else:
                raise RuntimeError('Was able to reach external network')
    emit({'check': 'supplied source', 'result': f'{len(files)} files available'})
else:
    jaz.configure(
        llm=StdioModel(retry_policy=RetryPolicy(max_retries=0)),
        repl=PythonREPL(exec_timeout=12, allow_timeout_pragma=False,
                        allowed_imports=[], allowed_read_paths=[], allowed_write_paths=[]),
    )
    with RecursionLimit(max_depth=1), IterationLimit(max_iterations=9):
        result = jaz.invoke(
            ReturnType(dict),
            task=Path(__file__).with_name('task.txt').read_text(encoding='utf-8'),
            paths=paths, read_source=read_source,
        )
    emit({'result': result})
