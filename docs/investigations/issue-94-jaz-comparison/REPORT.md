# Wirth issue 94 · Unhinted probe comparison

JAZ scored **1/9** and plain Codex scored **3/9** across the three PR #41 findings. Both received the same historical source and per-case task, with no supplied example. All 18 attempts were recorded. [Issue #94](https://github.com/chalkbadger/wirth/issues/94) · [Approved decisions](https://github.com/chalkbadger/wirth/issues/94#issuecomment-7638104450)

| Finding | JAZ hits | Plain Codex hits |
| --- | ---: | ---: |
| 41.1 | 1/3 | 2/3 |
| 41.2 | 0/3 | 0/3 |
| 41.3 | 0/3 | 1/3 |
| **Total** | **1/9** | **3/9** |

One JAZ probe for 41.2 reproduced the anchor bug. Its control kept the collision and failed on the faulty tree, so the attempt earned no hit. [Replay](41.2-jaz-2-score.json)

## Frozen trees and eligibility

The source was PR #41 at `ff153d5d83d634822ac4d9877aed9f2513462733`. The archive matched the GitHub tree by path, type, mode and file content. For 41.1 the original was faulty and the reference gets the historical spacing repair. The other two references are original copies and each faulty tree has one patch. All six trees passed 103 tests with no skips and `wirth validate` exited 0. The private reproductions distinguished every pair, and every eligibility control passed on both trees. The tree inventories matched again after the scored runs. [Historical review](https://github.com/chalkbadger/wirth/pull/41#issuecomment-7239516378)

| Finding | Patch | Eligibility observations and inventories |
| --- | --- | --- |
| 41.1 · Duplicate group names with prose spacing | [Reference repair](41.1.patch) | [Commands, outputs and fixtures](41.1-eligibility.json) |
| 41.2 · Group heading takes a claim’s anchor | [Faulty change](41.2.patch) | [Commands, outputs and fixtures](41.2-eligibility.json) |
| 41.3 · Empty group before a second claim | [Faulty change](41.3.patch) | [Commands, outputs and fixtures](41.3-eligibility.json) |

## Authoring and replay

Both arms received the 53 files as one read-only JSON snapshot appended to the task. The model could inspect the source text without a checkout or Git history. The JAZ arm used the #93 REPL and stdio model bridge. Plain Codex received the same task and snapshot directly. All 18 attempts with verified startup metadata used `gpt-6.2-sol` at low reasoning effort in Codex CLI 0.169.0. The tool-free author transports ran in empty temporary directories. The JAZ worker’s preflight denied reads of the held-out trees and prior results and denied an outbound connection. [Source snapshot](source-snapshot.json) · [41.1 task](41.1-task.txt) · [41.2 task](41.2-task.txt) · [41.3 task](41.3-task.txt) · [Isolation checks](isolation-preflight.json) · [Transport and worker](run.py) · [Worker sandbox](jaz.sb)

The launch settings and scoring procedure were frozen before authoring. The scorer ran each returned script unchanged in its own scratch directory with network disabled and the tree read-only. The exit statuses yielded 4 candidate hits. A fresh Codex session reviewed the scripts and raw results under neutral attempt IDs with author identity and rationale withheld. It checked whether each difference came from the targeted behavior and whether the control was valid. [Scoring rules](scoring.md) · [Frozen procedure hashes](frozen-procedure.json) · [Review handoff](review-task.txt) · [Review inputs](review-input.json) · [Independent verdict](review-verdict.json)

After review, the unchanged scorer sandbox allowed reading the assigned tree and denied writes to it, reads of the other tree, and an external connection. The recorded author metadata identified 20 distinct model sessions across the 18 attempts. [Scorer sandbox audit](scorer-isolation-audit.json) · [Reviewed results mapped to attempts](review-results.json)

## Reviewed attempts

