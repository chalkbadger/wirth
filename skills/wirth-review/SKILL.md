---
name: wirth-review
description: Review a GitHub pull request, draft or revise its contract, and carry findings through correction with the existing coding agent and GitHub access (a GitHub connection or the signed-in `gh` CLI). Use when the owner names Wirth Review or wirth-review, or asks to review a PR in a repository whose AGENTS.md or CLAUDE.md links to https://github.com/chalkbadger/wirth, including follow-up requests to address its findings or review the revised work. In other repositories a plain review request does not invoke it.
---

# Wirth review

Use the existing coding agent and GitHub access (a GitHub connection or the signed-in `gh` CLI)
for the repository named in the request.

1. Resolve the PR identified by the owner or the current conversation. Ask for
   its number or URL if it is missing or ambiguous. For an initial review, if this
   session built the change (including inherited builder history), stop here. Tell
   the owner to start a fresh session and ask it to review this PR. Run no review
   checks.
   For a correction request use step 5. For a review after corrections use
   [Final review](#final-review).
2. Read the current [README](https://github.com/chalkbadger/wirth/blob/main/README.md),
   [specification](https://github.com/chalkbadger/wirth/blob/main/docs/product.md),
   [workflow](https://github.com/chalkbadger/wirth/blob/main/docs/workflow.md), and every
   [contract](https://github.com/chalkbadger/wirth/tree/main/contracts) on `main`, and the
   named repository's README and contracts on its default branch.
   Read the PR's current description, complete discussion, changes and proposed
   contracts, plus its originating issue and all comments. Identify the reviewed
   head commit and recover prior decisions and unresolved findings.
3. Follow the
   [review workflow](https://github.com/chalkbadger/wirth/blob/main/docs/workflow.md#review-passes).
   Draft or revise the contract in the implementation PR
   under [Build and review](https://github.com/chalkbadger/wirth/blob/main/docs/product.md#build-and-review).
   Judge evidence wording by
   [Review an evidence sentence](https://github.com/chalkbadger/wirth/blob/main/docs/product.md#review-an-evidence-sentence).
   Keep each finding identifiable so corrections can refer back to it.
4. Prepare the findings and contract changes for publication under
   [Shared decisions](https://github.com/chalkbadger/wirth/blob/main/docs/product.md#shared-decisions)
   and its linked publication rules. Re-read the PR head and discussion before
   writing; reconcile intervening changes rather than overwriting them. Publish
   authorized updates and read back their content. Return their GitHub links.
5. When asked to address findings, give the existing coding agent the recorded
   findings, affected revision and current repository context directly. If you
   are that agent, continue with those records. Do not ask the owner to assemble
   a brief or copy findings. Resolve the requested work under the
   [decision rule](https://github.com/chalkbadger/wirth/blob/main/docs/product.md#refine-the-issue);
   record each resolution against its finding in the same PR. Handle minor notes
   as [Minor review notes](https://github.com/chalkbadger/wirth/blob/main/docs/workflow.md#minor-review-notes)
   says.
6. Apply [Fail loudly](https://github.com/chalkbadger/wirth/blob/main/docs/product.md#fail-loudly)
   to unavailable context, handoffs, checks or publication. Identify unperformed
   work and unpublished drafts. Follow
   [Acceptance](https://github.com/chalkbadger/wirth/blob/main/docs/product.md#acceptance);
   a review result is not human acceptance.

## Final review

Act as the caller. Read the PR, complete discussion, originating issue and its
decisions. Verify the corrected head under the
[CONTRIBUTING procedure](https://github.com/chalkbadger/wirth/blob/main/CONTRIBUTING.md#development-and-review).

Record the PR head SHA, target branch and its current SHA, and settled
decisions. Before publishing either result, re-read the PR and issue and
resolve the target branch again. If any of those inputs changed, restart at
the focused wording comparison. Do not treat the interrupted run as a
completed review of either revision.

### Focused wording check

Start from the last head with a recorded, completed independent review that met
the review required for that change. Do not use an incomplete review or a
focused check as the starting point. Compare that head's full tree with the
current head's, not just the last commit. Confirm the earlier review still
covers the current decision and comparison with the PR's target base.

Use a focused check only if the whole outstanding change is editorial and
cannot change behavior, a promise's meaning, a citation's target, or its
evidence. A wording commit does not clear an earlier material change awaiting
independent review. If you cannot establish that the whole change qualifies
and that the earlier review still applies, use the two-stage review below.

On the current head, inspect the rendered correction and check affected links
and examples. For reworded promises, read the cited tests' inputs and assertions
under [Adequate tests](https://github.com/chalkbadger/wirth/blob/main/docs/workflow.md#adequate-tests).
Recheck any finding whose fix or evidence the change can affect and any
reproduction still required. Apply the [publication rules](https://github.com/chalkbadger/wirth/blob/main/docs/workflow.md#5-process)
for fixes verified on this head. Record both SHAs and the new observations.
Link unaffected results to their original head and explain why they still
apply. Do not report carried results as rerun. Keep outstanding findings and
unavailable checks open. This check does not replace applicable checks or
human acceptance.

### Two-stage review

Keep a private list mapping each known finding to its position in the handoff.

Before starting a reviewer, establish that it will have no inherited
conversation and that the host cannot reveal earlier case details at startup
or through the reviewer's read paths. Account for instructions, memories, hook
output, tool descriptions and workspace summaries. Keep ordinary host policy
and tool instructions in force. Use a clean review environment or inspect
those sources and enforce the [final reviewer's read restrictions](agents/final-reviewer.md).
Record what establishes isolation. Keep private settings and host prompt logs
out of the PR.

- The installed Wirth role is one way to configure the reviewer. In Claude Code,
  select `wirth:final-reviewer` through the Agent tool on a version that honors
  `omitClaudeMd`. The top-level `claude --agent` option does not exercise that
  handoff. In Codex, select `wirth-final-reviewer` with `fork_turns="none"` when
  the host exposes those controls.
- Without relying on an installed role, use a fresh reviewer the host can
  start without inherited conversation. Give it the [final reviewer's input restrictions](agents/final-reviewer.md)
  explicitly. Keep the two handoffs separate.

For either route, a type name, a clean working directory, a new session ID,
or an instruction to forget prior work does not establish isolation. If the
host cannot establish isolation or send both handoffs to the same instance,
report **final review did not run** and give no verdict.

1. Start a **new reviewer instance** through the route established above. Do
   not resume or reuse a reviewer. Record the host control that prevented
   inherited context and the actual reviewer type, or say no named type was
   used. Use the first message below as the starting prompt.
2. Send only the originating issue with its settled decisions, the repository,
   the full SHAs of the recorded target tip and corrected head, and any neutral
   setup the reviewer needs to start its own checks. Supply the issue text and
   decisions directly when its discussion would reveal earlier findings. Give
   the repository's documented development dependency setup when needed. For a
   check that needs a clean home, give one verified launch command that sets
   `HOME` to a temporary empty directory.
   If setup is unavailable, identify the check it limits. Keep earlier cases
   and test results out of the setup.

   Keep PR text, prior conversations, recommendations and verdicts out of both
   messages and the reviewer's working directory. Wait for the reviewer's
   recorded expectations, chosen inputs and observations. Retain that response
   before preparing the second message.
3. Send the **same new instance** only the **Command and setup**, **Expected**,
   **Actual** and **Control** fields of every known finding, in the mapped order.
   Provide runnable details directly. Omit finding titles, fix advice, verdicts
   and links to restricted material even when embedded in a field. Identify
   missing setup without guessing. If there are no findings, send an empty list.
4. Re-read the PR and issue. If the review still applies, account for any
   additional items using the same four fields and the
   [rule for new Low items](https://github.com/chalkbadger/wirth/blob/main/docs/workflow.md#new-low-items-in-final-review).
   Confirm the review inputs
   again as described above before publishing the type and fresh spawn, both
   exact handoffs, the independent results, and each finding's observed retry
   and control or reason it stays open. Link the checked revision and record
   results under the [publication rules](https://github.com/chalkbadger/wirth/blob/main/docs/workflow.md#5-process).
   Leave unavailable checks open. Report a lost or incomplete handoff without a
   successful verdict. Discard contaminated runs and start fresh.

In the two-stage review comment, lead with the verdict, finding dispositions
and verification limits. Keep open findings visible above the handoffs. At the
end of the same comment, put the exact handoffs, in order, in two
[collapsed sections](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/organizing-information-with-collapsed-sections).
Label them Handoff 1 and Handoff 2. In each section, use an unindented code
fence with at least three backticks and more than any run of backticks in the
handoff. Add a newline after the opening fence and before the closing fence,
leaving the handoff text between them verbatim.
