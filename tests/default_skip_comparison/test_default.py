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

    def pr(self, *options):
        # GITHUB_BASE_REF names the PR's target branch:
        # https://github.com/github/docs/blob/b54b5447c0b107279a7338bcd209c4dba05d7598/content/actions/reference/workflows-and-actions/variables.md?plain=1#L44
        return self.run_command([sys.executable, '-m', 'wirth', 'validate', *options],
                                GITHUB_EVENT_NAME='pull_request', GITHUB_BASE_REF='target')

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

    # The PR checkout is the head or GitHub's merge onto the target branch:
    # https://github.com/github/docs/blob/b54b5447c0b107279a7338bcd209c4dba05d7598/content/actions/reference/workflows-and-actions/events-that-trigger-workflows.md?plain=1#L533-L540
    # The merge's first parent is the target's tip when the run starts, which can be later than the event's
    # base.sha: https://github.com/chalkbadger/wirth/issues/69
    def test_pr_head_and_test_merge_compare_only_the_candidate_changes(self):
        self.skip('historical')
        fork = self.init()
        self.git('checkout', '-qb', 'target')
        Path('historical.py').unlink()
        self.skip('target_early')
        self.commit()
        self.skip('target_late')
        self.commit()
        tip = self.git('rev-parse', 'HEAD')
        self.git('update-ref', 'refs/remotes/origin/target', tip)
        self.git('checkout', '-q', 'topic')
        self.skip('candidate')
        self.commit()
        head = self.git('rev-parse', 'HEAD')
        result = self.pr()
        self.skips(result, 'candidate')
        self.assertIn('origin/target', result.stderr)
        self.assertIn(fork, result.stderr)
        self.git('checkout', '-q', '--detach', tip)
        self.git('merge', '--no-ff', '-qm', 'PR test merge', head)
        result = self.pr()
        self.skips(result, 'candidate')
        self.assertIn('origin/target', result.stderr)
        self.assertIn(tip, result.stderr)

    def test_pr_without_the_fetched_target_branch_fails(self):
        base = self.init()
        self.skip('committed')
        self.commit()
        self.git('branch', 'target', base)
        result = self.pr()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertEqual(result.stdout, '')
        self.assertIn('origin/target', result.stderr)
        self.assertIn('Fetch the target branch', result.stderr)
        self.skips(self.pr('--base', base), 'committed')

    def test_pr_review_without_target_branch_name_fails(self):
        target = self.init()
        self.git('update-ref', 'refs/remotes/origin/target', target)
        self.skip('candidate')
        self.commit()
        head = self.git('rev-parse', 'HEAD')
        self.git('checkout', '-q', '--detach', target)
        self.git('merge', '--no-ff', '-qm', 'PR test merge', head)
        command = [sys.executable, '-m', 'wirth', 'validate']
        # A pull_request_review workflow gets a PR merge ref but no GITHUB_BASE_REF.
        # https://github.com/github/docs/blob/b54b5447c0b107279a7338bcd209c4dba05d7598/content/actions/reference/workflows-and-actions/events-that-trigger-workflows.md?plain=1#L664
        review = dict(GITHUB_EVENT_NAME='pull_request_review', GITHUB_REF='refs/pull/1/merge')
        result = self.run_command(command, **review)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(result.stdout, '')
        self.assertIn('GITHUB_BASE_REF is unset', result.stderr)
        self.skips(self.run_command(command, GITHUB_BASE_REF='target', **review), 'candidate')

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

    def test_shallow_pr_with_fetched_target_requires_common_history(self):
        import tempfile
        repo = self.root.as_uri()
        base = self.init()
        self.git('branch', 'target', base)
        self.skip('candidate')
        self.commit()
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        checkout = Path(temp.name) / 'checkout'
        self.git('clone', '-q', '--depth=1', '--branch', 'topic', repo, str(checkout))
        self.root = checkout
        self.git('fetch', '-q', '--depth=1', 'origin', 'target:refs/remotes/origin/target')
        self.assertEqual(self.git('rev-parse', '--verify', 'refs/remotes/origin/target'), base)
        result = self.pr()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(result.stdout, '')
        self.assertIn('cannot determine comparison base with origin/target; fetch the common history', result.stderr)
        self.git('fetch', '-q', '--unshallow', 'origin')
        self.skips(self.pr(), 'candidate')
