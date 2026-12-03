from pathlib import Path
import textwrap

from validator_support import ValidatorTestCase


class NewSkipsTests(ValidatorTestCase):
    # Unconditional skip semantics in the test runners:
    # https://github.com/python/cpython/blob/d03b868578a29d9d64f829459b584eed48862056/Lib/unittest/case.py#L147-L170
    # https://github.com/pytest-dev/pytest/blob/b55ab2aabb68c0ce94c3903139b062d0c2790152/src/_pytest/skipping.py#L167-L190
    def source(self, path, code):
        Path(path).write_text(textwrap.dedent(code).lstrip('\n'), encoding='utf-8')

    def git(self, *args):
        result = self.run_command(['git', *args])
        self.assertEqual(result.returncode, 0, result.stderr)

    def baseline(self):
        self.git('init', '-q')
        self.git('add', '.')
        self.git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.test',
                 '-c', 'commit.gpgsign=false', 'commit', '-qm', 'baseline')

    def check(self, base='HEAD'):
        return self.cli('validate', '--base', base)

    def test_six_newly_disabled_tests_include_class_methods_and_untracked_files(self):
        self.source('existing.py', '''
            import unittest
            class Legacy(unittest.TestCase):
                def test_one(self): pass
                def test_two(self): pass
            def test_three(): pass
        ''')
        self.baseline()
        self.source('existing.py', '''
            import unittest
            @unittest.skip("https://github.com/example/project/issues/1")
            class Legacy(unittest.TestCase):
                def test_one(self): pass
                def test_two(self): pass
            @pytest.mark.skip
            def test_three(): pass
        ''')
        self.source('new file.py', '''
            raise RuntimeError("must never import the source")
            @pytest.mark.skip(reason="known")
            class TestMore:
                async def test_four(self): pass
                def test_five(self): pass
            @unittest.skip("known")
            def test_six(): pass
        ''')
        self.assert_cli_errors(self.check(), [
            'existing.py:2: newly skipped test Legacy.test_one',
            'existing.py:2: newly skipped test Legacy.test_two',
            'existing.py:6: newly skipped test test_three',
            'new file.py:2: newly skipped test TestMore.test_four',
            'new file.py:2: newly skipped test TestMore.test_five',
            'new file.py:6: newly skipped test test_six'])

    def test_existing_skips_removed_skips_and_lookalikes_do_not_fail(self):
        self.source('suite.py', '''
            @pytest.mark.skip
            def test_existing(): pass
            @unittest.skip("old")
            def test_removed(): pass
        ''')
        self.source('.gitignore', 'ignored.py\n')
        self.baseline()
        self.source('suite.py', '''
            # @pytest.mark.skip
            text = '@unittest.skip("text")'
            @pytest.mark.skip(reason="updated reason")
            def test_existing(): pass
            def test_removed(): pass
            @unittest.skipUnless(platform, "conditional")
            @pytest.mark.xfail
            def test_platform(): pass
        ''')
        self.source('ignored.py', '@pytest.mark.skip\ndef test_ignored(): pass\n')
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('checks were not run', result.stdout)

    def test_current_tree_is_compared_to_the_requested_commit(self):
        self.baseline()
        self.source('added.py', '@pytest.mark.skip\ndef test_first(): pass\n')
        self.baseline()
        self.source('added.py', '@pytest.mark.skip\ndef test_first(): pass\n'
                                '@pytest.mark.skip\ndef test_second(): pass\n')
        self.assert_cli_errors(self.check('HEAD~1'), [
            'added.py:1: newly skipped test test_first', 'added.py:3: newly skipped test test_second'])
        self.assert_cli_errors(self.check(), ['added.py:3: newly skipped test test_second'])

    def test_new_skip_and_contract_error_are_both_reported(self):
        self.baseline()
        self.source('extra.py', '@pytest.mark.skip\ndef test_extra(): pass\n')
        self.write(self.text.replace('A promise', ''))
        self.assert_cli_errors(self.check(), [
            'contracts/one.md:3: claim must be nonblank', 'extra.py:1: newly skipped test test_extra'])

    def test_missing_base_names_the_revision(self):
        self.baseline()
        result = self.check('absent-base')
        self.assert_cli_errors(result, ["cannot resolve Git base 'absent-base'"])

    def test_uninspectable_python_files_are_named_and_other_files_are_checked(self):
        self.source('bad_before.py', 'def broken(:\n')
        self.baseline()
        self.source('bad_before.py', 'def fine(): pass\n')
        self.source('bad_after.py', 'def broken(:\n')
        self.source('valid.py', '@pytest.mark.skip\ndef test_disabled(): pass\n')
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')
        self.assertIn('bad_before.py', result.stderr)
        self.assertIn('bad_after.py', result.stderr)
        self.assertIn('valid.py:1: newly skipped test test_disabled', result.stderr)

    def test_class_skip_identifies_inherited_tests_and_uninspectable_bases(self):
        self.baseline()
        self.source('classes.py', '''
            import unittest
            from somewhere import ExternalTests
            class Known(unittest.TestCase):
                def test_inherited(self): pass
            @unittest.skip("later")
            class Derived(Known):
                def test_own(self): pass
            @pytest.mark.skip
            class TestExternal(ExternalTests):
                pass
        ''')
        self.assert_cli_errors(self.check(), [
            'classes.py:5: newly skipped test Derived.test_inherited',
            'classes.py:5: newly skipped test Derived.test_own',
            'classes.py:8: cannot inspect inherited tests in TestExternal from ExternalTests'])

    def test_moving_a_file_preserves_an_existing_skip(self):
        self.source('before.py', '@pytest.mark.skip\ndef test_existing(): pass\n')
        self.baseline()
        self.git('mv', 'before.py', 'after.py')
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unstaged_moves_preserve_skips_without_hiding_new_copies(self):
        old = '@pytest.mark.skip\ndef test_existing(): pass\n'
        self.source('old.py', old)
        self.source('unrelated.py', 'def test_other(): pass\n')
        self.baseline()
        Path('old.py').rename('moved.py')
        Path('unrelated.py').unlink()
        self.source('new.py', '@pytest.mark.skip\ndef test_new(): pass\n')
        self.assert_cli_errors(self.check(), ['new.py:1: newly skipped test test_new'])
        self.source('duplicate.py', old)
        result = self.check()
        self.assertEqual(result.returncode, 1)
        lines = result.stderr.splitlines()
        self.assertIn('new.py:1: newly skipped test test_new', lines)
        lines.remove('new.py:1: newly skipped test test_new')
        self.assertIn(lines, [['moved.py:1: newly skipped test test_existing'],
                              ['duplicate.py:1: newly skipped test test_existing']])
        Path('duplicate.py').unlink()
        self.source('moved.py', '# moved with an edit\n' + old)
        index = Path('.git/index').read_bytes()
        self.assert_cli_errors(self.check(), ['new.py:1: newly skipped test test_new'])
        self.assertEqual(Path('.git/index').read_bytes(), index)

    def test_unittest_runTest_is_checked_only_when_the_loader_selects_it(self):
        # https://github.com/python/cpython/blob/d03b868578a29d9d64f829459b584eed48862056/Lib/unittest/loader.py#L90-L97
        import sys
        code = ('import unittest\nclass Example(unittest.TestCase):\n'
                '    def runTest(self): self.fail("old bug")\n')
        self.source('test_legacy.py', code)
        self.baseline()
        command = [sys.executable, '-m', 'unittest', 'test_legacy']
        self.assertIn('FAILED (failures=1)', self.run_command(command).stderr)
        for target, line in [('class Example', 2), ('    def runTest', 3)]:
            with self.subTest(target=target):
                indent = target[:len(target) - len(target.lstrip())]
                self.source('test_legacy.py', code.replace(target, indent + '@unittest.skip("later")\n' + target))
                self.assertIn('OK (skipped=1)', self.run_command(command).stderr)
                self.assert_cli_errors(self.check(), [
                    f'test_legacy.py:{line}: newly skipped test Example.runTest'])
        self.source('test_legacy.py', code.replace('    def runTest', '    @unittest.skip("unused")\n    def runTest')
                    + '    def test_selected(self): pass\n')
        self.assertEqual(self.run_command(command).returncode, 0)
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_same_method_name_in_two_classes_preserves_the_new_skip(self):
        before = ('class TestFirst:\n    @pytest.mark.skip\n    def test_it(self): pass\n'
                  'class TestSecond:\n    def test_it(self): pass\n')
        self.source('test_scopes.py', before)
        self.baseline()
        self.source('test_scopes.py', before.replace('class TestSecond:\n',
                                                     'class TestSecond:\n    @pytest.mark.skip\n'))
        self.assert_cli_errors(self.check(), ['test_scopes.py:5: newly skipped test TestSecond.test_it'])
