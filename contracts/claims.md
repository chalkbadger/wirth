# Wirth

## Contents

### Get started

[1](#installs_with_python_39-i-can-install-wirth-with-python-39-and-validate-my-project). Install Wirth with Python 3.9

### Check a contract

[1](#a_pass_means_well_formed_only-when-wirth-validate-says-my-contract-has-the-required-structure-i-still-need-to-run-the-tests-and-judge-whether-they-support-my-claims). Understand what a pass means\
[2](#catches_incomplete_contracts-when-i-run-wirth-validate-on-an-incomplete-contract-or-one-that-cites-a-missing-test-the-command-fails). Find missing contract details or tests\
[3](#rejects_anything_unexpected-when-i-put-something-validation-does-not-recognize-in-a-contract-or-in-contracts-it-fails-instead-of-ignoring-it). Spot unsupported files or Markdown\
[4](#failures_say_what_to_fix-when-validation-fails-i-see-every-problem-with-its-file-and-line-and-the-command-exits-unsuccessfully). Find the line to fix\
[5](#newly_skipped_python_tests-when-i-compare-my-change-with-a-base-revision-i-see-which-python-tests-it-newly-skips). Find tests my change skips\
[6](#default_skip_comparison-when-i-validate-my-project-i-see-which-changes-wirth-checked-for-newly-skipped-tests). Understand what ordinary validation compares\
[7](#cited_tests_passed-when-i-check-my-test-reports-i-see-whether-every-cited-test-ran-and-passed). Check results for my cited tests

### Organize a contract

[1](#contents_list_matches_claims-when-my-full-sentence-contents-list-is-out-of-date-i-see-how-to-fix-it). Link the full claim sentences\
[2](#grouped_contents_reach_claims-i-can-group-claims-by-task-and-put-my-own-label-beside-each-numbered-link). Group short labels by task\
[3](#unnumbered_contents_add_one_line-i-can-list-each-tasks-claims-without-numbers-so-adding-a-claim-adds-one-contents-line). Leave numbers out of grouped contents\
[4](#evidence_groups_are_checked-when-i-sort-a-claims-evidence-under-group-headings-wirth-validate-fails-unless-every-result-is-in-a-group-and-every-group-has-a-unique-name-and-evidence). Group evidence by topic\
[5](#linked_evidence_opens_test-when-i-link-an-example-to-its-test-i-can-check-that-the-link-opens-the-line-i-cited). Link an example to its test\
[6](#hidden_test_references-when-i-link-a-groups-test-files-once-under-its-heading-i-can-hide-each-results-test-reference-and-wirth-still-checks-it). Hide test references under linked files

## [installs_with_python_39] I can install Wirth with Python 3.9 and validate my project.
Issue: https://github.com/chalkbadger/wirth/issues/55
Tests: [tests/installs_with_python_39/](../tests/installs_with_python_39/)

- When I install Wirth with Apple's Python 3.9 and run `wirth validate` in my project, I see `contract structure valid`. `test_install.sh::test_installed_command_checks_the_project`

## [a_pass_means_well_formed_only] When `wirth validate` says my contract has the required structure, I still need to run the tests and judge whether they support my claims.
Issue: https://github.com/chalkbadger/wirth/issues/1
Tests: [tests/a_pass_means_well_formed_only/](../tests/a_pass_means_well_formed_only/)

- When I validate a standalone folder containing a failing test, Wirth reports valid contract structure and an omitted skip comparison without executing the file. [View test](../tests/a_pass_means_well_formed_only/test_validation_result.py#L6 "test_validation_result.py::test_valid_cli_is_structure_only_and_does_not_execute")
- When I cite a binary file that contains `test_observation` as a whole word, Wirth accepts the reference even though the file has no tests. [View test](../tests/a_pass_means_well_formed_only/test_validation_result.py#L22 "test_validation_result.py::test_referenced_file_need_not_be_a_check_or_readable_text")

## [catches_incomplete_contracts] When I run `wirth validate` on an incomplete contract or one that cites a missing test, the command fails.
Issue: https://github.com/chalkbadger/wirth/issues/1
Tests: [tests/catches_incomplete_contracts/](../tests/catches_incomplete_contracts/)

### Which contract files Wirth checks

- I run it from my project root, and it checks the contracts in `contracts/`. `test_current_contract_set.py::test_command_finds_contracts_in_the_project_contracts_folder`
- I have several contracts, and every one is checked. `test_current_contract_set.py::test_every_current_contract_is_checked`
- I run it in a subfolder of a repository, and it does not use the contracts of a parent folder. `test_current_contract_set.py::test_parent_contracts_are_not_discovered`
- I keep a README and a nested `contracts/` folder in my project, and neither is read as a contract. `test_current_contract_set.py::test_root_readme_and_nested_contracts_are_not_discovered`
- I edit a committed contract without committing, and the result follows the edited text. `test_current_contract_set.py::test_uncommitted_edits_follow_current_content_in_both_directions`
- I add a contract without committing it, and it is checked. `test_current_contract_set.py::test_untracked_invalid_contract_is_checked`
- I delete my only contract, and it reports that no contracts were found. `test_current_contract_set.py::test_deleting_last_committed_contract_reports_empty`

### Required parts and line endings

- I write several claims, each with its Issue, Tests and evidence lines, and it passes. `test_content.py::test_multiple_claims_and_evidence`
- I leave out the title, a claim, its text, an Issue URL, a Tests link or a result, and it fails at that line. `test_content.py::test_required_content`
- I leave a claim without evidence before the next claim, and it fails at the empty claim. `test_content.py::test_empty_claim_before_another_claim_fails`
- I save a contract with Windows or old Mac line endings, or without a final newline, and it passes. `test_content.py::test_byte_written_line_endings_and_no_final_newline_pass`

### Claim IDs

- I reuse a claim ID in another contract file, and it fails, naming where the ID was first used, because each claim has its own tests folder. `test_claim_ids.py::test_same_id_in_different_contracts_fails`
- I repeat a claim ID within one contract, even with another claim between, and it fails at the repeat. `test_claim_ids.py::test_duplicate_ids_fail_even_when_separated_by_another_claim`
- I leave a claim ID empty, or use anything but lowercase letters, digits, `_` and `-` after a letter or digit, and it fails. `test_claim_ids.py::test_missing_invalid_and_uppercase_claim_ids_fail`
- I start a claim ID with a digit, and it passes. `test_claim_ids.py::test_digit_initial_claim_id_passes`

### Issue and Tests lines

- I put an `Issue:` line and then a `Tests:` line directly under each claim heading, citing a different issue per claim, and it passes. `test_issue_links.py::test_each_claim_cites_its_own_issue`
- I leave out either line, swap them or move one lower, and it fails at the claim heading. `test_issue_links.py::test_issue_then_tests_lines_directly_follow_each_claim_heading`
- I write an Issue line that is not an `https://github.com/<owner>/<repo>/issues/<positive integer>` URL, and it fails. `test_issue_links.py::test_issue_url_format`
- I link an issue in a repository with capitals or dots in its name, and it passes. `test_issue_links.py::test_mixed_case_dotted_repository_and_multiple_digits_pass`

### Links to tests folders

- I link a tests folder that does not exist, or a file, and it fails at the Tests line. `test_check_references.py::test_tests_folder_must_be_an_existing_directory`
- I write a tests folder link whose target is not `../` followed by the displayed path, and it fails. `test_check_references.py::test_tests_folder_link_target_is_exactly_parent_then_displayed_path`
- I write the tests folder path without a final `/`, and it fails. `test_check_references.py::test_tests_folder_path_ends_with_a_slash`
- I name the tests folder after the claim ID under any parent folder, and it passes; I name it anything else, even a name that only starts or ends with the ID, and it fails, naming both. `test_check_references.py::test_tests_folder_is_named_after_the_claim_id`
- I put the tests folder under a hidden folder or one whose name breaks the naming rule, and it fails, naming that folder. `test_check_references.py::test_tests_folder_path_follows_the_naming_rule`

### How to cite a test

- I end each result with `file::test_name`, the file relative to the tests folder, and it passes. `test_evidence_items.py::test_items_name_a_file_in_the_tests_folder_and_a_test`
- When I type a test citation as plain text, Wirth points to that line and shows me how to write the citation in backticks. `test_evidence_items.py::test_item_must_end_with_a_test_code_span`
- I give a test name without its file, and it tells me to write `file::test_name`. `test_evidence_items.py::test_test_must_name_its_file_and_test`
- I cite a test file without an extension, visibly or in a hidden reference, and it fails at that line, telling me to write `file.ext::test_name`. `test_evidence_items.py::test_test_file_must_have_an_extension`
- I give a test name that does not match `[A-Za-z_][A-Za-z0-9_]*`, and it fails, showing that rule. `test_evidence_items.py::test_test_name_must_be_an_identifier`
- I paste a test with its class, as pytest prints it, and it tells me to drop the class. `test_evidence_items.py::test_test_name_without_its_class`
- I cite one test for two results under a claim, and it passes, because one test can check several results. `test_evidence_items.py::test_one_test_may_prove_several_results`

### Paths to cited test files

- I point a test file outside the tests folder with `..` or an absolute path, and it fails. `test_evidence_items.py::test_item_file_stays_inside_the_tests_folder`
- I break a claim's tests folder link, and I see only that error, even when an earlier claim's folder holds the cited file; a missing test file gives only its own error. `test_evidence_items.py::test_items_under_a_failed_tests_folder_report_only_its_error`
- I cite a test file that does not exist, or a folder, and it fails at that line. `test_check_references.py::test_references_require_existing_regular_files`
- I cite a test file nested several folders deep, and it passes. `test_check_references.py::test_nested_regular_evidence_file_passes`
- I write a path that treats a file as a folder, and it fails. `test_check_references.py::test_regular_file_cannot_be_a_directory_component`

### File names and spelling

- I name each path segment to match `[A-Za-z0-9]+([._-][A-Za-z0-9]+)*`, with the file's extension last, and it passes. `test_names.py::test_evidence_segments_accept_ascii_alphanumerics_and_single_internal_separators`
- I name contract files by the same rule, and they pass. `test_names.py::test_contract_filenames_accept_ascii_alphanumerics_and_single_internal_separators`
- I use a path segment that breaks the rule, such as `.github` or `.gitignore`, and it fails, naming that segment. `test_names.py::test_evidence_rejects_invalid_segments_and_names_each_segment`
- I write an empty, `.` or `..` path segment, or an absolute path, and it fails. `test_names.py::test_evidence_rejects_empty_and_dot_segments`
- I give a contract file a name that breaks the rule, and it fails, naming the file. `test_names.py::test_contract_filenames_reject_invalid_names_and_identify_them`
- I cite `.gitignore`, and the command fails without reporting success. `test_names.py::test_invalid_name_has_command_failure_without_false_success`
- On a filesystem that ignores case, I spell a test path in the wrong case, and it fails. `test_path_spelling.py::test_wrong_case_is_rejected_on_a_filesystem_that_accepts_it`
- On a filesystem that ignores case, I name the folder `Contracts`, and it fails. `test_path_spelling.py::test_discovery_directory_spelling_is_exact_when_filesystem_ignores_case`
- I spell a path differently from the entry its folder lists, and it fails, naming that entry. `test_path_spelling.py::test_exact_membership_with_controlled_directory_listings`

### Finding a named test

- When I cite an ordinary or generic Python function or method, Wirth accepts its `def` or `async def` header as soon as Python reads it. `test_test_names.py::test_python_test_needs_a_def_at_any_indentation`
- When my Python file only quotes, calls or assigns the cited name, or defines a longer name, Wirth reports the test missing. `test_test_names.py::test_python_test_without_its_def_fails`
- I cite a test in a file that is not Python, and it passes only if the name appears there as a whole word. `test_test_names.py::test_other_files_need_the_name_as_a_whole_word`
- I cite tests in two files, and each name is looked up in its own file. `test_test_names.py::test_each_item_is_checked_against_its_own_file`
- I run `wirth validate` on a contract whose test was renamed, and it names the missing test and its line. `test_test_names.py::test_renamed_test_is_named_with_its_line`

### Wording of titles, claims and results

- I write titles, claims and results using ASCII letters, digits, spaces, `. , ; : ' " ( ) ? ! -` and nonempty printable ASCII code spans, and they pass. `test_plain_text.py::test_ascii_words_punctuation_and_code_spans_pass`
- I use any other character outside a code span, an unpaired backtick, no letter or digit at all, or `www.` outside a code span, and it fails at that line. The one exception is an issue link in a result, below. `test_plain_text.py::test_title_claim_and_result_follow_the_ascii_rule`
- I put an issue link such as `([#123](https://github.com/<owner>/<repo>/issues/123))` before a result's test, and I see `contract structure valid`. `test_plain_text.py::test_issue_link_before_the_test_reference`
- I write a result whose only words are an issue link, and I see at that line that the result needs words besides the issue link. `test_plain_text.py::test_a_result_that_is_only_an_issue_link_needs_words`
- I write a claim heading with only its ID, and it reports that the claim is blank. `test_plain_text.py::test_bare_claim_heading_reports_blank_text_cleanly`

## [rejects_anything_unexpected] When I put something validation does not recognize in a contract or in `contracts/`, it fails instead of ignoring it.
Issue: https://github.com/chalkbadger/wirth/issues/1
Tests: [tests/rejects_anything_unexpected/](../tests/rejects_anything_unexpected/)

- I break the brackets of a Tests line, or add text after it, and it fails at that line. `test_markdown_structure.py::test_tests_line_delimiters_are_required`
- I add notes, another title, a stray Issue or Tests line, a code fence or another kind of bullet, and it fails at that line. `test_markdown_structure.py::test_unrecognized_content_is_not_silently_ignored`
- I indent a claim heading, Issue line, Tests line or result, and it fails. `test_markdown_structure.py::test_indented_headings_claim_lines_and_items_fail`
- I leave a line holding whitespace other than spaces and tabs, and it fails. `test_markdown_structure.py::test_only_spaces_and_tabs_are_blank_lines`
- I put evidence before any claim, and it fails. `test_markdown_structure.py::test_evidence_before_first_claim_fails`
- I put a folder with a hidden name in `contracts/`, and it fails. `test_contract_inputs.py::test_invalid_contract_name_on_a_directory_fails`
- I make a contract a folder, and it fails. `test_contract_inputs.py::test_contract_files_must_not_be_directories`
- I put something other than a `.md` file in `contracts/`, and it fails. `test_contract_inputs.py::test_unexpected_entries_are_reported`
- I make `contracts/` a file, and it fails. `test_contract_inputs.py::test_discovery_directory_that_is_a_file_fails`

## [failures_say_what_to_fix] When validation fails, I see every problem with its file and line, and the command exits unsuccessfully.
Issue: https://github.com/chalkbadger/wirth/issues/1
Tests: [tests/failures_say_what_to_fix/](../tests/failures_say_what_to_fix/)

### Command errors and exit status

- I run `wirth validate` on a broken contract, and it exits nonzero, prints each problem with its line and prints no success message. `test_command_errors.py::test_invalid_content_reports_lines_without_success`
- I run it with no command, another command or an unknown option, and it prints usage and exits nonzero. `test_command_errors.py::test_unknown_command_and_option_show_usage`

### Errors across claims and contracts

- I break two contracts, and I see the errors of both. `test_input_errors.py::test_errors_are_preserved_across_fields_and_contracts`
- I break the title, and I still see the errors after it. `test_input_errors.py::test_bad_title_does_not_hide_later_errors`
- I leave out a claim's Issue line, and I still see the claim and its errors. `test_input_errors.py::test_missing_issue_does_not_hide_claim_or_its_errors`
- I give a contract an invalid file name, and I still see the errors inside it and in other contracts. `test_input_errors.py::test_invalid_contract_filename_preserves_content_errors`
- I put an unexpected entry in `contracts/`, and I still see the errors in the next contract. `test_input_errors.py::test_entry_failures_retain_later_contract_errors`
- I cite a test path with a colon and parentheses next to a bad result, and I see an error for each. `test_input_errors.py::test_evidence_name_delimiters_do_not_hide_independent_result_errors`
- I cite an invalid test path next to a blank result, and I see both errors and no missing-evidence error. `test_input_errors.py::test_invalid_evidence_name_preserves_result_error_without_missing_evidence`
- I break a test reference and its result, and I still see a later claim's errors. `test_input_errors.py::test_evidence_errors_retain_later_claim_errors`
- I write a result without a test, and I still see a later claim's errors. `test_input_errors.py::test_malformed_evidence_retains_later_claim_and_reference_errors`

### Unreadable files and missing contracts

- I save a contract that is not UTF-8, and the error names that file. `test_input_errors.py::test_invalid_utf8_names_contract`
- I run it when one contract cannot be read, and I see that file named while the others are still checked. `test_input_errors.py::test_unreadable_contract_names_file_and_other_contract_is_checked`
- I run it when a cited test file cannot be read, and I see the line that cites it while the other contracts are still checked. `test_input_errors.py::test_unreadable_evidence_file_names_its_line_and_other_contract_is_checked`
- When Python stops before it can check my test reference, I see which test and file Wirth could not check, along with independent contract errors. `test_input_errors.py::test_python_source_that_cannot_be_checked_names_the_test_and_file`
- I run it when a folder on a test path cannot be listed, and I see that at its line along with other contracts' errors. `test_input_errors.py::test_denied_evidence_listing_retains_other_contract_error`
- I have no contracts, or no `contracts/` folder, and it reports that none were found instead of passing. `test_input_errors.py::test_no_contracts_missing_or_empty_directory`
- I run it when `contracts/` cannot be read, and it says it cannot discover the folder. `test_input_errors.py::test_unreadable_contracts_directory_is_reported`

### Errors after a missing title

- I leave out the title, and I see one error, at the first claim in its place. `test_recovery.py::test_missing_title_reports_only_title_at_first_claim`
- I start with a blank claim, and I also see that the claim is blank. `test_recovery.py::test_first_blank_claim_retains_its_own_error`
- I start with a top-level Issue line where the title belongs, and I see both errors and the claim's own. `test_recovery.py::test_file_level_issue_in_title_position_is_reported`
- I leave out the title and leave the first of two claims without evidence, and I see both. `test_recovery.py::test_nonfinal_claim_without_evidence_is_reported_after_missing_title`
- I leave out the opening lines before a claim without evidence, and I still see that it has no evidence. `test_recovery.py::test_missing_evidence_survives_each_opening_recovery`
- I run `wirth validate` on a contract missing its title, and it prints the later errors too. `test_recovery.py::test_command_retains_later_errors_after_missing_title`

### Errors around a malformed claim heading

- I write a malformed claim heading, and I see one format error, without missing-evidence, Issue or Tests errors. `test_recovery.py::test_malformed_heading_has_no_missing_evidence_or_issue_cascade`
- I write a malformed heading, and I still see the errors before it. `test_recovery.py::test_malformed_heading_keeps_earlier_errors`
- I write evidence right after a malformed heading, and I still see the evidence errors. `test_recovery.py::test_evidence_directly_after_malformed_heading_keeps_its_errors`
- I leave a well-formed claim without evidence after a malformed one, and I see that it has no evidence. `test_recovery.py::test_missing_evidence_is_retained_for_parsed_claims`

### Blank lines between contract entries

- I start with a claim and leave blank lines, and I still see the later claim and result errors. `test_recovery.py::test_later_errors_survive_first_claim_recovery_and_blank_lines`
- I write a malformed heading and blank lines, and I still see the later errors. `test_recovery.py::test_later_errors_survive_malformed_heading_and_blank_lines`
- I leave blank lines between every part of a valid contract, and it passes. `test_recovery.py::test_valid_contract_with_blank_lines_passes`

## [newly_skipped_python_tests] When I compare my change with a base revision, I see which Python tests it newly skips.
Issue: https://github.com/chalkbadger/wirth/issues/57
Tests: [tests/newly_skipped_python_tests/](../tests/newly_skipped_python_tests/)

- When I skip six uncited tests with Python decorators on tests and classes, one run lists all six names with the file and line of the decorator. `test_skips.py::test_six_newly_disabled_tests_include_class_methods_and_untracked_files`
- When I keep or remove old skips and add only comments, strings, conditional markers or an ignored file, I see a successful comparison. `test_skips.py::test_existing_skips_removed_skips_and_lookalikes_do_not_fail`
- When I compare uncommitted edits with two different commits, each result lists just the tests newly skipped since that commit. `test_skips.py::test_current_tree_is_compared_to_the_requested_commit`
- When my contract has an error and my change skips a test, the command exits unsuccessfully and shows both problems. `test_skips.py::test_new_skip_and_contract_error_are_both_reported`
- When I name a missing base, the command exits unsuccessfully and names that revision. `test_skips.py::test_missing_base_names_the_revision`
- When changed Python files cannot be inspected, I see which files prevented comparison alongside new skips in other files. `test_skips.py::test_uninspectable_python_files_are_named_and_other_files_are_checked`
- When I skip a derived test class, I see its inherited test names or which base class prevented Wirth from identifying them. `test_skips.py::test_class_skip_identifies_inherited_tests_and_uninspectable_bases`
- When I rename a file with Git and leave its skipped test unchanged, the comparison succeeds. `test_skips.py::test_moving_a_file_preserves_an_existing_skip`
- When I move an unchanged skipped test before staging, I see no new skip for the move and still see other newly skipped tests and extra copies. `test_skips.py::test_unstaged_moves_preserve_skips_without_hiding_new_copies`
- When I skip the sole `runTest` on a unittest test case, Wirth reports it whether I decorate the class or its method. `test_skips.py::test_unittest_runTest_is_checked_only_when_the_loader_selects_it`
- When two classes use the same test name and my change skips the second one, Wirth identifies the second class and its method. `test_skips.py::test_same_method_name_in_two_classes_preserves_the_new_skip`

## [default_skip_comparison] When I validate my project, I see which changes Wirth checked for newly skipped tests.
Issue: https://github.com/chalkbadger/wirth/issues/57
Tests: [tests/default_skip_comparison/](../tests/default_skip_comparison/)

- When my edits skip six uncited tests and break a contract, ordinary validation lists all six decorator locations and the contract error. `test_default.py::test_default_reports_all_six_uncited_skips_and_contract_errors`
- When I validate locally, the output identifies the available target branch and commit or says it checked only pending edits. `test_default.py::test_default_target_order_and_pending_only_fallback`
- When I validate a PR head, or its test merge after the target branch has moved on, I see only the skips my PR introduces. `test_default.py::test_pr_head_and_test_merge_compare_only_the_candidate_changes`
- When my PR checkout lacks the target branch as `origin/<target>`, validation exits unsuccessfully and tells me to fetch it. `test_default.py::test_pr_without_the_fetched_target_branch_fails`
- When I validate a GitHub Actions PR ref without `GITHUB_BASE_REF`, validation fails and names the missing variable. `test_default.py::test_pr_review_without_target_branch_name_fails`
- When I explicitly omit the skip check, the command says so and still reports contract errors. `test_default.py::test_opt_out_keeps_contract_errors_and_conflicts_with_an_explicit_base`
- When my Git checkout is empty or broken, ordinary validation tells me why it cannot compare my changes. `test_default.py::test_unborn_or_broken_repository_does_not_silently_omit_the_check`
- When my standalone contract is invalid, I see the omitted skip comparison before its ordinary errors. `test_default.py::test_invalid_standalone_contract_names_the_omitted_comparison_first`
- When my shallow PR checkout has `origin/<target>` but lacks common history with it, validation fails and tells me to fetch that history. `test_default.py::test_shallow_pr_with_fetched_target_requires_common_history`

## [cited_tests_passed] When I check my test reports, I see whether every cited test ran and passed.
Issue: https://github.com/chalkbadger/wirth/issues/17
Tests: [tests/cited_tests_passed/](../tests/cited_tests_passed/)

- I supply two reports with a pass on one platform and a skip on another, and I see a count of two distinct cited tests with a reminder that evidence adequacy was not assessed. `test_reports.py::test_pass_and_skip_count_distinct_cited_tests`
- A same-named test passes in a different file and another cited test is skipped, and I see both citations at their contract lines with the reason each did not pass. `test_reports.py::test_all_missing_and_skipped_citations_identified_by_line`
- Two tests share a file and name, and I see the citation whose execution the report cannot distinguish. `test_reports.py::test_same_named_test_in_another_class_cannot_cover_a_citation`
- When a report says my Python test passed but the file only quotes its definition, I see the missing test. `test_reports.py::test_report_pass_requires_one_real_definition`
- My report marks the cited test as disabled, and the check names it as skipped. `test_reports.py::test_explicit_nonexecution_does_not_supply_a_pass`
- I supply a pass and a failure or error for the same test, and the check fails with that test and its outcome. `test_reports.py::test_failure_or_error_anywhere_overrides_a_pass`
- When the reported parameter cases for my cited Python test pass, I see one cited test passed. `test_reports.py::test_parameterized_pass_counts_once_and_skip_only_cannot_pass`
- When the report contains only skipped parameter cases for my cited test, I see the citation marked skipped. `test_reports.py::test_parameterized_pass_counts_once_and_skip_only_cannot_pass`
- When another report has a pass for my cited Python test, I still see the full name and outcome of its failed or errored parameter case at the citation. `test_reports.py::test_parameterized_failure_or_error_blocks_a_plain_pass`
- If a failed parameter case is for another test name or file, I still see my passing test counted. `test_reports.py::test_unrelated_parameterized_failures_do_not_affect_a_citation`
- When a failed or errored parameter case has my test name but no file path, the check names the report and case and withholds a pass. `test_reports.py::test_parameterized_failure_without_a_file_path_blocks_a_plain_pass`
- I add a report Wirth cannot read as JUnit XML with test file paths, and the check fails naming that report. `test_reports.py::test_bad_report_named_even_with_a_complete_passing_report`
- Another report records a failure under the cited name without its file path, and I see which result prevents a pass. `test_reports.py::test_unattributable_failure_cannot_be_hidden_by_a_cited_pass`
- I check a broken contract with a missing report, and I see only the same contract and citation errors as in validation. `test_reports.py::test_contract_errors_precede_report_assessment`
- I run `wirth check` without reports, and the usage error tells me to supply a report. `test_reports.py::test_no_reports_names_required_input_in_usage_error`

## [contents_list_matches_claims] When my full-sentence contents list is out of date, I see how to fix it.
Issue: https://github.com/chalkbadger/wirth/issues/38
Tests: [tests/contents_list_matches_claims/](../tests/contents_list_matches_claims/)

- I leave out the list, and it passes. `test_contents.py::test_contract_without_a_list_passes`
- I write a list directly under the title that matches the claims in text, link and order, and it passes. `test_contents.py::test_matching_list_passes`
- I add, remove, reword or reorder a claim, or change a link, without updating the list, and it fails at the list, showing the lines it expects, or that no claims are left to list. `test_contents.py::test_list_out_of_step_with_the_claims_fails_at_the_list`
- I start a list with one line, right or wrong, with or without trailing spaces, and `wirth validate` shows every line the list needs; I paste them in place of mine, and it passes. `test_contents.py::test_one_line_shows_every_line_the_list_needs`
- I write claims whose headings repeat or carry punctuation and code spans, and the links it expects are the ones GitHub renders. `test_anchors.py::test_links_match_the_anchors_github_renders`
- I put list lines anywhere but directly under the title, and it fails as it did before lists. `test_contents.py::test_list_away_from_the_title_fails_as_today`

## [grouped_contents_reach_claims] I can group claims by task and put my own label beside each numbered link.
Issue: https://github.com/chalkbadger/wirth/issues/42
Tests: [tests/grouped_contents_reach_claims/](../tests/grouped_contents_reach_claims/)

- When I rename a group and change the words beside a number, I still see `contract structure valid`. `test_grouped_contents.py::test_follow_numbers_within_groups_with_my_own_labels`
- When I continue numbering from the previous group, I see the link numbered 1 that belongs on that line. `test_grouped_contents.py::test_incorrect_number_or_destination_identifies_the_entry_to_fix`
- When I add a claim at the end of one group, I can leave the entries in later groups unchanged. `test_grouped_contents.py::test_adding_a_claim_to_one_group_leaves_later_groups_unchanged`
- When I omit the last claim from a later group, I see the next number in that group and the link to add. `test_grouped_contents.py::test_missing_final_entry_uses_the_next_number_in_its_group`
- When I put a claim in the wrong place in the contents, I see the first line to fix. `test_grouped_contents.py::test_incorrect_number_or_destination_identifies_the_entry_to_fix`
- When I rename a claim and leave its old link in the contents, I see the new link to use. `test_grouped_contents.py::test_incorrect_number_or_destination_identifies_the_entry_to_fix`
- When I leave the last claim out of the contents, I see which link to add and where to put it. `test_grouped_contents.py::test_missing_final_entry_names_the_destination_at_the_insertion_line`
- When I leave a number without a label, I see which line needs one. `test_grouped_contents.py::test_each_entry_has_a_label_and_belongs_to_a_named_nonempty_group`
- When I link the label along with the number, I see how to link just the number. `test_grouped_contents.py::test_each_entry_has_a_label_and_belongs_to_a_named_nonempty_group`
- When I put an entry above the first task heading, I see which line to move under a heading. `test_grouped_contents.py::test_each_entry_has_a_label_and_belongs_to_a_named_nonempty_group`
- When I leave a task group empty, I see which heading needs an entry. `test_grouped_contents.py::test_each_entry_has_a_label_and_belongs_to_a_named_nonempty_group`
- When I link to `#receipt-saved` and that link leads to the task heading, I see that the claim needs `#receipt-saved-1`. `test_grouped_contents.py::test_a_task_heading_can_take_a_claims_anchor`

## [unnumbered_contents_add_one_line] I can list each task's claims without numbers, so adding a claim adds one contents line.
Issue: https://github.com/chalkbadger/wirth/issues/108
Tests: [tests/unnumbered_contents_add_one_line/](../tests/unnumbered_contents_add_one_line/)

- When I list each task's claims as `- [Short label](#claim-anchor)` lines under its heading, I see `contract structure valid`. `test_unnumbered_contents.py::test_a_plain_list_under_each_task_heading_passes`
- When I add a claim at the start, middle or end of a group, I add only its own contents line and still see no errors. `test_unnumbered_contents.py::test_adding_a_claim_adds_only_its_own_line`
- When an entry is missing, extra, out of order or links a renamed claim, I see the line to fix and the `- [...](#anchor)` link to use there. `test_unnumbered_contents.py::test_a_wrong_entry_fails_at_the_line_to_fix_with_the_link_to_use`
- When I leave a label empty, put a second link or a closing backslash in an entry, add text after the link, start an entry with another bullet or an indent, leave a group empty or put an entry above the first task heading, I see which line to fix. `test_unnumbered_contents.py::test_each_entry_has_a_label_and_belongs_to_a_named_nonempty_group`
- When I mix numbered and unnumbered entries, in one group or across groups, I see the first entry in the other form and the form to use. `test_unnumbered_contents.py::test_a_list_in_both_forms_fails_at_the_first_entry_in_the_other_form`
- When my numbered list starts with a malformed entry such as `1. Understand the promise`, I see the numbered shape and link for that line, and my numbered entries are left alone. `test_unnumbered_contents.py::test_a_numbered_list_with_a_malformed_first_entry_stays_numbered`
- When my unnumbered list starts with a malformed entry such as `-[Alpha](#alpha)` or `1. [Alpha](#alpha)`, I see the unnumbered shape and link for that line, and my unnumbered entries are left alone. `test_unnumbered_contents.py::test_an_unnumbered_list_with_a_malformed_first_entry_stays_unnumbered`
- When my unnumbered list starts with a malformed entry, I also see the unnumbered shape at a later numbered entry. `test_unnumbered_contents.py::test_a_malformed_first_entry_leaves_the_form_message_for_a_later_numbered_entry`

## [evidence_groups_are_checked] When I sort a claim's evidence under group headings, `wirth validate` fails unless every result is in a group and every group has a unique name and evidence.
Issue: https://github.com/chalkbadger/wirth/issues/39
Tests: [tests/evidence_groups_are_checked/](../tests/evidence_groups_are_checked/)

- I put group headings above the evidence of one claim and leave another claim ungrouped, and it passes. `test_groups.py::test_grouped_and_ungrouped_claims_pass`
- In a claim with groups, I put a result above the first group, leave a group without evidence, repeat a group name or write a name that breaks the plain-text rule, and it fails at that line. `test_groups.py::test_broken_groups_fail_at_their_line`
- I put a group heading before the first claim, and it fails as it did before groups. `test_groups.py::test_group_heading_before_the_first_claim_fails_as_today`
- I break a group and a later claim, and I see both errors. `test_groups.py::test_group_error_keeps_later_claim_errors`

## [linked_evidence_opens_test] When I link an example to its test, I can check that the link opens the line I cited.
Issue: https://github.com/chalkbadger/wirth/issues/51
Tests: [tests/linked_evidence_opens_test/](../tests/linked_evidence_opens_test/)

- When I use a View test link for one example and backticks for another, Wirth reports `contract structure valid`. `test_links.py::test_linked_and_plain_citations_pass_together`
- When I rename either of two linked tests, Wirth names the missing test at the example that cites it. `test_links.py::test_renaming_either_linked_test_reports_the_missing_name`
- When my link points to another file or the wrong line, Wirth tells me which test the link should open. `test_links.py::test_link_to_another_function_or_file_names_the_line_to_fix`
- When a Python file quotes a test header and also defines the test, a View test link must open a real definition. `test_links.py::test_link_to_a_quoted_header_fails_even_with_real_definitions_in_the_file`

## [hidden_test_references] When I link a group's test files once under its heading, I can hide each result's test reference, and Wirth still checks it.
Issue: https://github.com/chalkbadger/wirth/issues/112
Tests: [tests/hidden_test_references/](../tests/hidden_test_references/)

- When one group links its test files in a Tests line and hides each reference in `<!-- file::test_name -->`, and another group in the same claim shows its references, I see `contract structure valid`. `test_hidden_references.py::test_hidden_and_visible_groups_pass_together`
- When I check the same reports against a contract in either form, I see the same count of distinct cited tests and the same failed test at its line. `test_hidden_references.py::test_check_counts_the_same_cited_tests_in_either_form`
- When several tests show one result, I cite them in one hidden reference, and each must pass. `test_hidden_references.py::test_one_result_can_cite_several_tests_and_each_must_pass`
- When one of several cited tests is missing or repeated, or the list isn't separated by `, `, I see that line and what is wrong. `test_hidden_references.py::test_a_missing_repeated_or_badly_separated_test_fails_at_its_line`
- When a result in a group with a Tests line has no hidden reference or a visible test reference, a hidden reference sits outside such a group, or a group's Tests line comes below its first result, I see that line and what to write. `test_hidden_references.py::test_a_line_in_the_other_form_fails_at_its_line`
- When a hidden reference names a missing test or file, or a test without its file, I see that line and what is wrong, and only that line when the Tests line lists the same missing file. `test_hidden_references.py::test_a_hidden_reference_to_a_missing_test_or_file_fails_at_its_line`
- When a result in a group with a Tests line can't be read, I see the error at that result only, and once every result can be read, the Tests line reports a file none of them cites. `test_hidden_references.py::test_a_result_that_cannot_be_read_fails_only_at_its_line`
- When a group's Tests line misses a cited file, lists a file nothing cites or a file twice, or has a link with the wrong text or target, I see that line and the link to add, remove or correct. `test_hidden_references.py::test_a_wrong_tests_line_fails_at_that_line`
