from pathlib import Path

from validator_support import ISSUE, TESTS, ValidatorTestCase
from wirth.validate import validate


FOLDER = '../tests/complete_contracts/'
EXAMPLES = f'[examples.py]({FOLDER}examples.py)'
DEEP = f'[sub/deep.py]({FOLDER}sub/deep.py)'
HIDDEN = (
    '- I check the first example. <!-- examples.py::test_first -->\n'
    '- I check `another` example. <!-- sub/deep.py::test_deep -->\n'
    '- I check the second example. <!-- examples.py::test_second -->\n'
)
VISIBLE = '- An observation `check.py::test_observation`\n'
HIDDEN_SHAPE = "expected '- <result> <!-- file::test_name -->', because this group has a Tests line"
VISIBLE_REFERENCE = ('this group has a Tests line, so write the test as <!-- file::test_name --> '
                     'in place of the visible reference')
NEEDS_TESTS_LINE = ('write the test as `file::test_name`; a hidden reference needs a group heading '
                    'with a Tests line under it')
MISPLACED_TESTS_LINE = 'put this Tests line directly under its group heading'
TESTS_LINE_SHAPE = ("expected 'Tests: [<file>](../<tests folder>/<file>)', with one link per cited file, "
                    "separated by ', '")


def report(path, names):
    cases = ''.join(f'<testcase file="tests/complete_contracts/{file}" name="{name}" classname="">{outcome}'
                    '</testcase>' for file, name, outcome in names)
    Path(path).write_text(f'<testsuite>{cases}</testsuite>', encoding='utf-8')


