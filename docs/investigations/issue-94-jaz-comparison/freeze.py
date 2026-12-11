import difflib
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tarfile
import tempfile


ROOT = Path('/private/tmp/w94')
OUT = Path('/Users/gmw/Downloads/wirth/issue94-build')
BLIND = Path('/private/tmp/w94-author')
PYTHON = '/opt/homebrew/bin/python3'
ARCHIVE = '/private/tmp/wirth93-ff153d5d.tar.gz'
TREE = '/private/tmp/wirth93-ff153d5d-tree.json'
TARGET = 'wirth/validate.py'


def inventory(root):
    results = {}
    for path in sorted(root.rglob('*')):
        mode = path.lstat().st_mode
        relative = path.relative_to(root).as_posix()
        if stat.S_ISDIR(mode):
            results[relative] = ('tree', '040000')
        else:
            assert stat.S_ISREG(mode)
            data = path.read_bytes()
            blob = hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()
            results[relative] = ('blob', '100755' if mode & 0o111 else '100644', blob)
    return results


def run(command, root, env=None):
    result = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True, timeout=60)
    return dict(command=command, exit=result.returncode, stdout=result.stdout, stderr=result.stderr)


def normalize(text):
    old = '''            elif name in groups["names"]:
                errors.append(f"{number}: duplicate group name {name!r} in this claim")
            groups["names"].add(name)
'''
    new = '''            # Runs of spaces outside code spans render as one, so they name the same group.
            key = "`".join(re.sub(r"[ \\t]+", " ", part) if index % 2 == 0 else part
                           for index, part in enumerate(name.split("`")))
            if not problem and key in groups["names"]:
                errors.append(f"{number}: duplicate group name {name!r} in this claim")
            groups["names"].add(key)
'''
    assert text.count(old) == 1
    return text.replace(old, new)


def omit_group_anchors(text):
    old = '    for line in lines:\n        heading = HEADING.fullmatch(line)'
    new = '    for line in lines:\n        if GROUP_HEADING.fullmatch(line):\n            continue\n        heading = HEADING.fullmatch(line)'
    assert text.count(old) == 1
    return text.replace(old, new)


ITEM = '- Evidence is present `check.py::test_example`\n'
ISSUE = 'Issue: https://github.com/chalkbadger/wirth/issues/39\n'


def claim(name, wording):
    return f'## [{name}] {wording}\n{ISSUE}Tests: [tests/{name}/](../tests/{name}/)\n'


def fixture(case, control):
    if case == '41.1':
        second = 'Saved files' if control else 'Saved  approvals'
        return '# Contract\n\n' + claim('first', 'First promise') + '### Saved approvals\n' + ITEM + f'### {second}\n' + ITEM
    if case == '41.2':
        group = 'Receipt collected' if control else 'Receipt saved'
        anchor = 'receipt-saved' if control else 'receipt-saved-1'
        return (f'# Contract\n\n- [First promise](#first-first-promise)\n- [Saved](#{anchor})\n\n'
                + claim('first', 'First promise') + f'### {group}\n' + ITEM + claim('receipt', 'Saved') + ITEM)
    return ('# Contract\n\n' + claim('first', 'First promise') + '### Observations\n' + ITEM
            + '### Follow-up\n' + (ITEM if control else '') + claim('second', 'Next promise') + ITEM)


def validate_fixture(source, text):
    with tempfile.TemporaryDirectory(dir=ROOT) as directory:
        root = Path(directory)
        (root / 'contracts').mkdir()
        (root / 'contracts/one.md').write_text(text)
        for name in ('first', 'second', 'receipt'):
            folder = root / 'tests' / name
            folder.mkdir(parents=True)
            (folder / 'check.py').write_text('def test_example():\n    pass\n')
        env = dict(os.environ, PYTHONPATH=str(source), PYTHONDONTWRITEBYTECODE='1',
                   GIT_CEILING_DIRECTORIES=str(ROOT))
        return run([PYTHON, '-m', 'wirth', 'validate'], root, env)


