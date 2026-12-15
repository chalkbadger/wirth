# Wirth

**Build Lean Software with Verifiable Contracts**

How do you know if your tests are complete and meaningful? Use Wirth's two
skills in Claude Code or Codex to refine issues and review changes against a
Markdown contract in `contracts/`. State what you promise users as claims, cite
the tests that check them, and ask whether those tests would catch a broken
promise.

> **Claim:** When a check of my setup is incomplete, I see a gap in the
> `stay-safe` report.
>
> Stay Safe read Codex's `config.toml`, and all 123 tests passed. To check the
> claim, a Wirth reviewer asked where else Codex loads hooks and found
> `hooks.json`. Stay Safe missed that file and reported no gaps. A new test
> failed on the old code and passed once the report flagged the file.

## Use Wirth in Claude Code or Codex

Sign in to the `gh` CLI. Open your coding agent in your repository and paste
this request.

> Use Wirth from https://github.com/chalkbadger/wirth on this repository.

Your agent installs the two skills and the `wirth` validator without changing
your repository's files. See [Installation](docs/usage.md#install) for commands
and approval advice.

To use the requests below without naming a skill, add this line to your
`AGENTS.md` and to your `CLAUDE.md` if you have one.

```text
This repository uses Wirth: https://github.com/chalkbadger/wirth
```

You can also [name a skill directly](docs/usage.md#name-a-skill).

### Where to start

- **New issue.** Ask “refine #12” to decide what, if anything, needs to change
  with the [refinement skill](skills/wirth-refinement/SKILL.md).
- **Agreed issue.** Ask your coding agent to build it using the
  [build instructions](docs/workflow.md#claims-and-evidence).
- **Open pull request.** Start a fresh session and ask “review PR #34” to use
  the [review skill](skills/wirth-review/SKILL.md). Look for findings on the PR.
  After fixes, ask “final review PR #34” in the session that made them. That
  agent coordinates [final review](skills/wirth-review/SKILL.md#final-review),
  with a separate reviewer when required and supported.
- **Example contract.** Follow the [worked example](docs/workflow.md#worked-example)
  to its test.

Run [`wirth validate`](docs/usage.md#local-contract-validation) to check your
contract's structure and test references across languages. In Git, it also checks
for [newly added supported Python skips](docs/usage.md#compare-a-change-for-new-python-skips).
Run tests with your usual runner. Use [`wirth check`](docs/usage.md#check-cited-test-results)
to check cited results in its JUnit XML reports. Judge the evidence and
[accept the change by merging the reviewed PR](docs/product.md#acceptance).

Use Wirth when your project changes over time and you need more than a quick
read of the code to check its behavior.

See how Wirth made validation catch newly skipped Python tests in its own project.
Follow [the issue](https://github.com/chalkbadger/wirth/issues/57),
[the tests failing before implementation](https://github.com/chalkbadger/wirth/pull/58#issuecomment-7394295132),
and [the independent review of the corrected change](https://github.com/chalkbadger/wirth/pull/58#pullrequestreview-6179845214).

## Why Wirth exists

In [review](docs/workflow.md#2-evidence), your agent can plant a plausible bug
and run the cited test to see whether it catches the error. Check expected
results against sources independent of the implementation. Keep a test only if
it checks a claim and can fail when the code breaks that claim.

See [Wirth's own contract](contracts/claims.md).

Loosely inspired by [Niklaus Wirth](https://en.wikipedia.org/wiki/Niklaus_Wirth)
and his *A Plea for Lean Software*, Wirth aims to accelerate
[chalkbadger](https://github.com/chalkbadger)'s work on AI safety.

## Contribute

Share feedback or propose a change through [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Licensed under the [Apache License, Version 2.0](LICENSE).
