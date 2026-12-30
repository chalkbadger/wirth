# Wirth workflow

## Refinement

Read the issue and relevant repository context under
[Shared decisions](product.md#shared-decisions).

Apply the specification's [scope and decision rules](product.md#refine-the-issue).
When a change is needed, propose the first useful delivery and name deferrals.
Ask the owner before deferring an input if doing so would hide output users rely on.

State observable success at the user's level. When a change suppresses output,
state in Success what the user still sees and under which input or invocation.
Each item an [adequate test](#adequate-tests) can show becomes a new claim or
evidence under a [named existing claim](#claims-and-evidence), by the [claim rule](product.md#contracts);
each other item names the observation its PR will publish, under the
[contract rule](product.md#contracts). Leave individual test cases to the tests. Update
the issue using the specification's [issue requirements](product.md#shared-decisions).

## Claims and evidence

Before editing files, identify and read the originating issue and its discussion.
If no originating issue can be identified, or the issue cannot be read, explain
the missing issue or access problem and stop before editing.

Check the requested work against the [issue requirements](product.md#shared-decisions).
Do not invent missing decisions from the requested implementation. If a requirement
is unmet or the request falls outside the issue, name exactly what needs settling
and ask the owner to invoke refinement. Do not begin implementation or start
refinement automatically.

When the issue is ready and covers the request, begin the agreed change. If a
separate outcome emerges while building, apply the
[outcome rule](product.md#shared-decisions): set that outcome aside and continue
work already covered by the original issue.

Read the contract's contents list first, then only the claims the change touches,
not the whole contract.

Apply the [claim rule](product.md#contracts) to the proposed change. Before writing
a new claim, name the closest existing claim in the PR and say why the change isn't
evidence for it. Check the change's
promises against the [adequate-test rules](#adequate-tests) as you write them.
One result means **per evidence item**, not per test case. Do not restate the claim
or list cases: the named test carries the individual cases, and its name accurately
describes what it shows.
Prefer cutting an unnecessary claim to building evidence for it. A claim that
something never happens needs its own trap; make it only when the issue asks.

Lay out test folders as the [claim rule](product.md#contracts) says; shared setup
stays in an uncited helper. Cite each new test under the evidence line whose result
it shows, preserve discovery when moving files and report removed cases. Add a line
only when the result changes what the user would do or believe. A test that fits no
claim is unnecessary or exposes a missing claim.

### Before implementation

For new or changed behavior with executable checks, write the checks first and run
them on the unchanged implementation. They must fail because the behavior is
missing, not because of a setup or import error. Record that failure in the PR,
opening a draft PR first if none exists, then implement and record the same checks
passing.

### Adequate tests

For every new or reworded promise, including wording-only edits, read the cited
test's inputs and assertions. Ask “What wrong result could still pass?” If a
promise covers two reports, check that the test looks for the promised result
in each. If the citation misses a result, look for another test that checks it
and cite it. If none covers it, add the missing check within scope. When test
changes are outside scope, record the specific follow-up in the PR.

- Each test can fail for the reason its claim states; expected results are
  independent of the implementation under test. Expected results copied from the
  implementation's output are not independent, even after review. When code
  interprets an external system, its expected results cite that system's
  documentation or source.
- A bug aimed at an evidence item must be caught by its cited file, not by chance
  elsewhere in the suite.
- Harmless refactoring keeps tests green. Check behavior, not source structure or
  the test's own setup.
- A claim that behavior is unchanged requires existing tests to pass without edits
  to those tests or their expected results; deleting a test counts as an edit, but
  moving one unchanged does not. New tests are allowed when they also pass on the
  base commit.
- Isolate tests from network access and other uncontrolled environment behavior,
  for example with an audit hook that makes forbidden access observable.
- Establish the needed conditions: testing uncommitted edits requires a committed
  baseline and an uncommitted change.
- A skipped test supplies no evidence. For platform-specific behavior, record a
  run on a platform where the check executes.
- Assert actual results or messages, not only their count.
- Run a case that could block through a subprocess with a timeout.
- Show command exit status, output and absence of false success once per relevant
  claim. Check individual inputs in-process unless they need distinct command-level
  observations, such as timeouts. Avoid duplicated assertions across both levels.

### Worked example

One evidence item of a claim in Wirth's own [contract](../contracts/claims.md):

```markdown
## [failures_say_what_to_fix] When validation fails, I see every problem with its file and line, and the command exits unsuccessfully.
Issue: https://github.com/chalkbadger/wirth/issues/1
Tests: [tests/failures_say_what_to_fix/](../tests/failures_say_what_to_fix/)

- I leave out a claim's Issue line, and I still see the claim and its errors. `test_input_errors.py::test_missing_issue_does_not_hide_claim_or_its_errors`
```

The [test](../tests/failures_say_what_to_fix/test_input_errors.py) writes a
contract whose claim lacks its Issue line, once alone and once with a blank claim, and compares
the returned diagnostics with an exact expected list. An implementation that stopped
at the missing Issue line would fail that comparison, so the obligation isolates
error preservation.

## Review passes

For an initial review, read the proposed changes and their issue and PR discussion
against the documents on main, under [Shared decisions](product.md#shared-decisions).
If a required document or the current proposal's records cannot be read, report
the affected review as not performed and stop short of judging scope.
After corrections, follow the review skill's [final review](../skills/wirth-review/SKILL.md#final-review).

One reviewer applies the checks that bear on the change. Use the sections below
as a reference, not as a sequence or report outline. Do not report checks that
do not apply.

Title each finding with its location and affected claim or principle. Give it
six fields so a teammate can check it without consulting another finding:

- **Command and setup** — Give the revision, inputs and commands to reproduce it.
- **Expected** — State the result and cite the source that establishes it.
- **Actual** — Give the result you saw and how it differs. Mark an unrun check
  *not run*.
- **Control** — Change an input that should flip the result. Give the input and
  outcome, or mark the control *not run*.
- **Fix location** — Name the implementation (including documentation), evidence
  or contract to change and why. Identify the specification if the error is there.
- **Evidence type** — Distinguish what you observed from what the source documents.

Resolve findings through the specification's [build-and-review process](product.md#build-and-review).
Apply the [decision rule](product.md#refine-the-issue) to conflicts and the
[claim rule](product.md#contracts) to added detail or separate claims. Record the
resolution against the finding so another reviewer can see what changed and why.

A finding or recommendation that depends on how an external system behaves cites
that system's documentation or source at a pinned revision, or a recorded run with
the system's version, inputs and result. Without that it is marked **unverified**;
an unverified statement cannot block a PR or be the reason for a change.

### 1. Claim level

Report claims whose wording or evidence changes, or whose behavior the change
can affect. Follow changed shared code, helpers and fixtures to the promises
they affect, even when the claim and cited test text are unchanged. For each
affected claim, cite the source of the expected behavior under
[Adequate tests](#adequate-tests). Say what you tested or checked against the
source and what remains uncertain. If a check could not run, say why.
Summarize unaffected claims in one preservation statement when the comparison
supports it. Otherwise name the specific gap. Do not list unaffected claims.

Choose promising leads for detailed testing across the passes. When asked to
test every claim, select them all. For each selected lead, run the
same inputs on base and head. Try the changed condition both present and
absent, with and without each deferred input, existing special case, and supported
way of invoking the feature that can reach it. Vary one of those at a time. Compare the
project's user-visible outputs. Map each distinct difference to an agreed Success
item or report it as a finding. Group matching results when reporting them.

Use the [claim rule](product.md#contracts) to compare claims with the proposed
change and user-facing documentation. For each new claim, check the builder's
[closest-claim reason](#claims-and-evidence). Flag promises in that documentation without
supporting evidence. Review the wording of evidence items by
[Review an evidence sentence](product.md#review-an-evidence-sentence).
Judge claim and result text as rendered on GitHub, including hidden content and
unchecked links.

Compare claims and evidence items with the issue's Success items and report each
difference. For a claim wider than the issue asked, recommend the issue's
wording; for a Success item left unmet, name it.

Flag detailed rules repeated from contracts or reference sources, including claim
text, evidence descriptions and reference-table entries. Name both the copy and
authoritative source, and request replacing the duplicated detail with a source
link before recommending acceptance. Keep examples.

Compare with the merged contract. Record revised or removed claims and explain
why they changed. For a claim that lost protection, name what its checks no
longer catch. Record a kept claim whose earlier evidence missed a failure as
**kept; earlier evidence inadequate**, name the failure and explain the repair.

### 2. Evidence

For each evidence obligation of a selected lead, look for a concrete wrong
implementation that would pass its tests. Flag inadequate evidence by naming
the missed failure and the observation needed to catch it. For a weakened or
removed test, name the failure it caught and the remaining test that catches it,
or identify the protection lost.
Apply the [adequate-test rules](#adequate-tests), check test mapping and discovery,
and flag duplicated, tautological or unnecessary tests.

Inspect the [before-and-after record](#before-implementation); a passing result
alone does not supply it.

A planted-bug check deliberately changes the implementation to see whether tests
catch the error. Plant only mistakes an honest implementer could plausibly make;
deliberate sabotage is outside this pass's scope.
If run, publish the bugs, revision, reproduction steps, timeouts
and outcomes with the findings; explain acceptable survivors. Distinguish a
hypothetical missed failure from an executed check.
Choose plausible wrong results that the diff can introduce or leave less protected.
Follow changes through shared code and fixtures, and account for weakened or removed
tests. Try nearby valid and invalid inputs when both results could go wrong. Include
reachable [false success](#3-fail-loudly) and leave unrelated inherited conditions
out. Choose independent bugs before reading the author's bug list, then check both
sets for the affected behavior.

### 3. Fail loudly

Apply the [product principle](product.md#fail-loudly).
Look for success on ambiguous, missing, unexpected, external or skipped input.
Reuse cases already checked under [Evidence](#2-evidence) and report each result once.
Report only inputs an honest author could plausibly write. Deliberate obfuscation
is outside this pass's scope.
Prefer allow-lists that define accepted input over lists of forbidden cases.

### 4. Simplicity

Apply the specification's [scope rule](product.md#refine-the-issue) to the entire
change: code, tests, fixtures, documentation and records. Judge readability and
necessity. For every added file, ask what would be lost by deleting it or
replacing it with a pinned link; request concrete cuts before recommending
acceptance and name what must remain. Superseded material leaves the tree. Request
no unrelated improvements. A reviewer may recommend cutting built behavior the
issue did not require.
Recommend accepting new behavior only if it is required for a claim to be true.

### 5. Process

Lead the owner's review with blockers, relevant unverified work, and any
decisions for the owner. Name the checked head and what the change does. Say
what the automated tests protect and what worked only in a direct check. Group
promises with adequate evidence. Record each distinct finding once and link to
its record rather than repeating it. Keep minor observations separate from
blockers.

Check the [shared-decision requirements](product.md#shared-decisions) and published
results against the procedure below.
Name a human as the author or reviewer of text only when they wrote or reviewed
that exact text.
Never edit old comments; append corrections as new comments.
In the PR, record or link every known finding, including later or external reports.
Name the input and mismatch; identify unpublished local reviews. Before summarizing,
record each result in its finding or replies:

- **Verified** — Rerun the reproduction on the current head; record the revision
  and result confirming the fix. For wording or contracts, check and link the
  corrected passage at that revision.
- **Declined** — Give the reason; for defects handled elsewhere, link the owning
  issue or fix and state its status.
- **Open** — State remaining work, including unavailable checks.

When a rebase or a merge of the target branch is the only change to the head
since its final review passed, run the [clean-replay check](#clean-replay-check)
first. For any other head change, or when that check prints lines, follow the
[final review procedure](../skills/wirth-review/SKILL.md#final-review) to
determine which fixes to recheck.

#### Clean-replay check

Before merging, compare the PR's own changes at the reviewed head and at the new
head, in bash:

```bash
own() { { git diff --no-color --no-ext-diff --binary "$1...$2" ||
  echo "check failed: $1...$2"; } | grep -vE '^( |@@|index )'; }
diff <(own REVIEWED_BASE REVIEWED_HEAD) <(own NEW_BASE NEW_HEAD)
```

`REVIEWED_BASE` is the target SHA the final review recorded. `NEW_BASE` is the
target SHA the new head was rebased onto or merged with. The three-dot range
starts each diff at the merge base, so the check works for a rebase and a merge.
It compares changed lines, file names, renames, file modes and binary content, and
ignores context lines, line numbers and `index` lines.
When git can't compute a diff, such as for a SHA it can't find, the check prints
`check failed`.

- When it prints nothing, post the command and its empty output on the PR. The
  final review then carries to the new head once CI passes there.
- When it prints lines, run the final review again on the new head before merging.

The check covers only the PR's own changes. CI on the new head covers how the
target branch's changes work with them.

#### Minor review notes

A minor note is a finding or observation that doesn't block the merge.

- When its fix takes under about 10 lines, fix it in the same PR.
- Batch the PR's remaining minor notes into one follow-up issue, and link that
  issue from the PR.
- Overclaims inherited from the base branch go into that issue, whatever the
  fix's size.
- Don't file borderline wording at all.
  [Review an evidence sentence](product.md#review-an-evidence-sentence) says
  what counts as borderline.

Blocking findings follow the steps above. A note that is a separate outcome
follows the [outcome rule](product.md#shared-decisions).

For example, a review leaves three minor notes on one PR. One fix is a two-line
change, so the builder makes it in the PR. The other two go into one follow-up
issue, and the PR links it.

#### New Low items in final review

Record a new Low item as an observation when it concerns cleanup outside the
issue's requirements, settled decisions, and applicable claims and evidence
obligations. Record its Command and setup, Expected, Actual, and Control once.
Continue the review without an owner decision on the observation. The owner can
promote it to a finding.

Keep a Low item as a finding when it conflicts with an acceptance requirement or
leaves doubt about whether that requirement is met.

## Record execution results

For observed runs that compare files, publish the raw before-and-after inventories
with the comparison output in the PR as each run finishes.

Before publishing results, push the commit and put exactly that commit in a new,
empty directory by any method, such as a Git clone, an archive, an API or a
connector. The directory must match the published tree: every path with its
contents, file type and mode, and nothing else. Confirm through authenticated
repository access that the commit's full ID is the head of its branch. Run the
project's own checks and `wirth validate` there, with any Git metadata a check
needs. Record the repository, branch, commit, method, how the source and head were
checked, commands, results and platform in the PR. Missing or mismatched source,
or an unconfirmed head, leaves verification incomplete. Repeat after revisions.
State failures, skips and limits.
