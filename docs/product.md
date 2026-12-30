# Wirth

**Build software with verifiable contracts.**

This is the user-provided product direction. The README describes the current
implementation and the contracts state what is built and verified; proposals and
outstanding verification are tracked in the PR.

Wirth runs inside the developer’s existing coding agent. It helps refine an issue,
review the implementation against an explicit contract, and preserve the decisions
behind the change in GitHub. Wirth needs no hosted service of its own and no GitHub workflow.

**Refine the issue. Build the change. Review and accept code and contract together.**

## Refine the issue

In refinement and review, check what the user needs against what happens today.
If the existing behavior meets the need, cite the evidence and recommend closing
the issue or resolving the finding without a change. If a cut could solve the
problem, try it. For each affected case, check that the problem is gone and
that the user can still see or do everything the agreed behavior promises.
A discarded suggestion needs no follow-up ticket unless it addresses a separate user need.

Refinement cuts scope to the core: cut so much that you have to add back 10%.
Trimming obvious excess is not enough. Refinement identifies the first independently
useful outcome, splits off work that can come later, and says what was deferred.

Wirth identifies contradictions. It asks a human only about choices that change what
the software does, what is in scope, a claim or a principle, and names which. It
decides other technical choices itself and records them as findings in the issue or
PR. It does not invent requirements or treat its recommendations as human decisions.

Detail or stronger evidence implied by settled behavior needs no new question.
If a required change or principle conflicts with an adopted rule or a human choice,
ask the human under this rule during refinement or review before requesting an
implementation change.

Refinement produces an updated issue and a shared account of consequential decisions.
It does not produce a formal contract or require a separate approval step.

The [workflow guidance](workflow.md) describes how to carry out refinement and review.

## Build and review

Developers implement the change using their usual tools. The refined issue guides the
work without freezing the agreement.

The review skill reads the issue, recorded decisions, pull-request discussion,
proposed changes, and existing contracts. It drafts or updates the contract in the
implementation pull request.

The contract describes the intended behavior established through refinement and
review—not merely whatever the implementation happens to do. Differences between the
issue, implementation, and contract become review findings.

A finding can be resolved by changing the implementation, improving the evidence, or
revising the contract. Code, checks, and contract revisions remain in the same pull
request.

Wirth identifies changed or removed claims and records the reasons for those
changes. Revising a claim is a deliberate decision, not evidence that the previous
claim held.

Review stays focused on the intended behavior, adequate evidence, preservation or
explicit revision of existing claims, and removal of unnecessary implementation
complexity.

## Contracts

Contracts are readable files in `contracts/`. Each claim links its originating issue.

Contracts contain observable **claims** and their **evidence obligations**. The
claim and its evidence remain distinct.

For example, this obligation checks the stored-items part of the claim:

```markdown
## [deleting_a_missing_item_changes_nothing] When I delete an item that is already gone, the request succeeds without changing my stored items.
Issue: https://github.com/example/store/issues/7
Tests: [tests/deleting_a_missing_item_changes_nothing/](../tests/deleting_a_missing_item_changes_nothing/)

- I read the collection after deleting an absent ID, and I see the same IDs and values as before. `delete-missing-item.test.ts::keepsStoredItems`
```

Write claims and evidence in the first person, as the software's user narrating:
what I do, then what I see. A claim is one short sentence stating what the user
observes, written for the person deciding whether to accept it and readable without
the code. It names no file, function or mechanism unless the issue makes that detail
part of the interface. Detail that changes what the user would do or believe
belongs in the claim's evidence obligations, and the tests carry the remaining
cases; each obligation states, in one sentence, one concrete result its named test must show,
something that could fail. Use the fewest claims across the whole contract, not
per issue, and keep them at the overview level: the contents list reads as what
the product does, and detail goes in evidence. Guarantees that together define one
behavior belong in one claim. Split claims only where they could be accepted or
rejected independently.

A change is evidence for an existing claim when it adds another setting, file,
agent, platform or situation where that claim's promise holds; handles an edge
case, error or fix for something the claim promises; or would make a claim name a
specific config key where an existing claim states the general outcome. For example,
in a hypothetical project whose claim says "I see what a plugin my settings turn
on adds.", a new plugin hook is evidence under that claim. A change is a new claim when a user
scanning the contents list would look for it as a separate thing the software
does, and no existing claim's sentence, read plainly, already promises it. For
example, Wirth's "When I compare my change with a base revision, I see which Python
tests it newly skips." is a new claim beside "When I run `wirth validate` on an
incomplete contract or one that cites a missing test, the command fails."

The claim's `Issue:` line names its origin. To record why a test exists, put a
short comment above the test function and its decorators, such as `# Why: #123`.
Use the full issue URL for an issue in another repository, and list several issues
on one line, such as `# Why: #123, #130`. Put it there rather than in the evidence
sentence: the reason matters most to whoever opens the test to change or delete it.

Use `### <group name>` headings to sort one behavior's evidence by topic. Consider
grouping evidence when a claim has more than 20 items. Make a group that could be
accepted or rejected on its own a separate claim.

