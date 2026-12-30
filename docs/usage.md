# Using Wirth

## Install

Paste [the README's prompt](../README.md#use-wirth-in-claude-code-or-codex) into
Claude Code or Codex, and the agent installs the two skills and the `wirth`
validator. Approve each install command once; don't choose "don't ask again". In
Claude Code's auto mode, the installs may run without asking.

- **Claude Code:** the agent runs `claude plugin install wirth --marketplace chalkbadger/wirth`;
  then you type `/reload-plugins` to load the skills.
- **Codex:** use the built-in `$skill-installer` to install `skills/wirth-refinement`
  and `skills/wirth-review` from `chalkbadger/wirth`. If you choose the installed
  reviewer in [Final review](../skills/wirth-review/SKILL.md#final-review), copy
  [wirth-final-reviewer.toml](../skills/wirth-review/agents/wirth-final-reviewer.toml)
  from the installed review skill's `agents/` directory into `~/.codex/agents/`
  (create the directory if needed). Start a new session to load the reviewer.
- **Both:** install the validator as in [Local contract validation](#local-contract-validation).

## Name a skill

Naming a skill works in any repository, with or without the README's opt-in line:

- **Claude Code:** `/wirth:wirth-refinement refine #12`
- **Codex:** `Use $wirth-refinement to refine #12`

## Local contract validation

On macOS, use [Python 3.9 or newer](../pyproject.toml) to install Wirth in a virtual environment:

```sh
python3 -m venv ~/.venvs/wirth
. ~/.venvs/wirth/bin/activate
python -m pip install git+https://github.com/chalkbadger/wirth
```

In a new terminal, activate the same environment to use `wirth` again.
If you already use [pipx](https://pipx.pypa.io/), you can install Wirth with:

```sh
pipx install git+https://github.com/chalkbadger/wirth
```

Then, from your project's root, run:

```sh
wirth validate
```

A successful validation ends with this line.

```text
contract structure valid; checks were not run and evidence adequacy was not assessed
```

A [standalone project](../contracts/claims.md#a_pass_means_well_formed_only-when-wirth-validate-says-my-contract-has-the-required-structure-i-still-need-to-run-the-tests-and-judge-whether-they-support-my-claims) can validate its contracts without Git or a test runner. The output identifies the omitted skip comparison, including when the contract has errors.

Put Markdown contracts directly in `contracts/`, for example
`contracts/claims.md`:

```markdown
# Delivery service

## [one_receipt_per_order] When I place an order, I receive exactly one receipt.
Issue: https://github.com/example/service/issues/1
Tests: [tests/one_receipt_per_order/](../tests/one_receipt_per_order/)

- I complete an order, and one receipt arrives. `test_delivery.py::test_completed_order_sends_one_receipt`
- I retry a declined payment until it succeeds, and still only one receipt arrives. `test_delivery.py::test_retried_payment_sends_one_receipt`
```

To sort a long claim's evidence by topic, put `### <group name>` headings after its
Tests line, with every result under one of them. The
[claim rule](product.md#contracts) says when to group and when to split a claim.

To keep a group's results easy to read on GitHub, link its test files once, in a
`Tests:` line directly under the group heading, and end each result with its test
in an HTML comment, `<!-- file::test_name -->`, which GitHub doesn't show. When several tests
show the same result, name them in one comment, separated by `, `, as in
`<!-- file::test_one, file::test_two -->`. Link each
file the group cites once, in any order, separated by `, `: the link text is the file's
path within the claim's tests folder, and the target is `../`, the tests folder and
that path. `wirth validate` and `wirth check` read a hidden reference as they read a
visible one. A group without a `Tests:` line keeps visible references.

```markdown
### Which agents a plain run checks
Tests: [test_project_agent_selection.py](../tests/check_every_installed_agent/test_project_agent_selection.py), [test_codex_home_selection.py](../tests/check_every_installed_agent/test_codex_home_selection.py)

- Codex at home, Claude Code in my project: both reports. <!-- test_project_agent_selection.py::test_without_agent_homes_or_a_project_file_the_codex_fallback_still_runs -->
- Only Claude Code installed, a garbled `CODEX_HOME`: still Claude Code. <!-- test_codex_home_selection.py::test_non_unicode_override_does_not_select_codex_in_a_claude_only_home -->
```

To give a contract a full-sentence contents list, write one line under its title, such as
`- [x](#x)`, and run `wirth validate`. It fails and shows every line the list needs;
paste them in place of yours. When the claims change, it fails again and shows the new
list. [Wirth's contract](../contracts/claims.md#contents_list_matches_claims-when-my-full-sentence-contents-list-is-out-of-date-i-see-how-to-fix-it) states what the list must match.

For shorter labels, put `## Contents` below the contract title and give each task
a `###` heading. Copy the fragment starting at `#` from the claim heading's
permalink on GitHub. Start at 1 under each task heading. Link the number and
leave the short label as plain text. Use backticks for literal Markdown or URLs.
End an entry with a backslash to put the next entry on its own line.

```markdown
## Contents

### Start here

[1](#complete_contracts-a-promise). Understand the promise\
[2](#receipt-saved). Save a receipt

### Next steps

[1](#return-review). Review a return
```

When upgrading a contract that used one sequence across groups, change only the
numbers at the start of the entries. Keep their labels, destinations and order.
See [Wirth’s grouped contents](../contracts/claims.md#contents) for a complete example.

To add a claim without editing other entries, use the unnumbered form: under each
task heading, write one list item per claim, in claim order, with the short label as
the link text. Adding a claim then adds one line. Use one form throughout a contents list.

```markdown
## Contents

### Start here

- [Understand the promise](#complete_contracts-a-promise)
- [Save a receipt](#receipt-saved)

### Next steps

- [Review a return](#return-review)
```

The [claim rule](product.md#contracts) says how to write claims and evidence and
how to lay out contracts and test folders. [What validation checks and what a pass
means](../contracts/claims.md) are stated as claims in Wirth's own contract.

### Compare a change for new Python skips

In a Git working tree, run `wirth validate`. It checks the contracts and the
current files, including pending edits and new files Git does not ignore. If
a change newly skips a supported Python test, Wirth exits nonzero and lists
each affected test with the file and line of its decorator. Contract errors
remain visible on the same run.

Locally, Wirth compares with the common ancestor of `HEAD` and the first
available target among `origin/HEAD`, local `main`, and local `master`.
Without a local target, the comparison covers pending edits against `HEAD`.
The output names the scope and commit. Wirth never fetches history.

In a GitHub Actions PR, give `actions/checkout` `fetch-depth: 0`, then run
`wirth validate`. Wirth compares the checkout with its common ancestor with
`origin/<target>`, the target branch named by `GITHUB_BASE_REF`. For the
default test merge, that is the target commit GitHub merged onto; for the PR
head, it is where the branch left the target. A missing target branch or
common history fails validation. Automatic comparison also fails on a PR ref
when `GITHUB_BASE_REF` is missing.

Use `wirth validate --base <revision>` to compare directly against a different
commit, or `wirth validate --no-skip-check` to check contracts alone. Choose
one option per run. A new Git repository needs its first commit for automatic
comparison.

The [test comparison](../contracts/claims.md#newly_skipped_python_tests-when-i-compare-my-change-with-a-base-revision-i-see-which-python-tests-it-newly-skips)
recognizes the literal decorators `@unittest.skip(...)`, `@pytest.mark.skip`
and `@pytest.mark.skip(...)` on test functions, methods and classes. Names
start with `test`, or use unittest’s `runTest` fallback when a test case has
no test-prefixed methods. Wirth reads the source without importing it. It
does not evaluate conditions, resolve decorator aliases or tell you which
tests ran.

### Check cited test results

From the project root, supply the JUnit XML reports from the change you tested:

```sh
wirth check linux.xml macos.xml
```

Use a runner that writes the project-relative file path and test name on each
`testcase`. For example, pytest can write these with
`pytest -o junit_family=xunit1 --junitxml=linux.xml`. A `classname` alone
does not identify the file. Wirth reads the supplied reports locally.

For a parametrized pytest test with a case such as `test_name[0]`, cite the
function once as `file::test_name`.

For a contract that cites two distinct tests, a successful check prints:

```text
2 distinct cited tests passed; evidence adequacy was not assessed
```

A failure points to the report to fix or the contract line whose test needs
attention. If it says `ambiguous test identity`, give the tests in that file
distinct names. If a failure has no file path, configure the runner to include
one. See the [report verdicts](../contracts/claims.md#cited_tests_passed-when-i-check-my-test-reports-i-see-whether-every-cited-test-ran-and-passed)
for examples across multiple reports. Use [validate](#compare-a-change-for-new-python-skips)
for the separate comparison of Python skip decorators.
