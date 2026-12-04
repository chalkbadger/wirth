"""Select the Git comparison point for ordinary validation, without fetching."""
import json
import os
from pathlib import Path
import re
import subprocess


def git(*args, env=None, data=None):
    result = subprocess.run(['git', '--no-optional-locks', *args], env=env, input=data, capture_output=True)
    if result.returncode:
        raise ValueError(os.fsdecode(result.stderr).strip() or 'Git command failed')
    return result.stdout


def _pr_commits():
    try:
        path = os.environ['GITHUB_EVENT_PATH']
        event = json.loads(Path(path).read_bytes())['pull_request']
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise ValueError(f'cannot read GitHub PR data from GITHUB_EVENT_PATH: {exc}') from exc
    commits = []
    for side in ('base', 'head'):
        try:
            sha = event[side]['sha']
            if not isinstance(sha, str) or not re.fullmatch(r'(?:[0-9a-f]{40}|[0-9a-f]{64})', sha):
                raise ValueError('expected a commit SHA')
            git('cat-file', '-e', sha + '^{commit}')
        except (OSError, KeyError, TypeError, ValueError) as exc:
            raise ValueError(f'cannot resolve GitHub PR {side} commit; fetch the PR history: {exc}') from exc
        commits.append(sha)
    return commits


def _git_marker():
    path = Path.cwd()
    if os.environ.get('GIT_DIR') or os.environ.get('GIT_WORK_TREE'):
        return True
    ceilings = {Path(p).resolve() for p in os.environ.get('GIT_CEILING_DIRECTORIES', '').split(os.pathsep) if p}
    for directory in (path, *path.parents):
        if directory != path and directory in ceilings:
            break
        if os.path.lexists(directory / '.git'):
            return True
    return False


def default_comparison():
    pr = (os.environ.get('GITHUB_EVENT_NAME', '').startswith('pull_request')
          or os.environ.get('GITHUB_BASE_REF') or os.environ.get('GITHUB_REF', '').startswith('refs/pull/'))
    try:
        working = git('rev-parse', '--is-inside-work-tree').strip()
    except (OSError, ValueError) as exc:
        if pr or _git_marker():
            raise ValueError(f'cannot inspect Git working tree: {exc}') from exc
        return None, 'skip comparison not run: outside a Git working tree'
    if working != b'true':
        raise ValueError('cannot compare skips outside a Git working tree; use --no-skip-check for contracts alone')

    try:
        head = git('rev-parse', '--verify', 'HEAD^{commit}').decode().strip()
    except (OSError, ValueError) as exc:
        raise ValueError('cannot resolve Git HEAD; make a first commit or use --no-skip-check') from exc

    if pr:
        target, candidate = _pr_commits()
        if head != candidate and git('show', '-s', '--format=%P', head).decode().split() != [target, candidate]:
            raise ValueError('cannot identify the checked-out GitHub PR candidate; '
                             'check out the event head or test merge and fetch its history')
        label = 'GitHub PR target ' + target
    else:
        choices = ('refs/remotes/origin/HEAD', 'refs/heads/main', 'refs/heads/master')
        available = git('for-each-ref', '--format=%(refname)', *choices).decode().splitlines()
        target = next((ref for ref in choices if ref in available), None)
        if target is None:
            return head, f'checking pending edits against HEAD ({head}); no local target branch'
        label = target.split('/', 2)[-1]

    try:
        base = git('merge-base', head, target).decode().strip()
    except (OSError, ValueError) as exc:
        raise ValueError(f'cannot determine comparison base with {label}; fetch the common history: {exc}') from exc
    return base, f'checking changes since the common ancestor with {label} ({base})'
