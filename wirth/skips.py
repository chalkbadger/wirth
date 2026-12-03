"""Compare explicit skip decorators without importing the project's Python files."""
import ast
from collections import Counter, defaultdict
import os
from pathlib import Path
import stat
import subprocess


def _git(*args):
    result = subprocess.run(['git', *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        raise ValueError(os.fsdecode(result.stderr).strip() or 'Git command failed')
    return result.stdout


def _changes(revision):
    # Raw records give the old blob even for a rename. NUL termination preserves paths.
    paths = {}
    raw = _git('diff', '--raw', '-z', '--no-abbrev', '--find-renames', '--no-ext-diff',
               '--no-textconv', '--relative', revision, '--', '.')
    fields = iter(raw.split(b'\0')[:-1])
    for header in fields:
        old_mode, _, old_blob, _, status = header[1:].split()
        old_path = os.fsdecode(next(fields))
        path = os.fsdecode(next(fields)) if status.startswith(b'R') else old_path
        if path.endswith('.py'):
            paths[path] = (status != b'D', old_blob if old_mode in (b'100644', b'100755')
                           and old_path.endswith('.py') else None)
    for name in _git('ls-files', '--others', '--exclude-standard', '-z', '--', '.').split(b'\0'):
        path = os.fsdecode(name)
        if path.endswith('.py'):
            paths[path] = (True, paths.get(path, (None, None))[1])
    # Git's diff cannot pair an untracked destination with a tracked deletion.
    # Match exact Git contents. If there are extra identical copies, any could be new.
    removed = Counter(blob for present, blob in paths.values() if not present and blob)
    if removed:
        copies = defaultdict(list)
        for path, (present, blob) in paths.items():
            if present and not blob:
                try:
                    if stat.S_ISREG(Path(path).lstat().st_mode):
                        copies[_git('hash-object', '--', path).strip()].append(path)
                except (OSError, ValueError):
                    pass  # The ordinary inspection below reports unreadable files.
        for blob, destinations in copies.items():
            if len(destinations) <= removed[blob]:
                for path in destinations:
                    paths[path] = (True, blob)
    return ((path, blob) for path, (present, blob) in paths.items() if present)


def _skip(node):
    for decorator in node.decorator_list:
        called = isinstance(decorator, ast.Call)
        marker = decorator.func if called else decorator
        if not isinstance(marker, ast.Attribute) or marker.attr != 'skip':
            continue
        owner = marker.value
        if called and isinstance(owner, ast.Name) and owner.id == 'unittest':
            return decorator.lineno
        if (isinstance(owner, ast.Attribute) and owner.attr == 'mark'
                and isinstance(owner.value, ast.Name) and owner.value.id == 'pytest'):
            return decorator.lineno
    return None


def _definitions(node):
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            yield child
        else:
            yield from _definitions(child)


def _skips(source, path):
    result = {}
    classes = {}

    def collect(node, prefix=''):
        for item in _definitions(node):
            name = prefix + item.name
            if isinstance(item, ast.ClassDef):
                classes[name] = item
                collect(item, name + '.')
            elif not prefix and item.name.startswith('test') and _skip(item):
                result['newly skipped test ' + name] = _skip(item)

    tree = ast.parse(source, filename=path)
    collect(tree)
    case_bases = {'unittest.TestCase', 'unittest.IsolatedAsyncioTestCase'}
    for node in tree.body:
        if isinstance(node, ast.Import):
            case_bases.update((alias.asname or 'unittest') + '.' + kind
                              for alias in node.names if alias.name == 'unittest'
                              for kind in ('TestCase', 'IsolatedAsyncioTestCase'))
        if isinstance(node, ast.ImportFrom) and node.module in ('unittest', 'unittest.case', 'unittest.async_case') and not node.level:
            case_bases.update(alias.asname or alias.name for alias in node.names
                               if alias.name in ('TestCase', 'IsolatedAsyncioTestCase'))

    def methods(name, seen):
        node = classes[name]
        members, unknown, mark, is_case = {}, set(), _skip(node), False
        for base in node.bases:
            spelling = ast.unparse(base)
            if spelling in case_bases:
                is_case = True
                continue
            if spelling == 'object':
                continue
            sibling = name.rpartition('.')[0]
            local = sibling + '.' + spelling if sibling and sibling + '.' + spelling in classes else spelling
            if local not in classes or local in seen:
                unknown.add(spelling)
                continue
            inherited, unresolved, parent_mark, parent_case = methods(local, seen | {local})
            is_case |= parent_case
            unknown.update(unresolved)
            for key, line in inherited.items():
                members.setdefault(key, line)
            mark = mark or parent_mark
        for item in _definitions(node):
            if not isinstance(item, ast.ClassDef) and (item.name.startswith('test') or item.name == 'runTest'):
                members[item.name] = _skip(item)
        return members, unknown, mark, is_case

    for name in classes:
        members, unknown, mark, is_case = methods(name, {name})
        fallback = members.get('runTest') if len(members) == 1 else None
        if not is_case or len(members) != 1 or unknown:
            members.pop('runTest', None)
        for method, line in members.items():
            if mark or line:
                result[f'newly skipped test {name}.{method}'] = mark or line
        if mark or fallback:
            for base in unknown:
                result[f'cannot inspect inherited tests in {name} from {base}'] = mark or fallback
    return result


def new_skip_errors(base):
    try:
        revision = _git('rev-parse', '--verify', '--end-of-options', base + '^{commit}').strip().decode('ascii')
    except (ValueError, OSError):
        return [f'cannot resolve Git base {base!r}']
    try:
        changes = sorted(_changes(revision))
    except (ValueError, OSError) as exc:
        return [f'cannot list changes against {base!r}: {exc}']

    errors = []
    for path, blob in changes:
        try:
            before = _skips(_git('cat-file', 'blob', blob.decode()), path) if blob else {}
        except (OSError, ValueError, SyntaxError) as exc:
            errors.append(f'{path}: cannot inspect base {base!r}: {exc}')
            continue
        try:
            if not stat.S_ISREG(Path(path).lstat().st_mode):
                raise ValueError('expected a regular file')
            after = _skips(Path(path).read_bytes(), path)
        except (OSError, ValueError, SyntaxError) as exc:
            errors.append(f'{path}: cannot inspect working tree: {exc}')
            continue
        errors.extend(f'{path}:{after[key]}: {key}' for key in after if key not in before)
    return errors
