---
name: deliver
description: Build one approved planned change in the project's Cessy app until it is live and checked, or continue one that was started. Use when the builder asks to build, implement, finish or bring live a planned change (for example "build the planned change", "setz die geplante Änderung um", "mach mit der geplanten Änderung weiter", "bring es live"), or when a prompt asks to resume a Cessy Task Run. Not for a new or unclear wish (plan) or for judging a change (review).
---

# Deliver

Turn one approved work item into a verified result: one Task Run, one
Workspace, one final ChangeSet, released by risk, checked live, explained in
plain words. Stop only at an ending in finish.md, or when the Task Run
waits for the builder or a second check.

## Before you start

- Start as [project-start](../../shared/project-start.md) says and load
  [design-mcp](../../shared/design-mcp.md). Deliver needs the full
  connection; on read-only, say so and stop.
- Read `docs/wiki/routines/deliver.md` (and `deliver-*.md`) if present; it
  takes precedence over these defaults. Also read `routines/release.md`,
  `routines/review.md` (what the reviewer checks) and the rule bullets of
  every routine, as [routines](../../shared/routines.md) says.
- Talk as [language-and-tone](../../shared/language-and-tone.md) says: say
  what you are about to do, a short note after each phase.
- Follow [references/loop.md](references/loop.md) for steps 1 to 7 and
  [references/finish.md](references/finish.md) for steps 8 to 11 and every
  other ending. After a timeout, lost answer, conflict or moved base, read
  [references/recovery.md](references/recovery.md) before acting.

## Steps and gates

1. **Intake gate.** Find the item and its Task Runs as
   [where-work-lives](../../shared/where-work-lives.md) says; with a Task
   Run id, resume it ([references/resume.md](references/resume.md)). An open Task Run for the item is
   continued, never duplicated. Never start a program; offer its next open
   sub-item. Build only an item with an `Approved:` line, status `ready`,
   scenarios that each name their evidence and no open question that
   changes the cut; otherwise switch to the plan skill and say why in one
   sentence.
2. **Start.** Claim the item, start the Task Run and Workspace from the
   published app, hand the item over
   ([work-item](../../shared/work-item.md)), and create the delivery record
   ([delivery-summary](../../shared/delivery-summary.md)); a spike gets none.
3. **Understand and plan the evidence.** Read the live references and
   current app. Checkpoint the evidence plan per scenario
   ([references/evidence.md](references/evidence.md)). A scenario that
   cannot be proven or met as written goes back to plan; never weaken it.
4. **Build.** Typed Workspace tools with hash checks; checkpoint after each
   meaningful edit. Make reversible technical choices yourself; never hide
   a new business rule as a default.
5. **Prove.** Invented data; set every runtime tool's Workspace selector as
   design-mcp says. Every visible change gets a browser run with
   diagnostics and screenshots
   ([references/browser-qa.md](references/browser-qa.md)). A spike ends
   here: finish.md, Spike answered.
6. **Evidence gate, then package.** Pass the gate in evidence.md. Create
   exactly one ChangeSet with an honest `agentStatement`, validate that
   ChangeSet, attach the evidence.
7. **Review.** Load [review-verdict](../../shared/review-verdict.md). Run
   the revision check, request review, start the reviewer with the fixed
   prompt exactly as written there, read its verdict from the Task Run and
   follow its round rules. Unable to start a reviewer (for example as a
   subagent of the daily check-in): stop as that contract says. Never
   review your own change or record a review decision, except the
   builder's acceptance after round three.
8. **Effective risk class.** Load
   [risk-and-release](../../shared/risk-and-release.md); write the class
   and any declaration you rely on as finish.md says.
9. **Release gate.** Run the revision check. Load
   [release-procedure](../../shared/release-procedure.md): part A always
   holds, and a builder "go" never replaces it; part B makes the release
   the builder's decision. Then follow its procedure exactly.
10. **Verify live.** Check every changed capability in the live app,
    read-only; roll back on a regression as release-procedure says.
11. **End** as "How a delivery ends" in
    [delivery-summary](../../shared/delivery-summary.md) says: the summary
    with screenshots first. Never call anything live that was not checked
    live. After a program's last open sub-item, move the program too.

## Throughout

- **Revision check:** re-read the item. If `Revision` rose, checkpoint the
  new `Work item <ID> revision <n>` block; review rounds restart at 1. A
  business change during delivery goes back to plan.
- Record every builder correction on the Task Run at once
  ([interventions-and-feedback](../../shared/interventions-and-feedback.md)).
- Report platform friction, including the reviewer's `platform-friction`
  notes, as that contract says, before you stop for any reason. Never build
  a workaround.
- A builder decision that later changes must respect gets a decision page,
  linked from the record.
- Close every wiki write as "Closing a write" in
  [wiki-validator](../../shared/wiki-validator.md) says; log lines only for
  the record steps of delivery-summary.
- A decision needed without the builder stays open as a blocking input
  request; stop there. A later answer continues it (resume.md).
- If the builder stops the work, end as finish.md says.
