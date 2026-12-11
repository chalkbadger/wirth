import json
import os
from pathlib import Path
import shutil
import subprocess


AUTHOR = Path('/private/tmp/w93-author')
ARTIFACTS = Path('/Users/<local-user>/Downloads/wirth/issue93-pilot')
CLI = shutil.which('codex')
CODEX = [
    CLI, '-c', 'approval_policy="never"', '-c', 'web_search="disabled"',
    '--disable', 'shell_tool', '--disable', 'plugins', '--disable', 'hooks',
    '--disable', 'memories', '--disable', 'multi_agent', '--disable', 'computer_use',
    '--enable', 'skip_host_skill_discovery', 'exec', '--ignore-user-config',
    '--ignore-rules', '--skip-git-repo-check', '--ephemeral', '--json',
    '-c', 'project_doc_max_bytes=0', '-c', 'model_reasoning_effort="low"', '-',
]
WORKER = [
    '/usr/bin/sandbox-exec', '-f', str(AUTHOR / 'blind.sb'),
    '/private/tmp/w93-jaz-runtime/bin/python', '-B', str(AUTHOR / 'run.py'),
]
BACKEND_PROMPT = (
    'You are the text model behind the JAZ Python REPL. The JSON below is the '
    'complete JAZ message history. Follow its system and user instructions and '
    'return exactly the next assistant reply as bare Python for JAZ to execute. '
    'Use no Codex tools or external sources.\n\n'
)


if __name__ == '__main__':
    with (
        (ARTIFACTS / 'jaz-messages.jsonl').open('x') as transcript,
        (ARTIFACTS / 'jaz-worker-stderr.txt').open('x') as worker_errors,
        (ARTIFACTS / 'jaz-transport.jsonl').open('x') as transport,
    ):
        for filename, source in [('jaz-input.txt', AUTHOR / 'task.txt'),
                                 ('jaz-runtime.py', AUTHOR / 'run.py'),
                                 ('jaz-sandbox.sb', AUTHOR / 'blind.sb'),
                                 ('jaz-bridge.py', Path(__file__))]:
            shutil.copyfile(source, ARTIFACTS / filename)
        with subprocess.Popen(
            WORKER, cwd=AUTHOR,
            env={'PATH': '/usr/bin:/bin', 'LITELLM_LOCAL_MODEL_COST_MAP': 'True'},
            text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=worker_errors,
        ) as worker:
            for number, line in enumerate(worker.stdout, start=1):
                transcript.write(line)
                transcript.flush()
                signal = json.loads(line)
                if 'result' in signal:
                    (ARTIFACTS / 'jaz-return.json').write_text(
                        json.dumps(signal['result'], indent=2) + '\n'
                    )
                    print('JAZ returned a result.', flush=True)
                    break
                print(f'JAZ model turn {number}', flush=True)
                prompt = BACKEND_PROMPT + json.dumps(signal['messages'], ensure_ascii=False)
                result = subprocess.run(CODEX, input=prompt, text=True, capture_output=True,
                                        cwd='/private/tmp/w93-backend', timeout=120)
                events = [json.loads(event) for event in result.stdout.splitlines()]
                events_file = {'turn': number, 'exit': result.returncode, 'events': events,
                               'stderr': result.stderr}
                transport.write(json.dumps(events_file) + '\n')
                transport.flush()
                items = [event['item'] for event in events if event['type'] == 'item.completed']
                if result.returncode or any(
                    item['type'] not in {'agent_message', 'reasoning', 'error'} for item in items
                ):
                    response = {'error': 'The isolated model transport failed or attempted a tool call.'}
                else:
                    texts = [item['text'] for item in items if item['type'] == 'agent_message']
                    response = {'content': texts[-1]} if texts else {'error': 'Model returned no text.'}
                worker.stdin.write(json.dumps(response) + '\n')
                worker.stdin.flush()
            if worker.wait(timeout=20):
                raise RuntimeError(f'JAZ worker exited {worker.returncode}. See jaz-worker-stderr.txt.')
