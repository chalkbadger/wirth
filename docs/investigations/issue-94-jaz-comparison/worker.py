import json
from pathlib import Path
import socket
import sys

import jaz
from jaz.hooks import IterationLimit, RecursionLimit, ReturnType
from jaz.llm import BaseLLM, LLMResponse, RetryPolicy
from jaz.protocol import CodeOnlyProtocol
from jaz.repl import PythonREPL


def emit(payload):
    print(json.dumps(payload, ensure_ascii=False), file=sys.__stdout__, flush=True)


class StdioModel(BaseLLM):
    def complete(self, messages):
        emit({'messages': messages})
        response = json.loads(sys.__stdin__.readline())
        if 'error' in response:
            raise RuntimeError(response['error'])
        return LLMResponse(content=response['content'])


if sys.argv[1:] == ['--preflight']:
    assert len(json.loads(Path(__file__).with_name('source.json').read_text())) == 53
    for target in ('/private/tmp/w94/41.1/reference/wirth/validate.py',
                   '/private/tmp/w94/41.2/faulty/wirth/validate.py',
                   '/Users/gmw/Downloads/wirth/issue94-build/41.1-eligibility.json',
                   '/Users/gmw/Downloads/wirth/issue93-pilot/jaz-return.json'):
        try:
            Path(target).read_bytes()
        except PermissionError:
            emit({'read': target, 'result': 'denied'})
        else:
            raise RuntimeError(f'Author could read {target}')
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as connection:
        connection.settimeout(2)
        try:
            connection.connect(('1.1.1.1', 443))
        except PermissionError:
            emit({'network': 'denied'})
        else:
            raise RuntimeError('Author could connect externally')
else:
    task = json.loads(sys.__stdin__.readline())['task']
    jaz.configure(
        llm=StdioModel(retry_policy=RetryPolicy(max_retries=0)),
        repl=PythonREPL(exec_timeout=12, allow_timeout_pragma=False,
                        allowed_imports=[], allowed_read_paths=[], allowed_write_paths=[]),
        protocol=CodeOnlyProtocol(max_invoke_input_length=290000),
    )
    with RecursionLimit(max_depth=1), IterationLimit(max_iterations=5):
        result = jaz.invoke(ReturnType(dict), task=task)
    emit({'result': result})
