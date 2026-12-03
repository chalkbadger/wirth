from validator_support import ValidatorTestCase
from wirth.validate import validate


class LinkedEvidenceTests(ValidatorTestCase):
    def setUp(self):
        super().setUp()
        self.file = self.evidence('examples.py', 'def test_first(): pass\n\ndef test_second(): pass\n')
        self.items = (
            '- I check the first example. [View test](../tests/complete_contracts/examples.py#L1 "examples.py::test_first")\n'
            '- I check `another` example. [View test](../tests/complete_contracts/examples.py#L3 "examples.py::test_second")\n'
        )
        self.write(self.text + self.items)

    def test_linked_and_plain_citations_pass_together(self):
        result = self.cli('validate')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('contract structure valid', result.stdout)

    def test_renaming_either_linked_test_reports_the_missing_name(self):
        before = self.file.read_text()
        for line, name in ((7, 'test_first'), (8, 'test_second')):
            with self.subTest(name=name):
                self.file.write_text(before.replace(name, 'test_renamed'))
                self.assertEqual(validate(), [
                    f"contracts/one.md:{line}: test {name!r} is not defined in tests/complete_contracts/examples.py"
                ])

    def test_link_to_another_function_or_file_names_the_line_to_fix(self):
        self.evidence('neighbor.py', self.file.read_text())
        for target in ('examples.py#L1', 'examples.py#L2', 'examples.py#L4', 'neighbor.py#L3'):
            with self.subTest(target=target):
                self.write(self.text + self.items.replace('examples.py#L3', target))
                self.assertEqual(validate(), [
                    'contracts/one.md:8: View test link must open the line defining '
                    "'test_second' in tests/complete_contracts/examples.py"
                ])
