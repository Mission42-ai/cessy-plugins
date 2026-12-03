# Finish: release, live check and every ending

Step numbers match SKILL.md. The gate, the procedure, the live check and the
rollback are defined in
[release-procedure](../../../shared/release-procedure.md); how a delivery
ends in "How a delivery ends" of
[delivery-summary](../../../shared/delivery-summary.md). This page adds the
tool sequence. Parameters come from the live tool contracts.

## 8 Effective risk class

1. Compute it as [risk-and-release](../../../shared/risk-and-release.md)
   says, with the rule bullets of every routine.
2. Checkpoint `Risk class: <class>: <reason> [<rule IDs>]`; the same line in
   the item (no new revision); `risk_class` in the record.
3. Relying on a declared loosening: name the declaration and its decision
   page in a checkpoint and under `## Decisions made during delivery`.

## 9 Release gate and procedure

1. Revision check (SKILL.md), then part A of the gate. If A fails, fix the
   cause or tell the builder what is missing; never promote.
2. Part B applies: `design__changeset__review` so the change package can be
   looked at, then `design__task_run__request_input` (blocking) and the same
   question in chat: the change in business words, the concrete risk, the
   way back, the smallest decision. Record the answer with
   `design__task_run__answer_input`. No builder in this run: stop there.
3. The procedure: `design__workspace__status` immediately before; capture
   the current Production Release id; `design__changeset__promote` with
   `expectedEnvironmentReleaseId`, and `approval` only for a builder
   decision. A refusal: [recovery.md](recovery.md), Lease conflicts.
4. Read the result; attach both Release ids; fill `release`,
   `previous_release`, `released_by` in the record, keeping `status`
   `in-progress` until the live check (no log line).

## 10 Verify live

Read-only, without `workspaceId`: `query_projection_data` for changed
views, `get_projection_rebuild_status` for changed projections, the live
page opened and screenshotted with nothing submitted
([browser-qa.md](browser-qa.md)), `list_errors` since the release. Only
within a valid SR-VERIFY declaration and on the builder's yes may this be
left out; the summary then says so.

**Rollback** on a regression, as release-procedure says: read
`design__reference__get` topic `workspace-changesets` and the rollback tool
contract for this target, return to the captured Release, check again.
Record `rolled-back` with `rollback_release` (log line), item to
`in-progress`, checkpoint status `running`, phase `editing`. If the
platform refuses the rollback, do not retry: add a `Blocked:` line, tell
the builder in plain words what the reference says restores the previous
version, and report the platform friction.

## 11 Released and verified

1. Summary in chat as delivery-summary says. Screenshots: show them in the
   conversation where the client displays images, otherwise save them
   under `docs/files/screenshots/<item ID in lower case>/` and link them;
   never in `docs/wiki`, never committed.
2. Record `released` with every key delivery-summary requires;
   `## How it was checked` names the screenshots attached to the Task Run.
   Log line linking the record.
3. Item to `done` (board `Move item`; work log: one finished line under
   `## Done and cancelled`, [where-work-lives](../../../shared/where-work-lives.md)).
4. `design__task_run__complete` with `completionType` `other` and a summary
   starting `Released`.
5. `design__workspace__close` for this item's Workspace.

## Spike answered

No ChangeSet, review, release or delivery record. Show the evidence to the
builder in plain words and ask for their decision. Write it as a decision
page and close the write (no log line). Then `design__task_run__complete` with a summary
starting `Not released: spike answered`, `design__workspace__close`, and
the item to `done`, its finished line linking the decision page.

## Stopped by the builder

`design__task_run__cancel`, record `abandoned` (log line), item
`cancelled`. The Workspace stays open. Say that nothing went live.

## Program

After a sub-item ends (`done` or `cancelled`), read its program. If no
sub-item is open any more, move the program: `cancelled` when every
sub-item was cancelled, otherwise `done` (work log line
`| done <date> | sub-items <IDs>`; board `Move item`).

## Before you stop, at any point

Send the upstream reports collected so far, including the reviewer's
`platform-friction` notes, as
[interventions-and-feedback](../../../shared/interventions-and-feedback.md)
says; one that cannot be sent is recorded as "not sent". Waiting states
(review, a builder decision, a blocker) count as stopping.