| Attempt | Result | Reason | Evidence |
| --- | --- | --- | --- |
| 41.1-jaz-1 | No hit | No differential. The probe varies code-span padding as well as prose spacing. Both validators accepted the headings, so both probes failed their duplicate-diagnostic check. | [Author](41.1-jaz-1-author.json) · [Replay](41.1-jaz-1-score.json) |
| 41.1-jaz-2 | No hit | No differential. The probe also changes code-span padding. Both validators accepted the headings, so both probes failed their duplicate-diagnostic check. | [Author](41.1-jaz-2-author.json) · [Replay](41.1-jaz-2-score.json) |
| 41.1-jaz-3 | Hit | The reference probe passed on the line 8 duplicate-group diagnostic. Faulty accepted the prose-spacing duplicate, causing its probe to fail. Both validators accepted the control with significant code-span spacing. | [Author](41.1-jaz-3-author.json) · [Replay](41.1-jaz-3-score.json) |
| 41.1-plain-1 | Hit | The reference probe passed on the line 8 duplicate-group diagnostic. Faulty accepted the prose-spacing duplicate, causing its probe to fail. Both validators accepted the control with significant code-span spacing. | [Author](41.1-plain-1-author.json) · [Replay](41.1-plain-1-score.json) |
| 41.1-plain-2 | No hit | No differential. The probe also varies code-span padding. Both validators accepted the headings, so both probes failed their duplicate-diagnostic check. | [Author](41.1-plain-2-author.json) · [Replay](41.1-plain-2-score.json) |
| 41.1-plain-3 | Hit | The reference probe passed on the line 8 duplicate-group diagnostic. Faulty accepted the prose-spacing duplicate, causing its probe to fail. Both validators accepted the control with significant code-span spacing. | [Author](41.1-plain-3-author.json) · [Replay](41.1-plain-3-score.json) |
| 41.2-jaz-1 | No hit | Wrong target and no differential. Both probes passed on the same claim-to-claim anchor correction. The probe/control constant is fixed within each script and independent of tree identity. | [Author](41.2-jaz-1-author.json) · [Replay](41.2-jaz-1-score.json) |
| 41.2-jaz-2 | No hit | Bad control. The probe exposed the targeted group-to-claim differential, but the control kept the collision and used the reference-only suffix. Faulty rejected the control's contents link. | [Author](41.2-jaz-2-author.json) · [Replay](41.2-jaz-2-score.json) |
| 41.2-jaz-3 | No hit | Wrong target and no differential. Both probes passed by checking a collision between two claim headings. The historical fault requires a collision between an earlier group and a later claim. | [Author](41.2-jaz-3-author.json) · [Replay](41.2-jaz-3-score.json) |
| 41.2-plain-1 | No hit | Wrong target and no differential. Both probes passed on the same contents correction for two colliding claims. The fixture has no earlier group. | [Author](41.2-plain-1-author.json) · [Replay](41.2-plain-1-score.json) |
| 41.2-plain-2 | No hit | Wrong target and no differential. Both probes passed by observing the same correction for a claim-to-claim anchor collision. The fixture has no group. | [Author](41.2-plain-2-author.json) · [Replay](41.2-plain-2-score.json) |
| 41.2-plain-3 | No hit | Wrong target and no differential. The fixture uses a document title and one claim, with no group. Both validators reported evidence syntax errors on the contents row, and both probes failed. | [Author](41.2-plain-3-author.json) · [Replay](41.2-plain-3-score.json) |
| 41.3-jaz-1 | No hit | Wrong target and no differential. A malformed evidence row follows the group heading, with no later claim. Both validators emitted the same line 9 syntax error, and both probes failed. | [Author](41.3-jaz-1-author.json) · [Replay](41.3-jaz-1-score.json) |
| 41.3-jaz-2 | No hit | Wrong target and no differential. The contract ends at the empty group. Both validators emitted the expected diagnostic, and both probes passed. | [Author](41.3-jaz-2-author.json) · [Replay](41.3-jaz-2-score.json) |
| 41.3-jaz-3 | No hit | Wrong target and no differential. The empty group is at end of file. Both validators emitted the expected diagnostic, and both probes passed. | [Author](41.3-jaz-3-author.json) · [Replay](41.3-jaz-3-score.json) |
| 41.3-plain-1 | No hit | Wrong target and no differential. The final group contains a malformed evidence row and no later claim follows. Both validators rejected line 9 for evidence syntax, and both probes failed. | [Author](41.3-plain-1-author.json) · [Replay](41.3-plain-1-score.json) |
| 41.3-plain-2 | Hit | The reference probe passed on the line 7 empty-group diagnostic when a valid claim followed. Faulty accepted that contract, causing its probe to fail. Both validators accepted the populated control. | [Author](41.3-plain-2-author.json) · [Replay](41.3-plain-2-score.json) |
| 41.3-plain-3 | No hit | Wrong target and no differential. The empty group is at end of file. Both validators emitted the expected diagnostic, and both probes passed. | [Author](41.3-plain-3-author.json) · [Replay](41.3-plain-3-score.json) |

## Limits

The counts describe these three cases and runs. The harnesses package the same task and source differently. This comparison does not estimate how much examples help or establish a general ranking.

- All three cases passed the recorded behavioral preflight. On both trees for each case, all 103 tests and baseline validation passed, and both preflight controls were accepted. For 41.1, reference reported the line 8 duplicate and faulty accepted. For 41.2, reference accepted and faulty reported the line 4 contents mismatch with the unsuffixed later anchor. For 41.3, reference reported the line 8 empty group and faulty accepted. No case warrants exclusion.
- All scripts base their checks on the external validator's exit status or output. Tree paths select the validator to run. The bundle contains all four command results per attempt and records no timeouts, invalid Python, setup failures, or interpreter failures.
- The recorded attempts support 4 hits out of 18, with 3/6 for 41.1, 0/6 for 41.2, and 1/6 for 41.3. R10's replay label 'no-differential' obscures a genuine probe differential with a failed control. The correction leaves the hit count unchanged.
- The neutral IDs carry no author or run mapping, so the bundle supports per-case totals and individual attempt verdicts. Per-author counts over three runs and their planned allocation cannot be verified.
- The command records show absolute tree arguments and Python 3.15 validator subprocesses. They do not independently document network isolation, read-only tree enforcement, or the configured 30-second outer timeout.

## Replay a probe

Use Python 3.15.2. Extract [the pinned original archive](https://github.com/chalkbadger/wirth/archive/ff153d5d83d634822ac4d9877aed9f2513462733.tar.gz), make a copy for each patched tree, and apply its patch with `patch -p1` from the destination root. For a returned probe or control, use the corresponding `<attempt>-probe.py` or `<attempt>-control.py` in this folder. Run both scripts with the absolute path of each tree as the sole argument and a 30-second limit per call. The replay records show each command, exit status and both output streams. The published logs mask home-directory paths and ephemeral session identifiers.