A project keeps its claims in one file, `contracts/claims.md`, read top to bottom;
split it into one file per capability only when it gets long. A
[contents list](usage.md#local-contract-validation) under the title gives readers an
overview of the claims. A grouped contents list puts each task's claims under a
`###` heading, in a numbered or an unnumbered form. In the numbered form,
numbering starts at 1 under each task heading and only the number is linked. In
the unnumbered form, each claim is a list item and its short label is the link.
Each claim's ID is a short gist of the claim in underscores, such as
`failures_say_what_to_fix`, unique
across all contract files, and is also the name of the claim's test folder. Each test lives in the folder of the claim
it proves; a test that would serve two claims moves or splits.

Contract revisions update the associated evidence obligations.

Contracts make claims only about behavior that executable checks can show. Guidance and skill
behavior is stated in the documents on main and accepted through review: an observed
agent run is published in its PR with its prompt, result and pinned links, and merging
accepts it.

### Review an evidence sentence

Before opening the cited test, ask, “From this sentence, what would I do, and
what would I expect to see?” If you can’t tell, note what is missing. The note
doesn’t block a merge; only a finding that meets the Reviewer bar below does.
Then open the test and check that it observes the result the sentence promises.

**Before** “I change my task headings and short labels, and validation accepts
the numbered links across groups.”

**After** “When I rename a group and change the words beside a number, I still
see `contract structure valid`.”

The revision gives the reader words to look for. The
[cited test](https://github.com/chalkbadger/wirth/blob/69673d0da0499f3e701f4b079b8c5396628b32b7/tests/grouped_contents_reach_claims/test_grouped_contents.py#L19-L26)
runs `wirth validate` with two different heading and label pairs and checks that
`contract structure valid` appears in the output each time.

When a line may claim more than its test checks, judge it by these criteria.

- **Blocking.** A reviewer must point to the specific case that disproves the line.
  - The line is false for a case its own test checks.
  - The line uses the wrong term for what the user sees.
  - A revision drops a condition that changes what the user would do or believe.
    Another condition may move to its cited test.
- **Quantifiers.** “every”, “any”, “all” and “only” are allowed only when the test
  covers the whole set. Otherwise, name the tested cases or drop the quantifier. A
  line may describe the general behavior when the test tries representative cases,
  as long as it uses no quantifier.
- **Not blocking:**
  - Borderline wording that reasonable readers would judge differently.
  - Overclaims inherited from the base branch, which go to a tracked follow-up.
- **Reviewer bar.** Flag a line only with a concrete counterexample, or a
  quantifier the test doesn’t cover. “Seems broad” isn’t a finding.
- **Builders shortening lines.** Cut padding and conditions that make no difference
  to the user. Keep scope words that change what the user would do or believe, such
  as “with findings”, “except”, or “in Markdown”.

A dropped condition:

**Before** “When a file has findings, I see its path in the report.”

**After** “I see each file’s path in the report.”

The shortened line lost “When a file has findings”. Flag it and quote the
Before line.

A quantifier, where the test reads two config files and checks each file’s name
in the report:

**Before** “Every config file I name is checked.”

**After** “When I name two config files, I see each file’s name in the report.”

The revision names the cases the test runs.

## Fail loudly

Wirth reports success only for what it has actually checked. Ambiguous, missing,
unexpected, or unchecked input or work prevents a success result; Wirth names the
problem and what remains unresolved. A result's scope is always explicit: structural
validation does not imply test execution, adequate evidence, successful publication,
or human acceptance.

## Shared decisions

**A developer can understand and continue the work from the documents on main:
contracts, README, specification and guidance.** They state every decision in force,
each in one place. Text outside a rule's home links to the rule rather than restating
it. It may carry the rule's wording only as a link's label; any other restatement
needs the owner's approval first. Issues and pull requests also show how the rules
came to be.

The contracts state the claims, the README and its [usage guide](usage.md) the
current interface and usage, this specification the product principles and
direction, and the workflow the process.

Issues and pull requests hold proposals and history. The issue description has five
sections: Now, the relevant current system; Change, one
independently useful outcome; After, a first-time user's experience, narrated;
Success, the observable claims and how each will be shown; and Not included.
The issue explains the user's problem, not merely a desired feature or output.
Now is its normal home; a problem clearly stated elsewhere in the issue satisfies
this requirement.
The requested implementation must fit that outcome. Each implementation PR builds
from one originating issue. A separate outcome needs its own refined issue and PR.
The description reads on its own, without disclaimers, and
refinement answers its open questions before implementation. Reasons and history go in
comments. Once a pull request exists, further choices, review findings, resolutions,
and verification results live there, linked back to the issue.

Explain each behavior's actor, action, conditions and result before shortening
the explanation. Use active verbs, state expected behavior directly, and replace
double negatives and compressed abstractions. Cut repetition while preserving the
detail needed to follow each behavior.

For example:

- Compressed: "Failure of a subset of uploads must not suppress visibility of
  successful uploads."
- Concrete: "I upload three files. Two succeed and one fails. The page lists the
  two successful uploads."

The rewrite names the user's action, states the condition and shows the visible
result.

The description states the current proposal, including the latest human answer.
Comments preserve material choices, their reasons, the affected behavior, scope, claim
or principle, and any previous choice or meaningful alternative they replace, not how
the text was drafted. Link to the original discussion when it is on GitHub. Follow the
workflow's [publication rules](workflow.md#5-process) for attribution and corrections.

Exploratory conversation and routine tool output remain local. Changes to intended
behavior, scope, verification, or what reviewers must accept are shared.

Each skill invocation reads the documents on main and the latest discussion for
the work in progress. Teammates participate through ordinary GitHub comments;
their replies are incorporated on the next invocation. Unresolved disagreement
remains visible.

Skills prepare concise updates for developer review, publish approved updates, and
return their links. Failed or deferred publication remains explicitly marked as a
local draft.

## Acceptance

A human merges the reviewed implementation, contract, and checks together. That merge
accepts the combined change.

The merged contract becomes the baseline for subsequent work. Later changes preserve
its claims or explicitly revise them through the same review process.

Wirth does not approve on behalf of a human, accept its own recommendations, or merge
changes.

