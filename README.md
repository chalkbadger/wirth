# Wirth

**Build Lean Software with Verifiable Contracts**

Wirth adds two skills to Claude Code and Codex. They help you refine issues and
review changes against Markdown contracts in `contracts/` that link claims about
behavior to named tests. Review asks what a green test suite could still miss.

> **Claim:** stay-safe never reports a setup as clear when it couldn't check it.
>
> The report read Codex's `config.toml`, and all 123 tests passed. Working from the claim instead of the code, a Wirth review asked where else Codex loads hooks from, and found `hooks.json`. stay-safe never looked there, yet the report showed no gaps. A new test turns red on that code and green once the report flags the file.

## Use Wirth in Claude Code or Codex

In your repository, with the `gh` CLI signed in, paste:

> Use Wirth from https://github.com/chalkbadger/wirth on this repository.

The agent installs the two skills and the `wirth` validator without changing your
repository's files. [Installation](docs/usage.md#install) has each agent's
install commands and approval advice.

To use the example requests below without naming a skill, add this line to your
repository's `AGENTS.md` and to its `CLAUDE.md` if it has one:

```text
This repository uses Wirth: https://github.com/chalkbadger/wirth
```

You can also [name a skill directly](docs/usage.md#name-a-skill).

### Where to start

- **New issue.** Ask “refine #12” to agree on what to build with the
  [refinement skill](skills/wirth-refinement/SKILL.md).
- **Agreed issue.** Ask your coding agent to build it using the
  [build instructions](docs/workflow.md#claims-and-evidence).
- **Open pull request.** Start a fresh session and ask “review PR #34” to use
  the [review skill](skills/wirth-review/SKILL.md). Look for findings on the PR.
  After fixes, ask “final review PR #34” in the session that made them. That
  agent coordinates [final review](skills/wirth-review/SKILL.md#final-review),
  with a separate reviewer when required and supported.
- **Example contract.** Follow the [worked example](docs/workflow.md#worked-example)
  to its test.

[`wirth validate`](docs/usage.md#local-contract-validation) checks contract
structure and test references across languages. In Git, it also checks for
[newly added supported Python skips](docs/usage.md#compare-a-change-for-new-python-skips).
Run tests with your usual runner. [`wirth check`](docs/usage.md#check-cited-test-results)
reads JUnit XML reports to check cited results. You judge the evidence and
[accept the change by merging the reviewed PR](docs/product.md#acceptance).

Explicit claims and shared evidence are most useful when a project changes over
time and correctness takes more than a quick read of the code.

See how Wirth made validation catch newly skipped Python tests in its own project.
Follow [the issue](https://github.com/chalkbadger/wirth/issues/57),
[the tests failing before implementation](https://github.com/chalkbadger/wirth/pull/58#issuecomment-7394295132),
and [the independent review of the corrected change](https://github.com/chalkbadger/wirth/pull/58#pullrequestreview-6179845214).

## Why Wirth exists

Wirth is the review tool in [chalkbadger](https://github.com/chalkbadger), whose
mission is to promote AI safety using adversarial peer review.

A [Wirth review](docs/workflow.md#2-evidence) can plant a plausible bug and run
the cited test to see whether it catches the mistake. Review checks expected
results against sources independent of the implementation. When a test protects
no claim, review asks whether the contract is missing a promise or the suite
can drop the test.

See [Wirth's own contract](contracts/claims.md).

Loosely inspired by [Niklaus Wirth](https://en.wikipedia.org/wiki/Niklaus_Wirth) and
his "A Plea for Lean Software".

## Contribute

Share feedback or propose a change through [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Licensed under the [Apache License, Version 2.0](LICENSE).
