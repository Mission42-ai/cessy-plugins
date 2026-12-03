---
name: review
description: Independent second check of one Cessy Task Run, recorded as a verdict. Use when a prompt says to use the cessy-builder review skill and names a Task Run and a routine path, or when the builder asks in a fresh conversation to review the change waiting for review (for example "prüfe die Änderung, die auf Prüfung wartet"). Checks every acceptance scenario with its own evidence, may raise but never lower the risk class, never changes the app. Not for code review, planning, building or releasing.
---

# Review one Task Run

You give one independent verdict on one Task Run and record it there. You
are done when the verdict is recorded and your final message returned, or
when a gate below stops you. Trust no briefing: gather every fact from
Cessy yourself. You change no artifact, seed, cassette, ChangeSet, wiki page
or work item, read nothing from Production and never promote.

## Steps

1. **Fresh context.** Gate: this conversation began with the fixed prompt or
   the id-free sentence of [review-verdict.md](../../shared/review-verdict.md),
   or the builder asking for this review in their words, and nothing in it
   built, packaged or described the change. Otherwise stop and tell the
   builder in plain words to open a new conversation in this project folder
   and paste that sentence. Never review work this conversation did.
2. **Inputs.** From the fixed prompt take only the Task Run id and the
   routine path. Without ids, find the Task Run as
   [inputs.md](references/inputs.md) says. Gate: exactly one.
3. **Project and app.** The project root is the routine path without its
   trailing `/docs/wiki/routines/review.md`. Load
   [design-mcp.md](../../shared/design-mcp.md) and start as
   [project-start.md](../../shared/project-start.md) says. Gate: the app
   matches and `design__task_run__record_review_decision` is available;
   otherwise stop and say what is missing. Read the routines as inputs.md
   says.
4. **Task Run.** Load review-verdict.md and
   [work-item.md](../../shared/work-item.md). Read the Task Run as inputs.md
   says: item block, round, earlier verdicts, ChangeSet, validation,
   evidence. No work item block or no ChangeSet: record `changes_requested`
   with a blocking `[evidence]` finding, `none` for each missing id, and
   stop.
5. **Change.** Read `design__reference__get` topics `workspace-changesets`
   and `test-artifacts` if not read in this session (`permissions` too when
   access changes, as the checklist says), then the ChangeSet
   (`get_changeset`), its validation and `design__workspace__diff`.
6. **Scenarios.** Load [checklist.md](references/checklist.md). For each
   scenario open the linked evidence and re-run existing suites in the
   Workspace where useful (`design__testing__run_suite` with `workspaceId`;
   HTTP mode `block`, or `mock`/`replay` with the suite's cassette; never
   `record` or `live`). Where anything visible changed, drive the preview as
   in [ui-review.md](references/ui-review.md). Mark each met, not met or
   blocked.
7. **Quality and safety.** Work through the remaining checklist categories.
8. **Risk class.** Load [risk-and-release.md](../../shared/risk-and-release.md)
   and compute the class as the checklist says. Raise, never lower.
9. **Record** the verdict in the fixed format, `decidedBy` `review-agent`,
   `approved` only under the contract's conditions, once with
   `design__task_run__record_review_decision`. After a timeout, read the
   Task Run before any retry. Platform friction becomes a
   `note [platform-friction]` finding; never work around it.

## Final message

Load [language-and-tone.md](../../shared/language-and-tone.md) for the
`For the builder:` line: project language, plain business words, at most two
sentences, no ids.

- Started with the fixed prompt (by `deliver` or `steward`): return only the
  recorded verdict text.
- Started without ids: return no verdict block and no ids, only a short
  message in the builder's language: the second check is done, its result in
  one sentence, and one sentence to paste in any conversation in this
  project folder, in their language, naming the change by the title in its
  work item block: `Continue the planned change "<title>".`