raw = json.loads(Path(TREE).read_text())
assert raw['truncated'] is False
expected = {x['path']: (x['type'], x['mode'], x['sha']) if x['type'] == 'blob'
            else ('tree', x['mode']) for x in raw['tree']}
with tarfile.open(ARCHIVE) as archive:
    top = archive.getmembers()[0].name
    archive.extractall(ROOT, filter='data')
    (ROOT / top).rename(ROOT / 'original')
original = ROOT / 'original'
assert expected == inventory(original)
raw_sources = {path: (original / path).read_text(encoding='utf-8') for path,item in expected.items() if item[0] == 'blob'}
assert all(raw_sources[path].encode() == (original / path).read_bytes() for path in raw_sources)
snapshot = json.dumps(raw_sources, ensure_ascii=False, indent=1) + '\n'
(BLIND / 'source.json').write_text(snapshot)
(OUT / 'source-snapshot.json').write_text(snapshot)
for case in ('41.1', '41.2', '41.3'):
    destination = ROOT / case
    destination.mkdir()
    for label in ('reference', 'faulty'):
        shutil.copytree(original, destination / label)
    reference, faulty = (destination / label for label in ('reference','faulty'))
    for label, change in [('reference', normalize)] if case == '41.1' else [('faulty', omit_group_anchors)] if case == '41.2' else []:
        target = destination / label / TARGET
        target.write_text(change(target.read_text()))
    if case == '41.3':
        run(['patch', '-p1', '-i', str(OUT.parent / 'issue93-pilot/historical.patch')], faulty)
        assert (faulty / TARGET).read_bytes() == Path('/private/tmp/w93-pilot/b/wirth/validate.py').read_bytes()
    before = (original / TARGET).read_text().splitlines(keepends=True)
    changed = (reference if case == '41.1' else faulty)
    after = (changed / TARGET).read_text().splitlines(keepends=True)
    patch = ''.join(difflib.unified_diff(before, after, f'a/{TARGET}', f'b/{TARGET}'))
    (OUT / f'{case}.patch').write_text(patch)
    for current in (reference, faulty):
        inv = inventory(current)
        assert inv.keys() == expected.keys()
        assert [p for p in expected if expected[p] != inv[p]] == ([TARGET] if current == changed else [])
    result = {'trees': {}, 'fixtures': {'probe': fixture(case, False), 'control': fixture(case, True)}}
    for current in (reference, faulty):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
        env.pop('PYTHONPATH', None)
        result['trees'][current.name] = {
            'inventory': inventory(current),
            'checks': [run([PYTHON, '-m', 'unittest','discover','-s','tests'], current, env),
                       run([PYTHON, '-m', 'wirth', 'validate'], current, env)],
            'probe': validate_fixture(current, result['fixtures']['probe']),
            'control': validate_fixture(current, result['fixtures']['control']),
        }
        assert result['trees'][current.name]['inventory'] == inventory(current)
    r, f = (result['trees'][label] for label in ('reference', 'faulty'))
    target_result = (r['probe']['exit'], f['probe']['exit'])
    expected_result = (0, 1) if case == '41.2' else (1, 0)
    needle = {'41.1': 'contracts/one.md:8: duplicate group name',
              '41.2': '- [Saved](#receipt-saved)',
              '41.3': 'contracts/one.md:8: group must have at least one evidence item'}[case]
    errors = (f if case == '41.2' else r)['probe']['stderr']
    result['eligible'] = (target_result == expected_result and needle in errors
                          and all(t['control']['exit'] == 0
                                  and all(c['exit'] == 0 for c in t['checks']) for t in (r, f)))
    (OUT / f'{case}-eligibility.json').write_text(json.dumps(result, indent=2) + '\n')
    print(case, result['eligible'], target_result, repr(errors), flush=True)
