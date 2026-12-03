# Contract: the release gate and procedure

For `deliver`. Classes and rule IDs: [risk-and-release.md](risk-and-release.md).
Platform detail (promotion, leases, recovery, the way back) is read live:
`design__reference__get` topic `workspace-changesets` and the tool contracts
([design-mcp.md](design-mcp.md)).

## The gate

**A. Required for every promotion**, by the agent or on the builder's word:

1. A passing validation bound to exactly this ChangeSet, not stale.
2. The latest verdict for exactly this ChangeSet is `approved` by
   `review-agent`, or a builder acceptance after the third round
   ([review-verdict.md](review-verdict.md)), or, within its scope, a valid
   SR-REVIEW declaration together with the builder's decision.
3. The current Production Release is captured (procedure step 2).
4. A live check is planned for every changed capability, or, within its
   scope, a valid SR-VERIFY declaration together with the builder's
   decision.

A builder "go" never replaces A. If A fails, fix the cause or say what is
missing; never promote.

**B. These make the release a builder decision:**

- the effective class is builder-decides, or a routine requires approval;
- a scenario is carried over as an accepted deviation, or the verdict is a
  builder acceptance, or the release relies on an SR declaration;
- something irreversible happens on activation (data, external effect);
- the live reference and the rollback contract do not confirm that the
  agent can return this target to the captured Release;
- the live promote contract requires human approval for this promotion;
- no builder is in this conversation (a run started by the daily check-in,
  or its subagent): such a run never makes anything live.

**Autonomous promotion** happens only when A holds and nothing in B applies.
Otherwise ask the builder: the change in business words, the concrete risk
and its effect, the way back, and the smallest decision needed ("Production
is risky" is no reason). An approval binds the exact ChangeSet; it is void
when the ChangeSet, its evidence or the base changes afterwards.

## Release procedure

1. Record the effective class and its reason
   ([risk-and-release.md](risk-and-release.md)).
2. Immediately before promoting, read the Workspace status. Capture the
   current Production Release id: it is the promotion lease
   (`expectedEnvironmentReleaseId`) and the way back.
3. If Production moved since validation: rebase, cut a new ChangeSet,
   validate, re-check the evidence and re-run the gate. A fresh lease is not
   fresh evidence.
4. Promote exactly the validated ChangeSet with `design__changeset__promote`.
   With a builder decision, pass `approval` with source `chat_confirmation`,
   a paraphrase of the decision and who approved. On autonomous promotion
   pass no `approval`. Never invent approval evidence; if the platform
   refuses, the release becomes a builder decision for that ChangeSet.
5. Read the result and the new Release id; attach both to the Task Run.
6. Verify live (below). Only then is the work item done.

An interrupted promotion: re-read the Workspace status and follow its
recovery guidance exactly. Never start a different promotion; never promote
a confirmed promotion again.

## Live verification

Check each changed capability in Production read-only: projection reads,
pages opened and screenshotted, rebuild status of changed projections. If
only a real write could prove it, ask the builder.

## Rollback

If live verification shows a regression clearly caused by the new Release,
and returning to the captured Release does not worsen data or external
effects, return to it at once by the way the live reference and the
rollback tool contract give for this target (`rollback_environment` needs
an explicit `environment`), verify, and tell the builder. Otherwise ask
first. If the platform refuses the rollback, do not retry: tell the builder
in plain words what the reference says they can do. After a rollback the
item goes back to `in-progress`, the record to `rolled-back`; fix the cause,
validate, review and run the gate again.
