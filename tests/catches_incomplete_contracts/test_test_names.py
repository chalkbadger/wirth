from wirth.validate import validate
from validator_support import ValidatorTestCase


class TestNameTests(ValidatorTestCase):
    def test_python_test_needs_a_def_at_any_indentation(self):
        for content in ['def test_observation():\n',
                        'class Tests:\n    def test_observation(self):\n        pass\n',
                        'class Tests:\n\tdef test_observation(self):\n',
                        'import x\r\ndef test_observation():\r\n',
                        'import x\rdef test_observation():\r',
                        '\ufeffdef test_observation():\n',
                        'async def test_observation():\n',
                        # Generic header reported by @oppo2357: https://github.com/chalkbadger/wirth/issues/29#issuecomment-6999146504
                        'def test_observation[T](items: list[T]):\n    pass\n',
                        'def test_observation[T: int](item: T):\n    pass\n',
                        'class Tests:\n    def test_observation[T](self, item: T):\n        pass\n',
                        'async def test_observation[T](item: T):\n    pass\n',
                        '"""Example:\ndef test_observation(): pass\n"""\ndef test_observation(): pass\n',
                        'def test_observation():\n    pass\nexample = """unfinished\n']:
            with self.subTest(content=content):
                (self.folder / 'check.py').write_bytes(content.encode('utf-8'))
                self.assertEqual(validate(), [])

    def test_python_test_without_its_def_fails(self):
        for content in ['', 'test_observation()\n', '# def test_observation():\n',
                        'test_observation[0] = 1\n', 'test_observation = make_test()\n', 'def test_observation_extra():\n',
                        'def my_test_observation():\n', 'x = "def test_observation()"\n',
                        'def test_observation\n', 'class test_observation:\n',
                        # Quoted header reported by @Thalassa09: https://github.com/chalkbadger/wirth/issues/29#issuecomment-6997492748
                        'TEMPLATE = """\ndef test_observation():\n    pass\n"""\n',
                        "'''Example method:\n    async def test_observation(self):\n        pass\n'''\n",
                        'example = "Continued string:\\\ndef test_observation():\\\n"\n',
                        'example = f"""Example {2 + 2}:\ndef test_observation():\n    pass\n"""\n']:
            with self.subTest(content=content):
                self.evidence('check.py', content)
                self.assertCountEqual(validate(), [
                    "contracts/one.md:6: test 'test_observation' is not defined in tests/complete_contracts/check.py"])

    def test_other_files_need_the_name_as_a_whole_word(self):
        self.write_check('checks/delivery.test.ts')
        for content, defined in [('it("sends", test_observation);\n', True),
                                 ('test_observation\n', True), ('(test_observation)', True),
                                 ('', False), ('test_observations()\n', False),
                                 ('my_test_observation\n', False), ('test_observation1\n', False),
                                 ('Test_Observation\n', False)]:
            with self.subTest(content=content):
                self.evidence('checks/delivery.test.ts', content)
                self.assertCountEqual(validate(), [] if defined else [
                    "contracts/one.md:6: test 'test_observation' is not defined in tests/complete_contracts/checks/delivery.test.ts"])

    def test_each_item_is_checked_against_its_own_file(self):
        self.evidence('other.py', 'def test_other():\n    pass\n')
        self.write(self.text + '- Second `check.py::test_other`\n'
                   '- Third `other.py::test_other`\n- Fourth `other.py::test_observation`\n')
        self.assertCountEqual(validate(), [
            "contracts/one.md:7: test 'test_other' is not defined in tests/complete_contracts/check.py",
            "contracts/one.md:9: test 'test_observation' is not defined in tests/complete_contracts/other.py"])

    def test_renamed_test_is_named_with_its_line(self):
        self.evidence('check.py', 'def test_renamed_observation():\n    pass\n')
        result = self.cli('validate')
        self.assert_standalone_errors(result, [
            "contracts/one.md:6: test 'test_observation' is not defined in tests/complete_contracts/check.py"])
