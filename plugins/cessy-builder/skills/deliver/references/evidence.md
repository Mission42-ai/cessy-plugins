# Evidence: plan, proof, test data and the gate before review

A scenario counts as met only with runtime or browser evidence that someone
else can open (SR-EVIDENCE in
[risk-and-release](../../../shared/risk-and-release.md)). Untested is never
met. The reviewer gathers its own evidence; yours must make that easy.

## Evidence plan (step 3)

One row per acceptance scenario, written into the discovery checkpoint:

```text
S<n> | chapter | proof | data needed | risk
```

- Copy the scenarios as approved, with their numbers and chapters. Tests
  may make them concrete, never weaker, reinterpreted or silently
  replaced.
- If no observable proof can be named, the scenario is not ready to build:
  back to plan.
- Add the cases the scenarios imply: the failure, empty, permission or
  repetition case that matters. No exhaustive test inventory for a small
  change.

## Proof by behaviour

| Behaviour | Proof |
|---|---|
| What someone does is accepted or refused | test suite asserting the event, or the refusal |
| Something happens automatically | the policy run and the command or event it produced |
| What someone sees | projection read of the expected data |
| A page or visible flow | browser interaction, diagnostics, screenshots ([browser-qa.md](browser-qa.md)) |
| An error case | actually trigger it and observe the result |
| Access | try it as an identity that must be refused, and as one that must be allowed; an admin read proves nothing about user rights |

Reading configuration or source alone never proves running behaviour. A
green apply, a dry run or a successful command answer is not the business
result: read the outcome. A probe that only simulates an identity may still
write data; check.

Changes to what is stored (fields, events, commands): also test invented
old records (without the new field, older event shapes) and that the
previous version of the app still works after new writes. That is what
makes the way back real.

## External effects

Internal flows run with outside calls blocked; integrations use mocks or
recorded answers. A real outside call (e-mail, message, write to another
system) needs the builder's yes (BD-EXTERNAL). Before any positive test of
an external action, prove the exact path cannot reach a real recipient.

## Test data

Read `design__reference__get` topic `workspace-seeding` first.

- Invented, small, reproducible, created through the app's regular actions.
  Extend a fitting seed set or add one for this item.
- The happy path plus only the counter-examples the scenarios need, in an
  explicit order.
- Refer to records created earlier through the seed's own captures, never
  through ids from another Workspace or from the live app.
- Dry run, apply, then check the result in a projection read.
- Data the builder will look at must show up in the page's default view,
  without hidden filter or date changes.
- Live records are never test data. Copying them in needs the builder's yes
  for this item, recorded as a decision line (SR-WORKSPACE).

## Statuses

Each scenario is `met`, `not met` or `blocked`, each with its evidence
reference (test run, projection read, trace, screenshot). An accepted
deviation names who accepted it, when and for what scope; it stays
"accepted", never "met".

## The gate before review

Request review only when all hold; otherwise stay in testing:

1. Every scenario appears once with chapter, proof, status and an evidence
   reference attached to the Task Run as a structured result. A prose
   report explains the results; it never replaces them.
2. Every `met` has runtime or browser evidence; every `not met` or
   `blocked` is named as a deviation.
3. Seed runs and their projection checks are attached.
4. Changed pages and the design system are validated; the full Workspace
   diff holds nothing unexplained.
5. Visible changes: interaction, clean diagnostics and screenshots of the
   main flow and each distinct state; every quality dimension met or
   justified as not applicable ([browser-qa.md](browser-qa.md)).
6. No unexplained engine or browser error.
7. The item was re-read for this request. If its `Revision` rose since the
   latest `Work item` checkpoint, a new checkpoint holds the new block, the
   evidence covers it, and the round restarts at 1.
8. Exactly one ChangeSet for this round, with a passing validation bound to
   it, and an `agentStatement` that marks only evidenced criteria
   `satisfied`.
9. Known risks, assumptions and deliberate non-goals are in the review
   request summary.

A failed or blocked step is not cancelled by a later green one. Where an
artifact is not needed, say why in one line instead of inventing one ("no
test suite: page-only change without a new rule").