class HiddenReferenceTests(ValidatorTestCase):
    # Line 7 is the hidden group's Tests line, its results are lines 8 to 10, and the
    # visible group's result is line 12.
    def setUp(self):
        super().setUp()
        self.examples = self.evidence('examples.py', 'def test_first(): pass\n\ndef test_second(): pass\n')
        self.evidence('sub/deep.py', 'def test_deep(): pass\n')

    def contract(self, tests=f'Tests: {EXAMPLES}, {DEEP}\n', hidden=HIDDEN, visible=VISIBLE):
        return ('# Local contract\n\n## [complete_contracts] A promise\n' + ISSUE + TESTS +
                '### Hidden\n' + tests + hidden + '### Visible\n' + visible)

    def errors(self, **parts):
        self.write(self.contract(**parts))
        return validate()

    def test_hidden_and_visible_groups_pass_together(self):
        self.write(self.contract())
        result = self.cli('validate')
        self.assertEqual((result.returncode, result.stderr.splitlines()[1:]), (0, []))
        self.assertIn('contract structure valid', result.stdout)
        # The links may come in any order, and a claim may use the form in its only group.
        self.assertEqual(self.errors(tests=f'Tests: {DEEP}, {EXAMPLES}\n'), [])
        self.write(self.contract().split('### Visible')[0])
        self.assertEqual(validate(), [])

    def test_check_counts_the_same_cited_tests_in_either_form(self):
        visible = HIDDEN.replace('<!-- ', '`').replace(' -->', '`')
        self.assertEqual(self.run_command(['git', 'init', '-q']).returncode, 0)
        report('pass.xml', [('examples.py', 'test_first', ''), ('examples.py', 'test_second', ''),
                            ('sub/deep.py', 'test_deep', ''), ('check.py', 'test_observation', '')])
        report('fail.xml', [('examples.py', 'test_first', ''), ('examples.py', 'test_second', '<failure/>'),
                            ('sub/deep.py', 'test_deep', ''), ('check.py', 'test_observation', '')])
        for form, contract, line in (('hidden', self.contract(), 10),
                                     ('visible', self.contract(tests='', hidden=visible), 9)):
            with self.subTest(form=form):
                self.write(contract)
                result = self.cli('check', 'pass.xml')
                self.assertEqual((result.returncode, result.stderr), (0, ''))
                self.assertEqual(result.stdout.strip(),
                                 '4 distinct cited tests passed; evidence adequacy was not assessed')
                self.assert_cli_errors(self.cli('check', 'fail.xml'), [
                    f'contracts/one.md:{line}: tests/complete_contracts/examples.py::test_second: failed'])

    # Why: #137
    def test_one_result_can_cite_several_tests_and_each_must_pass(self):
        several = '- I check three examples. <!-- examples.py::test_first, sub/deep.py::test_deep, examples.py::test_second -->\n'
        self.assertEqual(self.errors(hidden=several), [])
        self.assertEqual(self.run_command(['git', 'init', '-q']).returncode, 0)
        report('pass.xml', [('examples.py', 'test_first', ''), ('examples.py', 'test_second', ''),
                            ('sub/deep.py', 'test_deep', ''), ('check.py', 'test_observation', '')])
        self.assertIn('4 distinct cited tests passed', self.cli('check', 'pass.xml').stdout)
        report('fail.xml', [('examples.py', 'test_first', ''), ('examples.py', 'test_second', '<skipped/>'),
                            ('sub/deep.py', 'test_deep', '<failure/>'), ('check.py', 'test_observation', '')])
        failed = self.cli('check', 'fail.xml')
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn('contracts/one.md:8: tests/complete_contracts/sub/deep.py::test_deep: failed', failed.stderr)
        self.assertIn('contracts/one.md:8: tests/complete_contracts/examples.py::test_second:', failed.stderr)

    # Why: #137
    def test_a_missing_repeated_or_badly_separated_test_fails_at_its_line(self):
        for tests, error in [
                ('examples.py::test_first, sub/deep.py::test_gone, examples.py::test_second',
                 "contracts/one.md:8: test 'test_gone' is not defined in tests/complete_contracts/sub/deep.py"),
                ('examples.py::test_first, sub/deep.py::test_deep, examples.py::test_first',
                 'contracts/one.md:8: cite each test once in a result'),
                *((tests, f'contracts/one.md:8: separate the tests in {tests!r} with \', \'') for tests in (
                    separator.join(['examples.py::test_first', 'sub/deep.py::test_deep', 'examples.py::test_second'])
                    for separator in (',', ',  ', '; ', ' ', ' and ')))]:
            with self.subTest(tests=tests):
                self.assertEqual(self.errors(hidden=f'- I check examples. <!-- {tests} -->\n'), [error])

    def test_a_line_in_the_other_form_fails_at_its_line(self):
        first = HIDDEN.splitlines(keepends=True)[0]
        cases = [
            ('no reference', first.replace(' <!-- examples.py::test_first -->', ''), f'8: {HIDDEN_SHAPE}'),
            ('code span', first.replace('<!-- examples.py::test_first -->', '`examples.py::test_first`'),
             f'8: {VISIBLE_REFERENCE}'),
            ('View test link', first.replace(
                '<!-- examples.py::test_first -->',
                f'[View test]({FOLDER}examples.py#L1 "examples.py::test_first")'), f'8: {VISIBLE_REFERENCE}'),
            ('code span and hidden reference', first.replace(
                '<!--', '`examples.py::test_first` <!--'), f'8: {VISIBLE_REFERENCE}'),
            ('code span naming another test before the hidden reference', first.replace(
                '<!--', '`sub/other.py::test_other` <!--'), f'8: {VISIBLE_REFERENCE}'),
        ]
        for case, line, error in cases:
            with self.subTest(case=case):
                self.assertEqual(self.errors(hidden=HIDDEN.replace(first, line)), [f'contracts/one.md:{error}'])
        # Ordinary inline code at the end of a result is not a test reference.
        for code in ('`CODEX_HOME`', '`Vec::new`', '`wirth check`'):
            with self.subTest(case='trailing inline code', code=code):
                self.assertEqual(self.errors(hidden=HIDDEN.replace(first, first.replace('<!--', code + ' <!--'))), [])
        with self.subTest(case='Tests line below the group\'s first result'):
            visible_first = first.replace('<!-- examples.py::test_first -->', '`examples.py::test_first`')
            self.assertEqual(self.errors(tests='', hidden=HIDDEN.replace(
                first, visible_first + f'Tests: {EXAMPLES}, {DEEP}\n')), [
                f'contracts/one.md:8: {MISPLACED_TESTS_LINE}',
                f'contracts/one.md:9: {NEEDS_TESTS_LINE}',
                f'contracts/one.md:10: {NEEDS_TESTS_LINE}'])
        hidden = VISIBLE.replace('`check.py::test_observation`', '<!-- check.py::test_observation -->')
        with self.subTest(case='hidden reference in a group without a Tests line'):
            self.assertEqual(self.errors(visible=hidden), [f'contracts/one.md:12: {NEEDS_TESTS_LINE}'])
        with self.subTest(case='hidden reference in a claim without groups'):
            self.write(self.text.replace(VISIBLE, hidden))
            self.assertEqual(validate(), [f'contracts/one.md:6: {NEEDS_TESTS_LINE}'])

    def test_a_hidden_reference_to_a_missing_test_or_file_fails_at_its_line(self):
        before = self.examples.read_text()
        self.examples.write_text(before.replace('test_first', 'test_renamed'))
        self.assertEqual(self.errors(), [
            "contracts/one.md:8: test 'test_first' is not defined in tests/complete_contracts/examples.py"])
        self.examples.write_text(before)
        cases = [
            ('missing file', 'missing.py::test_first', '8: evidence reference: path does not exist'),
            ('no file', 'test_first',
             "8: test 'test_first' must be written <!-- file::test_name -->, "
             "with the file relative to the claim's tests folder"),
            ('class', 'examples.py::Examples::test_first',
             "8: test 'examples.py::Examples::test_first' includes a class; "
             "write <!-- file::test_name --> without it"),
        ]
        for case, reference, error in cases:
            with self.subTest(case=case):
                self.assertEqual(self.errors(hidden=HIDDEN.replace('examples.py::test_first', reference)),
                                 [f'contracts/one.md:{error}'])
        # A misspelled file in both the Tests line and the result is reported once, at the result.
        with self.subTest(case='missing file listed in the Tests line'):
            self.assertEqual(self.errors(
                tests=f'Tests: {EXAMPLES}, {DEEP}, [missing.py]({FOLDER}missing.py)\n',
                hidden=HIDDEN.replace('examples.py::test_first', 'missing.py::test_first')),
                ['contracts/one.md:8: evidence reference: path does not exist'])

    def test_a_result_that_cannot_be_read_fails_only_at_its_line(self):
        # Line 9 is the only result citing sub/deep.py, which the Tests line lists.
        deep = '<!-- sub/deep.py::test_deep -->'
        cases = [
            ('hidden reference without spaces', '<!--sub/deep.py::test_deep-->', HIDDEN_SHAPE),
            ('visible reference', '`sub/deep.py::test_deep`', VISIBLE_REFERENCE),
            ('class', '<!-- sub/deep.py::Deep::test_deep -->',
             "test 'sub/deep.py::Deep::test_deep' includes a class; write <!-- file::test_name --> without it"),
            ('no file', '<!-- test_deep -->',
             "test 'test_deep' must be written <!-- file::test_name -->, "
             "with the file relative to the claim's tests folder"),
            ('invalid path', '<!-- ../sub/deep.py::test_deep -->',
             "evidence reference: invalid evidence-path segment '..'"),
        ]
        for case, reference, error in cases:
            with self.subTest(case=case):
                self.assertEqual(self.errors(hidden=HIDDEN.replace(deep, reference)),
                                 [f'contracts/one.md:9: {error}'])
        # A result line without the space after its bullet is not read as a result at all.
        deep_line = HIDDEN.splitlines(keepends=True)[1]
        for line in ['-' + deep, '-' + deep_line[2:].rstrip('\n'), '* ' + deep_line[2:].rstrip('\n')]:
            with self.subTest(case='bullet without a space', line=line):
                self.assertEqual(self.errors(hidden=HIDDEN.replace(deep_line, line + '\n')), [
                    'contracts/one.md:9: unexpected content; expected a claim heading or evidence item'])
        # Once every result can be read, a listed file that none of them cites is reported,
        # even beside a stray line that is not a result.
        unused = f'[check.py]({FOLDER}check.py)'
        remove = f'remove {unused} from this Tests line, because no result in this group cites it'
        self.assertEqual(self.errors(tests=f'Tests: {EXAMPLES}, {DEEP}, {unused}\n'), [f'contracts/one.md:7: {remove}'])
        with self.subTest(case='stray words'):
            self.assertCountEqual(self.errors(tests=f'Tests: {EXAMPLES}, {DEEP}, {unused}\n', hidden=HIDDEN + 'stray words\n'), [
                'contracts/one.md:11: unexpected content; expected a claim heading or evidence item',
                f'contracts/one.md:7: {remove}'])
        # A broken result in one group leaves a later group's report alone. Line 14 is the
        # later group's Tests line, and every result under it can be read.
        later = (VISIBLE + '### Second\n' + f'Tests: {EXAMPLES}, {unused}\n'
                 '- I check the first example again. <!-- examples.py::test_first -->\n')
        with self.subTest(case='later group'):
            self.assertEqual(self.errors(hidden=HIDDEN.replace(deep, '<!--sub/deep.py::test_deep-->'),
                                         visible=later),
                             [f'contracts/one.md:9: {HIDDEN_SHAPE}', f'contracts/one.md:14: {remove}'])

    def test_a_wrong_tests_line_fails_at_that_line(self):
        cases = [
            ('misses a cited file', f'Tests: {EXAMPLES}',
             [f'add {DEEP} to this Tests line, because a result in this group cites it']),
            ('lists a file nothing cites', f'Tests: {EXAMPLES}, {DEEP}, [check.py]({FOLDER}check.py)',
             [f'remove [check.py]({FOLDER}check.py) from this Tests line, because no result in this group cites it']),
            ('lists a file twice', f'Tests: {EXAMPLES}, {DEEP}, {EXAMPLES}',
             [f'link {EXAMPLES} only once']),
            ('wrong text', f'Tests: {EXAMPLES}, [deep.py]({FOLDER}sub/deep.py)',
             ["link text 'deep.py' must be the file path within the tests folder, 'sub/deep.py'"]),
            ('wrong target', f'Tests: {EXAMPLES}, [sub/deep.py](../sub/deep.py)',
             [f"link to 'sub/deep.py' must target '{FOLDER}sub/deep.py'"]),
            ('target outside the tests folder', f'Tests: {EXAMPLES}, [sub/deep.py]({FOLDER}../deep.py)',
             [f"link to 'sub/deep.py' must target '{FOLDER}sub/deep.py'"]),
            ('plain file names', 'Tests: examples.py, sub/deep.py', [TESTS_LINE_SHAPE]),
            ('no space after a comma', f'Tests: {EXAMPLES},{DEEP}', [TESTS_LINE_SHAPE]),
            ('trailing comma', f'Tests: {EXAMPLES}, {DEEP},', [TESTS_LINE_SHAPE]),
            ('no links', 'Tests:', [TESTS_LINE_SHAPE]),
        ]
        for case, tests, expected in cases:
            with self.subTest(case=case):
                self.assertCountEqual(self.errors(tests=tests + '\n'),
                                      [f'contracts/one.md:7: {error}' for error in expected])
