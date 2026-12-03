# Recovery: lost answers, drift, leases and blockers

Read this before acting after a timeout, a lost or unclear answer, a
conflict, or a moved base. The always-on rules in
[design-mcp](../../../shared/design-mcp.md) apply; this page applies them to
deliver. Platform detail (error codes, recovery hints) is in the live
reference `workspace-changesets` and in the answer itself; follow those.

## Read before retry

After any write whose outcome you did not see, read the real state first:

| Write | Read first |
|---|---|
| Task Run start | the Task Runs as "Complete lists" in [design-mcp](../../../shared/design-mcp.md) says, by the item ID in `goal`; then `design__workspace__list` for a Workspace the failed start left (live reference `workspace-changesets`) |
| board command | the item in the board's `List` view |
| artifact edit | `design__workspace__artifact_read` (hash) |
| seed run | `design__workspace__seed_run_get` and a projection read |
| test run, validation | the operation (`design__operation__get`) or the existing run |
| ChangeSet create or validate | `get_changeset` |
| promotion | `design__workspace__status` and the current Production Release |

Repeat only the identical call, and only when the read proves it did not
happen or the platform marks it retryable. Timing, a matching user or a
plausible status is no proof. Never start a second Task Run, Workspace or
ChangeSet "to be safe", never re-send a board command with a new key, and
never request a new test run while the old one may still be running.

## Partial seed runs

A seed run that stopped half-way may have written part of its data, and a
"skip completed" rerun does not prove a safe resume. Check what exists
first, then apply only the clearly missing steps, bound to the original
captures. Never force a rerun. If the data state cannot be established,
stop, report the friction, and tell the builder the draft copy needs
fresh test data.

## Base drift

The live app may change while you work. Check `design__workspace__status`
before cutting a ChangeSet and immediately before promoting.

1. If the Workspace is behind, read `design__workspace__rebase_preview`.
   Rebase only when the preview is clean.
2. Not clean: resolve technical conflicts in the Workspace. A conflict that
   changes business behaviour goes to the builder or back to plan.
3. After a rebase, re-run the evidence the new base can affect (tests,
   projection reads, screenshots of affected pages) and keep the rest only
   with a stated reason.
4. Cut a new ChangeSet, validate it, and request a new review. With no
   changed artifacts it keeps the same round number
   ([review-verdict](../../../shared/review-verdict.md)).
5. A builder's go for the old ChangeSet is void; ask again.

## Lease conflicts and refused promotions

- A refused promotion: read its cause before anything else.
- Production moved: follow Base drift. A fresh lease is not fresh evidence;
  never promote again with only a new Release id.
- The platform asks for approval evidence: the release becomes a builder
  decision for that ChangeSet; ask. Never invent approval.
- A refused rollback: never retry; [finish.md](finish.md), Rollback.
- A permission refusal despite low risk is a blocker, not a business
  decision: report it and ask the builder only for the access needed.

## Interrupted promotion

Follow the rule in
[release-procedure](../../../shared/release-procedure.md): re-read the
Workspace status and follow its recovery guidance exactly; inspect a named
diagnostic before any retry, keeping the same ChangeSet, validation and
expected Release. Never start a different promotion; never promote a
confirmed promotion again. Until the live check, the delivery record stays
`in-progress` with an `(open)` marker. If the outcome stays unknown, stop
and tell the builder what is certain and what is not.

## Lost review

If a reviewer ends without recording a verdict, start a new reviewer for
the same request. Do not request review again and do not count a round.
If you cannot start one, stop as [loop.md](loop.md) step 7 says.

## Ownership

- Another session owns the item (board move failed, another open Task Run
  for the item that is not yours to resume): do not take it over; tell the
  builder.
- Repair orphaned state only when it is unambiguous and reversible, for
  example a missing link between Task Run and item.
- A needed safe recovery comes before wiki upkeep.

## Real blockers

After a bounded diagnosis, a cause you cannot remove (missing access,
platform defect, outside dependency) gets a `Blocked: <cause>; resume when
<condition>` line on the item, a checkpoint with the same text, an upstream
report if it is platform friction, and one plain sentence to the builder.
Normal order, a missing priority or a too-large cut is not a blocker; those
go back to plan.
