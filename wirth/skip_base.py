"""Select the Git comparison point for ordinary validation, without fetching."""
import os
from pathlib import Path
import subprocess


def git(*args, env=None, data=None):
    result = subprocess.run(['git', '--no-optional-locks', *args], env=env, input=data, capture_output=True)
    if result.returncode:
        raise ValueError(os.fsdecode(result.stderr).strip() or 'Git command failed')
    return result.stdout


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
    # GitHub sets GITHUB_BASE_REF to the target branch's name for pull_request and pull_request_target events.
    pr = os.environ.get('GITHUB_BASE_REF')
    if not pr and os.environ.get('GITHUB_REF', '').startswith('refs/pull/'):
        raise ValueError('GITHUB_BASE_REF is unset for this PR ref. Pass --base to choose a comparison.')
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
        label = 'origin/' + pr
        try:
            target = git('show-ref', '--verify', '--hash', 'refs/remotes/' + label).decode().strip()
        except (OSError, ValueError) as exc:
            raise ValueError(f'cannot resolve PR target {label}. Fetch the target branch: {exc}') from exc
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
