from validator_support import ValidatorTestCase


class CommandErrorTests(ValidatorTestCase):
    def test_invalid_content_reports_lines_without_success(self):
        self.write(self.text.replace('A promise', '').replace('An observation', ''))
        result = self.cli('validate')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '')
        self.assert_standalone_errors(result, [
            'contracts/one.md:3: claim must be nonblank',
            'contracts/one.md:6: evidence result must be nonblank'])

    def test_unknown_command_and_option_show_usage(self):
        for args in [(), ('unknown',), ('validate', '--validate-only')]:
            with self.subTest(args=args):
                result = self.cli(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, '')
                self.assertIn('usage:', result.stderr)
