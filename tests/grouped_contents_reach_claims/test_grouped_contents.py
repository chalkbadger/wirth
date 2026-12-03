from wirth.validate import validate
from validator_support import ValidatorTestCase


FIRST = '[1](#complete_contracts-a-promise). Understand the promise'
SECOND = '[2](#receipt-saved). Save a receipt'
THIRD = '[3](#return-review). Review a return'


class GroupedContentsTests(ValidatorTestCase):
    def setUp(self):
        super().setUp()
        self.claims = (self.text.split('\n', 2)[2] + self.claim('receipt', 'Saved')
                       + self.claim('return', 'Review'))

    def contract(self, *contents):
        return '# Local contract\n\n## Contents\n\n' + '\n'.join(contents) + '\n\n' + self.claims

    def test_follow_numbers_within_groups_with_my_own_labels(self):
        for group, label in [('Start here', 'Use `--agent`'), ('Share & verify', 'Review a scan/report')]:
            with self.subTest(group=group, label=label):
                first = FIRST.replace('Understand the promise', label)
                self.write(self.contract('### ' + group, first + '\\', SECOND, '', '### Next steps', THIRD.replace('[3]', '[1]')))
                result = self.cli('validate')
                self.assertEqual((result.returncode, result.stderr), (0, ''))
                self.assertIn('contract structure valid', result.stdout)

    def test_adding_a_claim_to_one_group_leaves_later_groups_unchanged(self):
        later = ['### Receipts', SECOND.replace('[2]', '[1]'), '### Returns', THIRD.replace('[3]', '[1]')]
        self.write(self.contract('### Start', FIRST, *later))
        self.assertEqual(validate(), [])

        extra = self.claim('next_step', 'Continue')
        self.claims = self.claims.replace('## [receipt]', extra + '## [receipt]')
        self.write(self.contract('### Start', FIRST, '[2](#next_step-continue). Continue', *later))
        self.assertEqual(validate(), [])

    def test_incorrect_number_or_destination_identifies_the_entry_to_fix(self):
        cases = [
            ('starts at two', [FIRST.replace('[1]', '[2]'), SECOND, THIRD], 6, '[1](#complete_contracts-a-promise)'),
            ('continues across groups', [FIRST, '### More', SECOND, THIRD], 8, '[1](#receipt-saved)'),
            ('repeats within next group', [FIRST, '### More', SECOND.replace('[2]', '[1]'),
                                           THIRD.replace('[3]', '[1]')], 9, '[2](#return-review)'),
            ('wrong destination after reset', [FIRST, '### More', THIRD.replace('[3]', '[1]'),
                                                SECOND], 8, '[1](#receipt-saved)'),
            ('missing middle', [FIRST, THIRD], 7, '[2](#receipt-saved)'),
            ('duplicate', [FIRST, FIRST, SECOND, THIRD], 7, '[2](#receipt-saved)'),
            ('out of order', [FIRST, SECOND.replace('receipt-saved', 'return-review'), THIRD], 7, '[2](#receipt-saved)'),
            ('broken target', [FIRST, SECOND.replace('saved', 'gone'), THIRD], 7, '[2](#receipt-saved)'),
            ('extra', [FIRST, SECOND, THIRD, '[4](#fourth). Extra'], 9, 'extra contents entry'),
        ]
        for name, entries, line, expected in cases:
            with self.subTest(name=name):
                self.write(self.contract('### Tasks', *entries))
                self.assert_failure(expected, line=line)
        self.write(self.contract('### Tasks', FIRST, SECOND, THIRD).replace('## [receipt] Saved', '## [receipt] Sent'))
        self.assert_failure('[2](#receipt-sent)', line=7)

    def test_missing_final_entry_names_the_destination_at_the_insertion_line(self):
        self.write(self.contract('### Tasks', FIRST, SECOND))
        self.assert_standalone_errors(self.cli('validate'), [
            'contracts/one.md:8: add the missing contents entry [3](#return-review) here, followed by its label'])

    def test_missing_final_entry_uses_the_next_number_in_its_group(self):
        self.write(self.contract('### Tasks', FIRST, '### More', SECOND.replace('[2]', '[1]')))
        self.assert_standalone_errors(self.cli('validate'), [
            'contracts/one.md:9: add the missing contents entry [2](#return-review) here, followed by its label'])

    def test_each_entry_has_a_label_and_belongs_to_a_named_nonempty_group(self):
        cases = [
            ('no group heading', [FIRST, SECOND, THIRD], 5, 'under a task heading'),
            ('unnamed group', ['###', FIRST, SECOND, THIRD], 5, 'task heading must be nonblank'),
            ('empty rendered heading', ['### ###', FIRST, SECOND, THIRD], 5, 'task heading must be nonblank'),
            ('empty first group', ['### First', '### Next', FIRST, SECOND, THIRD], 5, 'group must have at least one entry'),
            ('empty last group', ['### Tasks', FIRST, SECOND, THIRD, '### Empty'], 9, 'group must have at least one entry'),
            ('empty contents', [], 3, 'contents must have at least one task group'),
            ('blank label', ['### Tasks', FIRST.split('. ')[0] + '. ', SECOND, THIRD], 6, 'label must be nonblank'),
            ('only a line break', ['### Tasks', FIRST.split('. ')[0] + '. \\', SECOND, THIRD], 6, 'label must be nonblank'),
            ('whole label linked', ['### Tasks', '[1. Read](#complete_contracts-a-promise)', SECOND, THIRD], 6,
             '[number](#claim-anchor). Short label'),
            ('second link in label', ['### Tasks', FIRST + ' [more](#return-review)', SECOND, THIRD], 6,
             'label'),
        ]
        for name, entries, line, expected in cases:
            with self.subTest(name=name):
                self.write(self.contract(*entries))
                self.assert_failure(expected, line=line)

    def test_a_task_heading_can_take_a_claims_anchor(self):
        # GitHub's recorded heading collision is cited in the classic index's test_anchors.py.
        # Closing hashes: https://github.github.com/gfm/#atx-headings
        # Unicode: https://github.com/Flet/github-slugger/blob/3461c4350868329c8530904d170358bca1d31448/script/generate-regex.js
        suffix = SECOND.replace('saved)', 'saved-1)')
        for task, link in [('Receipt saved', suffix), ('Receipt saved ###', suffix),
                           ('Recei\u0301pt saved', SECOND), ('Receipt saved²', suffix),
                           ('Receipt savedⓐ', SECOND), ('Receipt saved🅰', SECOND)]:
            with self.subTest(task=task):
                self.write(self.contract('### ' + task, FIRST, link, THIRD))
                self.assertEqual(validate(), [])
        self.write(self.contract('### Receipt saved', FIRST, SECOND, THIRD))
        self.assert_failure('[2](#receipt-saved-1)', line=7)
