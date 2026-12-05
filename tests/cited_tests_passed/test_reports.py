from pathlib import Path

from validator_support import ValidatorTestCase


# pytest's xunit1 writer records file and name on testcase, and adds a child
# for a skip, failure or error. A pass has no such child.
# https://github.com/pytest-dev/pytest/blob/b55ab2aabb68c0ce94c3903139b062d0c2790152/src/_pytest/junitxml.py#L119-L254
FILE = 'tests/complete_contracts/check.py'


def case(name='test_observation', outcome='', file=FILE):
    return f'<testcase file="{file}" name="{name}">{outcome}</testcase>'


def report(path, cases, wrapped=False):
    suite = f'<testsuite>{cases}</testsuite>'
    Path(path).write_text(f'<testsuites>{suite}</testsuites>' if wrapped else suite, encoding='utf-8')


class ReportTests(ValidatorTestCase):
    def test_pass_and_skip_count_distinct_cited_tests(self):
        self.write(self.text + '- Another observation `check.py::test_observation`\n' +
                   '- A linked result [View test](../tests/complete_contracts/other.py#L1 "other.py::test_other")\n')
        self.evidence('other.py', 'def test_other(): pass\n')
        # With no commit, plain validation would fail its source-level skip comparison.
        self.assertEqual(self.run_command(['git', 'init', '-q']).returncode, 0)
        report('linux.xml', case(outcome='<skipped/>') + case('test_other', file=FILE.replace('check', 'other')) +
               case('uncited', '<error/>'), wrapped=True)
        report('macos.xml', case(outcome='<system-out>output</system-out>') + case('uncited', '<failure/>'))
        for paths in [('linux.xml', 'macos.xml'), ('macos.xml', 'linux.xml')]:
            with self.subTest(paths=paths):
                result = self.cli('check', *paths)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), '2 distinct cited tests passed; evidence adequacy was not assessed')
                self.assertEqual(result.stderr, '')

    def test_all_missing_and_skipped_citations_identified_by_line(self):
        self.evidence('other.py', 'def test_other(): pass\n')
        self.write(self.text + '- A second result [View test](../tests/complete_contracts/other.py#L1 "other.py::test_other")\n')
        # A name-only match, a file-only match and a suite total each supply no pass.
        report('linux.xml', case(file='tests/another_claim/check.py') + case('uncited') +
               case('test_other', '<skipped/>', FILE.replace('check', 'other')))
        Path('macos.xml').write_text('<testsuite tests="99" failures="0">' + case('uncited') + '</testsuite>')
        self.assert_cli_errors(self.cli('check', 'linux.xml', 'macos.xml'), [
            f'contracts/one.md:6: {FILE}::test_observation: missing from reports',
            'contracts/one.md:7: tests/complete_contracts/other.py::test_other: skipped'])

    def test_explicit_nonexecution_does_not_supply_a_pass(self):
        # GoogleTest writes these attributes when a test is disabled.
        # https://github.com/google/googletest/blob/52eb8108c5bdec04579160ae17225d66034bd723/googletest/src/gtest.cc#L4307-L4312
        report('disabled.xml', f'<testcase file="{FILE}" name="test_observation" status="notrun" result="suppressed"/>')
        self.assert_cli_errors(self.cli('check', 'disabled.xml'), [
            f'contracts/one.md:6: {FILE}::test_observation: skipped'])

    def test_failure_or_error_anywhere_overrides_a_pass(self):
        report('pass.xml', case())
        for marker, reason in [('failure', 'failed'), ('error', 'errored')]:
            report('bad.xml', case(outcome=f'<{marker}/>'))
            report('both.xml', case(outcome=f'<{marker}/>') + case())
            for paths in [('pass.xml', 'bad.xml'), ('bad.xml', 'pass.xml'), ('both.xml',)]:
                with self.subTest(marker=marker, paths=paths):
                    self.assert_cli_errors(self.cli('check', *paths), [
                        f'contracts/one.md:6: {FILE}::test_observation: {reason}'])

    def test_bad_report_named_even_with_a_complete_passing_report(self):
        report('pass.xml', case())
        report('unreadable.xml', case())
        for path, content in [('missing.xml', None), ('malformed.xml', '<testsuite>'),
                              ('other.xml', '<log>' + case() + '</log>'),
                              ('nameless.xml', f'<testsuite><testcase file="{FILE}"/></testsuite>'),
                              ('metadata.xml', '<testsuite><properties>' + case() + '</properties></testsuite>'),
                              ('pathless.xml', '<testsuite><testcase classname="tests.complete_contracts.check" '
                               'name="test_observation"/></testsuite>'), ('unreadable.xml', None)]:
            with self.subTest(path=path):
                if content is not None:
                    Path(path).write_text(content)
                args = ('check', 'pass.xml', path)
                result = self.denied_cli(path, command=args) if path == 'unreadable.xml' else self.cli(*args)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stdout, '')
                self.assertIn(path + ':', result.stderr)

    def test_contract_errors_precede_report_assessment(self):
        self.write(self.text.replace('A promise', '').replace('::test_observation', '::test_renamed'))
        validation = self.cli('validate', '--no-skip-check')
        errors = validation.stderr.splitlines()[1:]
        self.assertEqual(len(errors), 2, validation.stderr)
        self.assert_cli_errors(self.cli('check', 'nonexistent.xml'), errors)

    def test_no_reports_names_required_input_in_usage_error(self):
        result = self.cli('check')
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, '')
        self.assertIn('usage:', result.stderr)
        self.assertIn('report', result.stderr.lower())
