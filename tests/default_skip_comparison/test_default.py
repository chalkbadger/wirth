import json
from pathlib import Path
import sys

from validator_support import ValidatorTestCase


class DefaultComparisonTests(ValidatorTestCase):
    def git(self, *args):
        result = self.run_command(['git', '-c', 'user.name=Fixture', '-c', 'user.email=f@example.test',
                                   '-c', 'commit.gpgsign=false', *args])
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def init(self):
        self.git('-c', 'init.defaultBranch=topic', 'init', '-q')
        self.commit()
        return self.git('rev-parse', 'HEAD')

    def commit(self):
        self.git('add', '.')
        self.git('commit', '-qm', 'fixture')

    def skip(self, name):
        Path(name + '.py').write_text('@pytest.mark.skip\ndef test_' + name + '(): pass\n')

    def pr(self, base, head, *options):
        path = self.root / 'event.json'
        path.write_text(json.dumps({'pull_request': {'base': {'sha': base}, 'head': {'sha': head}}}))
        return self.run_command([sys.executable, '-m', 'wirth', 'validate', *options],
                                GITHUB_EVENT_NAME='pull_request', GITHUB_EVENT_PATH=str(path))

    def skips(self, result, *names):
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(result.stdout, '')
        self.assertCountEqual([line for line in result.stderr.splitlines() if 'newly skipped test' in line],
                              [f'{name}.py:1: newly skipped test test_{name}' for name in names])

    def test_default_reports_all_six_uncited_skips_and_contract_errors(self):
        self.init()
        names = ['one', 'two', 'three', 'four', 'five', 'six']
        for name in names:
            self.skip(name)
        self.write(self.text.replace('A promise', ''))
        result = self.cli('validate')
        self.skips(result, *names)
        self.assertIn('contracts/one.md:3: claim must be nonblank', result.stderr)
        self.assertIn('pending edits', result.stderr)

    def test_default_target_order_and_pending_only_fallback(self):
        base = self.init()
        self.skip('committed')
        self.commit()
        head = self.git('rev-parse', 'HEAD')
        self.skip('pending')
        self.git('update-ref', 'refs/heads/master', base)
        self.git('update-ref', 'refs/heads/main', head)
        self.git('update-ref', 'refs/remotes/origin/trunk', base)
        self.git('symbolic-ref', 'refs/remotes/origin/HEAD', 'refs/remotes/origin/trunk')
        for ref, sha, names in [('origin/HEAD', base, ('committed', 'pending')),
                                ('main', head, ('pending',)), ('master', base, ('committed', 'pending')),
                                ('pending edits', head, ('pending',))]:
            with self.subTest(target=ref):
                result = self.cli('validate')
                self.skips(result, *names)
                self.assertIn(ref, result.stderr)
                self.assertIn(sha, result.stderr)
            if ref == 'origin/HEAD':
                self.git('symbolic-ref', '--delete', 'refs/remotes/origin/HEAD')
            elif ref in ('main', 'master'):
                self.git('update-ref', '-d', 'refs/heads/' + ref)
        self.skips(self.cli('validate', '--base', base), 'committed', 'pending')

    # https://github.com/github/docs/blob/b54b5447c0b107279a7338bcd209c4dba05d7598/content/actions/reference/workflows-and-actions/events-that-trigger-workflows.md#L520-L540
    def test_pr_head_and_test_merge_compare_only_the_candidate_changes(self):
        self.skip('historical')
        fork = self.init()
        self.git('checkout', '-qb', 'target')
        Path('historical.py').unlink()
        self.skip('target_only')
        self.commit()
        target = self.git('rev-parse', 'HEAD')
        self.git('checkout', '-q', 'topic')
        self.skip('candidate')
        self.commit()
        head = self.git('rev-parse', 'HEAD')
        result = self.pr(target, head)
        self.skips(result, 'candidate')
        self.assertIn(fork, result.stderr)
        self.git('checkout', '-q', '--detach', target)
        self.git('merge', '--no-ff', '-qm', 'PR test merge', head)
        result = self.pr(target, head)
        self.skips(result, 'candidate')
        self.assertIn(target, result.stderr)

    def test_pr_missing_metadata_objects_or_candidate_prevent_success(self):
        base = self.init()
        self.skip('committed')
        self.commit()
        head = self.git('rev-parse', 'HEAD')
        missing = self.run_command([sys.executable, '-m', 'wirth', 'validate'], GITHUB_EVENT_NAME='pull_request')
        self.assertEqual(missing.returncode, 1, missing.stdout)
        self.assertIn('GITHUB_EVENT_PATH', missing.stderr)
        for target, candidate, message in [(base, None, 'head'), ('a' * 40, head, 'base')]:
            result = self.pr(target, candidate)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(message, result.stderr)
        self.git('checkout', '-q', '--detach', base)
        result = self.pr(base, head)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('candidate', result.stderr)
        self.assertEqual(self.pr(base, head, '--base', base).returncode, 0)

    def test_opt_out_keeps_contract_errors_and_conflicts_with_an_explicit_base(self):
        self.init()
        self.skip('pending')
        result = self.cli('validate', '--no-skip-check')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('--no-skip-check', result.stdout)
        self.write(self.text.replace('A promise', ''))
        result = self.cli('validate', '--no-skip-check')
        self.assertEqual(result.returncode, 1)
        self.assertIn('claim must be nonblank', result.stderr)
        self.assertIn('--no-skip-check', result.stderr)
        result = self.cli('validate', '--no-skip-check', '--base', 'HEAD')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('usage:', result.stderr)

    def test_unborn_or_broken_repository_does_not_silently_omit_the_check(self):
        self.git('init', '-q')
        result = self.cli('validate')
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('first commit', result.stderr)
        self.assertEqual(self.cli('validate', '--no-skip-check').returncode, 0)
        (self.root / '.git').rename(self.root / 'original')
        (self.root / '.git').write_text('gitdir: missing\n')
        result = self.cli('validate')
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('Git', result.stderr)

    def test_invalid_standalone_contract_names_the_omitted_comparison_first(self):
        self.write(self.text.replace('A promise', ''))
        result = self.cli('validate')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')
        self.assertEqual(result.stderr.splitlines(), [
            'skip comparison not run: outside a Git working tree',
            'contracts/one.md:3: claim must be nonblank'])

    def test_shallow_pr_with_both_commits_requires_their_common_history(self):
        import tempfile
        repo = self.root.as_uri()
        base = self.init()
        self.git('branch', 'target', base)
        names = ['one', 'two', 'three', 'four', 'five', 'six']
        for name in names:
            self.skip(name)
        self.commit()
        head = self.git('rev-parse', 'HEAD')
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        checkout = Path(temp.name) / 'checkout'
        self.git('clone', '-q', '--depth=1', '--branch', 'topic', repo, str(checkout))
        self.root = checkout
        self.git('fetch', '-q', '--depth=1', 'origin', 'target')
        for sha in (base, head):
            self.git('cat-file', '-e', sha + '^{commit}')
        result = self.pr(base, head)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('common history', result.stderr)
        self.assertEqual(result.stdout, '')
        self.git('fetch', '-q', '--unshallow', 'origin')
        self.skips(self.pr(base, head), *names)
