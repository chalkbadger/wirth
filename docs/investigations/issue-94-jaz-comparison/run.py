import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from score import score


ROOT = Path('/private/tmp/w94')
BLIND = Path('/private/tmp/w94-author')
OUT = Path('/Users/gmw/Downloads/wirth/issue94-build')
MODEL = 'gpt-6.2-sol'
CLI = [
    shutil.which('codex'), '-c', 'approval_policy="never"', '-c', 'web_search="disabled"',
    '-c', 'allow_login_shell=false', '--disable', 'shell_tool', '--disable', 'unified_exec',
    '--disable', 'code_mode', '--disable', 'tool_search', '--disable', 'plugins',
    '--disable', 'hooks', '--disable', 'memories', '--disable', 'multi_agent',
    '--disable', 'computer_use', '--disable', 'in_app_browser', '--disable', 'image_generation',
    '--enable', 'skip_host_skill_discovery', 'exec', '--ignore-user-config', '--ignore-rules',
    '--skip-git-repo-check', '--ephemeral', '-c', 'project_doc_max_bytes=0',
    '-c', 'model_reasoning_effort="low"', '-m', MODEL, '--color', 'never',
]
WORKER = [
    '/usr/bin/sandbox-exec', '-f', str(BLIND / 'jaz.sb'),
    '/private/tmp/w93-jaz-runtime/bin/python', '-B', str(BLIND / 'worker.py'),
]
BACKEND_WRAPPER = (
    'You are the text model behind the JAZ Python REPL. The JSON below is the complete '
    'JAZ message history. Follow its system and user instructions and return exactly '
    'the next assistant reply as bare Python for JAZ to execute. Use no Codex tools.\n\n'
)
CODEX_ENV = {k: v for k, v in os.environ.items() if not k.startswith('CODEX_')}
JAZ_ENV = {'PATH': '/usr/bin:/bin', 'LITELLM_LOCAL_MODEL_COST_MAP': 'True'}


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def cli_call(prompt):
    with tempfile.TemporaryDirectory(dir='/private/tmp/w94-codex') as scratch:
        final = Path(scratch) / 'final'
        proc = subprocess.run([*CLI, '-o', str(final), '-'], cwd=scratch, input=prompt,
                              env=CODEX_ENV, capture_output=True, text=True, timeout=140)
        # Startup metadata in stderr records the model used by this particular call.
        banner = dict(re.findall(r'^(model|provider|reasoning effort): ([^\n]+)$', proc.stderr, re.M))
        stderr = proc.stderr.replace(prompt.strip(), '[prompt recorded by SHA-256]')
        log = {'exit': proc.returncode, 'model_banner': banner, 'prompt_sha256': digest(prompt),
               'stderr': stderr, 'stdout': proc.stdout}
        content = final.read_text() if final.is_file() else ''
        if (proc.returncode or banner.get('model') != MODEL
                or banner.get('reasoning effort') != 'low' or not content):
            return log, None
        if re.search(r'^(exec|web search|tool call|mcp):?$', proc.stderr, re.M | re.I):
            return log, None
        return log, content


def jaz_author(task, logs):
    with tempfile.TemporaryFile(mode='w+t') as stderr:
        with subprocess.Popen(WORKER, cwd=BLIND, env=JAZ_ENV, text=True,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=stderr) as process:
            process.stdin.write(json.dumps({'task': task}) + '\n')
            process.stdin.flush()
            result = None
            try:
                for line in process.stdout:
                    message = json.loads(line)
                    if 'result' in message:
                        result = message['result']
                        break
                    prompt = BACKEND_WRAPPER + json.dumps(message['messages'], ensure_ascii=False)
                    log, response = cli_call(prompt)
                    logs.append(log)
                    answer = {'content': response} if response else {'error': 'Backend unavailable or model verification failed.'}
                    process.stdin.write(json.dumps(answer, ensure_ascii=False) + '\n')
                    process.stdin.flush()
                process.wait(timeout=12)
            finally:
                if process.poll() is None:
                    process.kill()
                stderr.seek(0)
                detail = stderr.read()
                if detail:
                    logs.append({'worker_stderr': detail})
            return result


def parse_plain(text):
    if text is None:
        return None
    clean = text.strip()
    if clean.startswith('```json\n') and clean.endswith('\n```'):
        clean = clean[8:-4]
    return json.loads(clean)


def attempt(case, author, number, task):
    label = f'{case}-{author}-{number}'
    record = {'case': case, 'author': author, 'number': number, 'task_sha256': digest(task),
              'requested_model': MODEL, 'requested_reasoning_effort': 'low', 'model_calls': []}
    logs = record['model_calls']
    result = None
    try:
        if author == 'jaz':
            result = jaz_author(task, logs)
        else:
            log, response = cli_call(task)
            logs.append(log)
            result = parse_plain(response)
    except (ValueError, OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        record['author_error'] = str(error)
    record['returned'] = result
    (OUT / f'{label}-author.json').write_text(json.dumps(record, indent=2, ensure_ascii=False) + '\n')
    observation = score(case, result)
    (OUT / f'{label}-score.json').write_text(json.dumps(observation, indent=2) + '\n')
    print(label, observation['status'], flush=True)
    return label, observation['status']


if __name__ == '__main__':
    # Freeze the scorer and authoring settings before the first attempt.
    copies = [ROOT / x for x in ('run.py', 'freeze.py', 'score.py', 'scoring.md',
                                'requirements.json', 'common-task.txt')] + [BLIND / 'worker.py', BLIND / 'jaz.sb']
    hashes = {}
    for file in copies:
        shutil.copyfile(file, OUT / file.name)
        hashes[file.name] = hashlib.sha256(file.read_bytes()).hexdigest()
    (OUT / 'frozen-procedure.json').write_text(json.dumps(hashes, indent=2) + '\n')
    assert not list(OUT.glob('*-author.json'))
    check = subprocess.run([*WORKER, '--preflight'], cwd=BLIND, env=JAZ_ENV,
                           text=True, capture_output=True, check=True, timeout=15)
    log, response = cli_call('Neutral author transport check. Reply READY without tools.')
    assert response is not None and response.strip() == 'READY', log
    (OUT / 'isolation-preflight.json').write_text(json.dumps(
        {'jaz_sandbox': list(map(json.loads, check.stdout.splitlines())),
         'tool_free_codex_transport': log, 'shared_source_sha256': digest((BLIND/'source.json').read_text())},
        indent=2) + '\n')
    print('Isolation and explicit model startup verified.', flush=True)
    snapshot = (BLIND / 'source.json').read_text()
    requirements = json.loads((ROOT / 'requirements.json').read_text())
    tasks = {}
    for case, requirement in requirements.items():
        if json.loads((OUT/f'{case}-eligibility.json').read_text())['eligible']:
            text = (ROOT / 'common-task.txt').read_text().format(requirement=requirement)
            (OUT / f'{case}-task.txt').write_text(text)
            tasks[case] = text + snapshot
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        work = [pool.submit(attempt, case, author, n, task)
                for n in range(1, 4) for case, task in tasks.items() for author in ('jaz', 'plain')]
        results = dict(f.result() for f in concurrent.futures.as_completed(work))
    (OUT / 'mechanical-summary.json').write_text(json.dumps(dict(sorted(results.items())), indent=2) + '\n')
