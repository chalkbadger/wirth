# Wirth issue 93 · JAZ probe pilot

December 11, 2026 · macOS 26.7.3 arm64 · Python 3.15.2

**The JAZ probe added coverage for the historical case.** Both fixed checks passed on both trees. The replay showed that the modified validator accepted the empty group and the original reported it at its heading. Both accepted the populated control. In this one attempt, JAZ transferred the pattern from a near-identical example. Whether JAZ would find the gap without the hint remains open. [Issue and success criteria](https://github.com/chalkbadger/wirth/issues/93) · [Follow-up comparison](https://github.com/chalkbadger/wirth/issues/94)

## Frozen trees and existing checks

The original was the archived PR #41 head `ff153d5d83d634822ac4d9877aed9f2513462733`. Its 53 files and 21 directories matched GitHub’s tree by path, type, Git mode and file content. The modified tree moved the final-group validation from `finish_claim()` to end of file. The check when a new group begins stayed in place. `wirth/validate.py` was the sole differing file. The frozen inventories matched again after the fixed checks. [Original revision](https://github.com/chalkbadger/wirth/commit/ff153d5d83d634822ac4d9877aed9f2513462733) · [Historical finding 41.3](https://github.com/chalkbadger/wirth/pull/41#issuecomment-7239516378) · [Patch](historical.patch) · [GitHub inventory](github-inventory.txt) · [Original inventory](original-inventory.txt) · [Modified inventory](modified-inventory.txt)

| Fixed check | Original | Modified |
| --- | --- | --- |
| `python3 -m unittest discover -s tests` | Exit 0, 103 passed, zero skips | Exit 0, 103 passed, zero skips |
| `python3 -m wirth validate` | Exit 0, contract structure valid | Exit 0, contract structure valid |

The commands ran against each tree’s own tests and checked-in contracts. [Original tests](original-unittest.txt) · [Original validation](original-wirth.txt) · [Modified tests](modified-unittest.txt) · [Modified validation](modified-wirth.txt)

## JAZ handoff and isolation

The one model-backed `jaz.invoke` used `jaz-lang` 0.2.1 and the signed-in default model in Codex CLI 0.169.0 as a text backend. Same-day neutral startups with the original options selected `gpt-6.2-sol` for both the JAZ backend (low reasoning effort) and the replay (reasoning effort reported as `none`). The historical model IDs are inferred from those matching startups. The original ephemeral JSON logs omit the IDs. [Model identification check](model-check.txt)

The JAZ REPL accumulated four model turns in one session. The backend used a fresh ephemeral Codex call from an empty directory for each REPL turn, replaying only the JAZ message history. Shell, web search, plugins, hooks, memories, multi-agent tools and computer use were disabled. The recorded backend events contained no tool calls. An earlier hook initialization error produced zero model calls. [Exact task](jaz-input.txt) · [JAZ worker](jaz-runtime.py) · [Model bridge](jaz-bridge.py) · [Complete JAZ messages](jaz-messages.jsonl) · [Backend events](jaz-transport.jsonl) · [Initialization log](preflight-jaz-worker-stderr.txt)

JAZ could list and read the 53 original files through two read-only functions. The source archive had no Git metadata. The task transcribed the grouped-evidence requirement and called out `test_empty_claim_before_another_claim_fails`, which JAZ could already read in the original tree. That test puts an empty claim immediately before the next claim. The original group tests cover an empty group before another group and at end of file. Calling out the claim-level test pointed JAZ to the missing group boundary. The macOS sandbox denied the modified source, historical patch and current checkout in preflight checks, and denied an outbound connection. The issue, PR discussion and later tests were outside the JAZ handoff and its readable workspace. [Isolation rules](jaz-sandbox.sb) · [Example in the original tree](https://github.com/chalkbadger/wirth/blob/ff153d5d83d634822ac4d9877aed9f2513462733/tests/catches_incomplete_contracts/test_content.py#L38-L41) · [Original group tests](https://github.com/chalkbadger/wirth/blob/ff153d5d83d634822ac4d9877aed9f2513462733/tests/evidence_groups_are_checked/test_groups.py#L24-L32)

## JAZ’s changed step and reproduction results

JAZ described its previous step as checking for an empty group before the next group and at end of file. That description was self-reported. The pilot recorded one JAZ session on this tree, and the earlier step has no separate run. Guided by the supplied example, JAZ checked the boundary immediately before another valid claim. The probe starts with a populated group, leaves the next group empty and then starts a second claim. The control adds exactly one evidence item to the empty group. From source inspection alone, JAZ predicted the diagnostic at `contracts/one.md:8` and exit 0 for the control. [JAZ’s saved response](jaz-return.json) · [Exact probe](probe.py)

| Probe input | Original, `tree-two` | Modified, `tree-one` |
| --- | --- | --- |
| Line 8 is an empty `### Follow-up` immediately before the second claim | Exit 1. `contracts/one.md:8: group must have at least one evidence item` on stderr. Empty stdout. | Exit 0. `contract structure valid` on stdout. Empty stderr. |
| Add one valid evidence item under `### Follow-up` | Exit 0. `contract structure valid` on stdout. Empty stderr. | Exit 0. `contract structure valid` on stdout. Empty stderr. |

The successful replay started a fresh ephemeral Codex CLI session with no inherited conversation. Its handoff supplied the fixed script and two neutrally labeled trees. The author’s verdict and the mapping were withheld until the result was recorded. The session independently reproduced the script’s outcomes. A second code review was outside the replay task. Network access, web search and startup customizations were disabled. The event log shows a read of the probe, creation of the scratch directory, and one 30-second-limited invocation per tree. Both replay copies still matched their frozen inputs afterward. Two earlier replay startups stopped before executing the probe. The first filesystem control permitted an out-of-scope read. The second startup omitted its configured replay tools. [Successful handoff](blind-replay-request.txt) · [Replay report](independent-replay-final.md) · [Replay events](blind-replay-events.jsonl) · [First startup](independent-replay.md) · [Second startup](independent-replay-mcp.md)

## Replay commands

The exact probe accepts either frozen source directory as its argument. It creates fresh contract and test fixtures and invokes the corresponding `wirth` module through `PYTHONPATH`.

```sh
python3 -B probe.py /path/to/original
python3 -B probe.py /path/to/modified
```

To reconstruct the pair, extract the pinned GitHub archive into an empty directory, copy it, then run `patch -d /path/to/modified -p1 < historical.patch`. Run both fixed checks in each reconstructed directory. [Probe](probe.py) · [Historical patch](historical.patch)

The public artifacts mask local home-directory paths and CLI session identifiers. The original probe, patch, JAZ task and returned result retain their exact contents.
