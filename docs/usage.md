# Using Wirth

## Install

Paste [the README's prompt](../README.md#use-wirth-in-claude-code-or-codex) into
Claude Code or Codex, and the agent installs the two skills and the `wirth`
validator. Approve each install command once; don't choose "don't ask again". In
Claude Code's auto mode, the installs may run without asking.

- **Claude Code:** the agent runs `claude plugin install wirth --marketplace chalkbadger/wirth`;
  then you type `/reload-plugins` to load the skills.
- **Codex:** use the built-in `$skill-installer` to install `skills/wirth-refinement`
  and `skills/wirth-review` from `chalkbadger/wirth`. They load on the next turn.
- **Both:** install the validator as in [Local contract validation](#local-contract-validation).

## Name a skill

Naming a skill works in any repository, with or without the README's opt-in line:

- **Claude Code:** `/wirth:wirth-refinement refine #12`
- **Codex:** `Use $wirth-refinement to refine #12`

## Local contract validation

Python 3.11 or newer is required. Install Wirth with [pipx](https://pipx.pypa.io/):

```sh
pipx install git+https://github.com/chalkbadger/wirth
```

Then, from your project's root, run:

```sh
wirth validate
```

[No Git repository or runner configuration is required.](../contracts/claims.md)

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

To give a contract a full-sentence contents list, write one line under its title, such as
`- [x](#x)`, and run `wirth validate`. It fails and shows every line the list needs;
paste them in place of yours. When the claims change, it fails again and shows the new
list. [Wirth's contract](../contracts/claims.md#contents_list_matches_claims-when-i-use-a-full-sentence-contents-list-wirth-validate-fails-until-each-line-links-its-claim-in-the-claims-own-words-and-order) states what the list must match.

For shorter labels, put `## Contents` below the contract title and give each task
a `###` heading. Copy the fragment starting at `#` from the claim heading's
permalink on GitHub. Continue numbering across groups. Write labels in plain
text and use backticks for literal Markdown or URLs. End an entry with a
backslash to put the next entry on its own line.

```markdown
## Contents

### Run a scan

[1](#runs_without_a_coding_agent-i-can-run-stay-safe-without-an-agent-and-get-guidance-if-my-python-is-too-old). Run without an agent and find a compatible Python\
[2](#check_every_installed_agent-i-run-one-command-and-see-a-report-for-each-coding-agent-i-have-installed-or-choose-one-with---agent). Scan all installed agents or choose one with `--agent`\
[3](#nothing_in_my_setup_changes-running-stay-safe-leaves-my-setup-unchanged-saving-writes-only-the-report). See what changes when you scan or save a report
```

[See all 21 numbered links in stay-safe's grouped contents.](https://github.com/chalkbadger/stay-safe/blob/8a64c9514b954aaa7ae03368efa17489699367c5/contracts/claims.md#run-a-scan)

The [claim rule](product.md#contracts) says how to write claims and evidence and
how to lay out contracts and test folders. [What validation checks and what a pass
means](../contracts/claims.md) are stated as claims in Wirth's own contract.
