from wirth.validate import validate
from validator_support import ValidatorTestCase


FIRST = '- [Understand the promise](#complete_contracts-a-promise)'
SECOND = '- [Save a receipt](#receipt-saved)'
THIRD = '- [Review a return](#return-review)'
NUMBERED = '[1](#complete_contracts-a-promise). Understand the promise'


class UnnumberedContentsTests(ValidatorTestCase):
    def setUp(self):
        super().setUp()
        self.claims = (self.text.split('\n', 2)[2] + self.claim('receipt', 'Saved')
                       + self.claim('return', 'Review'))

    def contract(self, *contents):
        return '# Local contract\n\n## Contents\n\n' + '\n'.join(contents) + '\n\n' + self.claims

    def errors(self, *contents):
        self.write(self.contract(*contents))
        return validate()

    def test_a_plain_list_under_each_task_heading_passes(self):
        for label in ['Understand the promise', 'Use `--agent` & `[x](y)`']:
            with self.subTest(label=label):
                self.write(self.contract('### Start here', '', FIRST.replace('Understand the promise', label),
                                         SECOND + '  ', '', '### Next steps', '', THIRD))
                result = self.cli('validate')
                self.assertEqual((result.returncode, result.stderr), (0, ''))
                self.assertIn('contract structure valid', result.stdout)

    def test_adding_a_claim_adds_only_its_own_line(self):
        entries = ['### Start here', FIRST, SECOND, THIRD]
        self.assertEqual(self.errors(*entries), [])
        claims = self.claims
        for at, before in [(1, '## [complete_contracts]'), (2, '## [receipt]'), (4, None)]:
            with self.subTest(at=at):
                extra = self.claim('next_step', 'Continue')
                self.claims = claims + extra if before is None else claims.replace(before, extra + before)
                added = entries[:at] + ['- [Continue](#next_step-continue)'] + entries[at:]
                self.assertEqual(self.errors(*added), [])

    def test_a_wrong_entry_fails_at_the_line_to_fix_with_the_link_to_use(self):
        cases = [
            ('missing middle', [FIRST, THIRD], ['7: expected contents link - [...](#receipt-saved)']),
            ('duplicate', [FIRST, FIRST, SECOND, THIRD], ['7: expected contents link - [...](#receipt-saved)']),
            ('out of order', [FIRST, THIRD, SECOND], ['7: expected contents link - [...](#receipt-saved)']),
            ('stale link', [FIRST, SECOND.replace('saved', 'gone'), THIRD],
             ['7: expected contents link - [...](#receipt-saved)']),
            ('extra', [FIRST, SECOND, THIRD, '- [Extra](#fourth)'],
             ['9: extra contents entry; remove it or add its claim']),
            ('missing last', [FIRST, SECOND],
             ['8: add the missing contents entry - [...](#return-review) here, with its label']),
        ]
        for name, entries, expected in cases:
            with self.subTest(name=name):
                self.assertEqual(self.errors('### Tasks', *entries),
                                 [f'contracts/one.md:{line}' for line in expected])
        self.claims = self.claims.replace('## [receipt] Saved', '## [receipt] Sent')
        self.assertEqual(self.errors('### Tasks', FIRST, SECOND, THIRD),
                         ['contracts/one.md:7: expected contents link - [...](#receipt-sent)'])
        result = self.cli('validate')
        self.assertEqual(result.returncode, 1)
        self.assertIn('contracts/one.md:7: expected contents link - [...](#receipt-sent)', result.stderr)
        self.assertNotIn('contract structure valid', result.stdout)

    def test_each_entry_has_a_label_and_belongs_to_a_named_nonempty_group(self):
        shape = "expected '- [Short label](#claim-anchor)'"
        cases = [
            ('no group heading', [FIRST, SECOND, THIRD], '5: put this entry under a task heading'),
            ('empty group', ['### First', '### Next', FIRST, SECOND, THIRD],
             '5: group must have at least one entry'),
            ('blank label', ['### Tasks', '- [ ](#complete_contracts-a-promise)', SECOND, THIRD],
             '6: label must be nonblank'),
            ('empty label', ['### Tasks', '- [](#complete_contracts-a-promise)', SECOND, THIRD],
             '6: label must be nonblank'),
            ('second link in label', ['### Tasks', '- [Read [more](#x)](#complete_contracts-a-promise)', SECOND,
                                      THIRD], '6: label must use plain text or inline code'),
            ('trailing backslash', ['### Tasks', FIRST + '\\', SECOND, THIRD], '6: ' + shape),
            ('text after the link', ['### Tasks', FIRST + ' more', SECOND, THIRD], '6: ' + shape),
            ('another bullet', ['### Tasks', '* ' + FIRST[2:], SECOND, THIRD], '6: ' + shape),
            ('indented item', ['### Tasks', '  ' + FIRST, SECOND, THIRD], '6: ' + shape),
        ]
        for name, entries, expected in cases:
            with self.subTest(name=name):
                self.assertIn('contracts/one.md:' + expected, self.errors(*entries))

    def test_a_list_in_both_forms_fails_at_the_first_entry_in_the_other_form(self):
        cases = [
            (['### Tasks', FIRST, '[2](#receipt-saved). Save a receipt', '[3](#return-review). Review a return'],
             ["7: this contents list is unnumbered; write each entry as '- [Short label](#claim-anchor)'",
              '7: expected contents link - [...](#receipt-saved)']),
            (['### Tasks', NUMBERED + '\\', SECOND, THIRD],
             ["7: this contents list is numbered; write each entry as '[number](#claim-anchor). Short label'",
              '7: expected contents link [2](#receipt-saved)']),
            (['### Start', FIRST, '### More', '[1](#receipt-saved). Save a receipt', THIRD],
             ["8: this contents list is unnumbered; write each entry as '- [Short label](#claim-anchor)'",
              '8: expected contents link - [...](#receipt-saved)']),
            (['### Start', NUMBERED, '### More', SECOND, THIRD],
             ["8: this contents list is numbered; write each entry as '[number](#claim-anchor). Short label'",
              '8: expected contents link [1](#receipt-saved)']),
        ]
        for entries, expected in cases:
            with self.subTest(entries=entries):
                self.assertEqual(self.errors(*entries), ['contracts/one.md:' + error for error in expected])

    def test_a_numbered_list_with_a_malformed_first_entry_stays_numbered(self):
        self.assertEqual(self.errors('### Tasks', '1. Understand the promise', '[2](#receipt-saved). Save a receipt',
                                     '[3](#return-review). Review a return'),
                         ["contracts/one.md:6: expected '[number](#claim-anchor). Short label'",
                          'contracts/one.md:6: expected contents link [1](#complete_contracts-a-promise)'])

    def test_an_unnumbered_list_with_a_malformed_first_entry_stays_unnumbered(self):
        for first in ['-' + FIRST[2:], '1. ' + FIRST[2:]]:
            with self.subTest(first=first):
                self.assertEqual(self.errors('### Tasks', first, SECOND, THIRD), [
                    "contracts/one.md:6: this contents list is unnumbered; write each entry as "
                    "'- [Short label](#claim-anchor)'",
                    'contracts/one.md:6: expected contents link - [...](#complete_contracts-a-promise)'])

    def test_a_malformed_first_entry_leaves_the_form_message_for_a_later_numbered_entry(self):
        form = "this contents list is unnumbered; write each entry as '- [Short label](#claim-anchor)'"
        for first in ['-' + FIRST[2:], '1. ' + FIRST[2:]]:
            with self.subTest(first=first):
                self.assertEqual(self.errors('### Tasks', first, SECOND, '[3](#return-review). Review a return'), [
                    'contracts/one.md:6: ' + form, 'contracts/one.md:8: ' + form,
                    'contracts/one.md:6: expected contents link - [...](#complete_contracts-a-promise)'])
