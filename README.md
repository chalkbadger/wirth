# Wirth

**Build Lean Software with Verifiable Contracts**

Wirth adds two skills to Claude Code and Codex:
[refine](skills/wirth-refinement/SKILL.md) and [review](skills/wirth-review/SKILL.md).
Refine helps produce lean, coherent issues with well-defined claims. Review
helps produce [claims, tests](docs/product.md#contracts) and code that you
understand. Here's what a Wirth review of an agent's pull request turned up:

> **Claim:** stay-safe never reports a setup as clear when it couldn't check it.
>
> The report read Codex's `config.toml`, and all 123 tests passed. Working from the claim instead of the code, a Wirth review asked where else Codex loads hooks from, and found `hooks.json`. stay-safe never looked there, yet the report showed no gaps. A new test turns red on that code and green once the report flags the file.

Because the claim is written down, review can check it against the real system, not
just the code.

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

- **New issue.** Ask “refine #12” to [settle what to build and what success
  looks like](skills/wirth-refinement/SKILL.md).
- **Agreed issue.** Build it with your usual coding agent and follow
  [Claims and evidence](docs/workflow.md#claims-and-evidence).
- **Open pull request.** Start a fresh session and ask “review PR #34” to
  [review the change against its contract and evidence](skills/wirth-review/SKILL.md).
  After corrections, ask “final review PR #34” in the correcting session
  and follow the [final review procedure](skills/wirth-review/SKILL.md#final-review).
- **Contract to inspect.** Start with the [worked example](docs/workflow.md#worked-example)
  and follow its link to the test.

The skills guide your agent. [`wirth validate`](docs/usage.md#local-contract-validation)
checks contract structure and references and, in Git, looks for
[newly added supported Python skips](docs/usage.md#compare-a-change-for-new-python-skips).
After `contract structure valid`, run the [project's own tests](docs/workflow.md#record-execution-results) with its
usual test runner. [`wirth check linux.xml macos.xml`](docs/usage.md#check-cited-test-results)
reads existing reports to see whether the cited tests passed. A human judges
whether the evidence supports the claims and [accepts the change by merging the
reviewed PR](docs/product.md#acceptance).

Explicit claims and shared evidence are most useful when a project changes over
time and correctness takes more than a quick read of the code.

See how Wirth made validation catch newly skipped Python tests in its own project.
Follow [the issue](https://github.com/chalkbadger/wirth/issues/57),
[the tests failing before implementation](https://github.com/chalkbadger/wirth/pull/58#issuecomment-7394295132),
and [the independent review of the corrected change](https://github.com/chalkbadger/wirth/pull/58#pullrequestreview-6179845214).

## Why Wirth exists

Wirth is the review tool in [chalkbadger](https://github.com/chalkbadger), whose
mission is to promote AI safety using adversarial peer review.

In Wirth, owners use [refine](skills/wirth-refinement/SKILL.md) to make sure every
issue is coherent and [names one small change to implement](docs/product.md#refine-the-issue)
before coding begins. After coding produces a candidate,
[review](skills/wirth-review/SKILL.md) makes sure [each claim names a test that could
fail](docs/product.md#contracts), and also [plants bugs to see whether the tests catch
them](docs/workflow.md#2-evidence). Tests that prove nothing don't count, so [tests
without a claim are cut](docs/workflow.md#claims-and-evidence), and [expected results
copied from the code's own output aren't evidence](docs/workflow.md#adequate-tests).
Review also [recommends accepting new behavior only if it is required for a claim to
be true](docs/workflow.md#4-simplicity). When owners are satisfied
that the contract expresses their intent and the tests properly define that behavior,
[they merge code, tests and contract together](docs/product.md#acceptance). Wirth is
built with Wirth; its own claims are in [`contracts/claims.md`](contracts/claims.md).

Loosely inspired by [Niklaus Wirth](https://en.wikipedia.org/wiki/Niklaus_Wirth) and
his "A Plea for Lean Software".

## Contribute

Share feedback or propose a change through [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Licensed under the [Apache License, Version 2.0](LICENSE).
