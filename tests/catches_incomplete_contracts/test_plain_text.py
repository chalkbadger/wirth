from wirth.validate import validate
from validator_support import ISSUE, TESTS, ValidatorTestCase


TEXT_MESSAGE = 'must contain only ASCII letters, digits, spaces, allowed punctuation or printable ASCII code spans'


class PlainTextTests(ValidatorTestCase):
    def test_ascii_words_punctuation_and_code_spans_pass(self):
        for text in ['Delivery at 12:30:59', 'A, 2; (yes)! "Fine" - isn\'t it?',
                     'The `[link](url) &amp; @name $x^2$ :a: WWW.example.com` text is literal.',
                     '`code_only`', '42', 'A ` ` span', 'A `~` span']:
            self.write(self.text.replace('Local contract', text).replace('A promise', text)
                       .replace('An observation', text))
            self.assertEqual(validate(), [], text)

    def test_title_claim_and_result_follow_the_ascii_rule(self):
        cases = [(text, TEXT_MESSAGE) for text in
                 ['Café', 'Cafe\u0301', 'नमस्ते', 'Digits ١٢٣', 'snake_case',
                  'A \u200b', 'A \x00', 'A `<é>`', 'A `\t`', 'A `\x7f`',
                  '[text](url)', '<b>text</b>', '$`\\phantom{x}`$', 'A ###']]
        cases += [(text, 'must contain at least one ASCII letter or digit') for text in ['...', '`!?`']]
        cases += [(text, 'must not contain www. outside code spans') for text in ['www.example.com', 'AWWW.example.com']]
        cases += [(text, 'must use nonempty, paired single-backtick code spans') for text in ['`unclosed', 'A ``', '``nested``']]
        for text, message in cases:
            for original, field, line in [('Local contract', 'title', 1), ('A promise', 'claim', 3),
                                          ('An observation', 'evidence result', 6)]:
                with self.subTest(text=text, field=field):
                    self.write(self.text.replace(original, text))
                    self.assertCountEqual(validate(), [f'contracts/one.md:{line}: {field} {message}'])

    def test_bare_claim_heading_reports_blank_text_cleanly(self):
        self.write(self.text.replace('## [complete_contracts] A promise', '## [complete_contracts]'))
        self.assertCountEqual(validate(), ['contracts/one.md:3: claim must be nonblank'])

    # Why: #111
    def test_issue_link_before_the_test_reference(self):
        link = '([#123](https://github.com/example/store/issues/123))'
        self.evidence('examples.py', 'def test_first(): pass\n')
        # A group whose Tests line links the file, so its result hides the reference.
        grouped = ('# Local contract\n\n## [complete_contracts] A promise\n' + ISSUE + TESTS + '### Hidden\n'
                   'Tests: [examples.py](../tests/complete_contracts/examples.py)\n')
        for contract, item in [
                (self.text, f'- I add a case {link}. `check.py::test_observation`\n'),
                (self.text, f'- I add a case {link}. [View test](../tests/complete_contracts/examples.py#L1 '
                            '"examples.py::test_first")\n'),
                (grouped, f'- I add a case {link}. <!-- examples.py::test_first -->\n')]:
            line = contract.count('\n') + 1
            with self.subTest(item=item):
                self.write(contract + item)
                result = self.cli('validate')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('contract structure valid', result.stdout)
                self.write(contract + item.replace('test_observation', 'test_missing')
                           .replace('examples.py::test_first', 'examples.py::test_missing'))
                self.assertEqual(len(validate()), 1)
                self.assertIn("test 'test_missing' is not defined", validate()[0])
                self.write(contract + item.replace('a case', 'a/case'))
                self.assertCountEqual(validate(), [f'contracts/one.md:{line}: evidence result {TEXT_MESSAGE}'])
                self.write(contract + item.replace(link, f'`{link}`'))
                self.assertEqual(validate(), [])

    # Why: #119
    def test_a_result_that_is_only_an_issue_link_needs_words(self):
        link = '([#123](https://github.com/example/store/issues/123))'
        self.evidence('examples.py', 'def test_first(): pass\n')
        grouped = ('# Local contract\n\n## [complete_contracts] A promise\n' + ISSUE + TESTS + '### Hidden\n'
                   'Tests: [examples.py](../tests/complete_contracts/examples.py)\n')
        for contract, item in [
                (self.text, f'- {link} `check.py::test_observation`\n'),
                (self.text, f'- {link} {link} `check.py::test_observation`\n'),
                (grouped, f'- {link} <!-- examples.py::test_first -->\n')]:
            line = contract.count('\n') + 1
            with self.subTest(item=item):
                self.write(contract + item)
                self.assertEqual(validate(), [
                    f'contracts/one.md:{line}: evidence result needs words besides the issue link'])
