# Deliver loop: tool sequence for steps 1 to 7

Step numbers match SKILL.md; steps 8 to 11 and the other endings are in
[finish.md](finish.md), resuming a Task Run in [resume.md](resume.md). Tool names follow
[design-mcp](../../../shared/design-mcp.md); parameters come from the live
tool contract (`design__tool_contract__get`), never from memory.

## 1 Intake

Read the items from the board's `List` view or `work-log.md`, and the Task
Runs as "Complete lists" in [design-mcp](../../../shared/design-mcp.md)
says (status `all`, limit 100, filter locally); match the first token of
`goal` with the item ID. Skip programs: they have no Task Run. If the
builder names no item: an item already `in-progress` comes first, otherwise
the first `ready` item; name it in one plain sentence, without its ID.

## 2 Start

1. Claim. Cessy-board: the `Move item` command through `execute_command`
   (no `workspaceId`, fresh UUID `idempotencyKey`), then read the item back
   from the `List` view. Only if your move succeeded, go on. Work log: move
   the block to `## In progress` and set `Status: in-progress`.
2. `design__task_run__start` with `goal` = `<ID> <title>` and a Workspace
   from the published app (created by the Task Run, or
   `design__workspace__create` from published with the item title as
   `name`).
3. First checkpoint (phase `discovery`, status `running`) and item resource
   exactly as [work-item](../../../shared/work-item.md) Handover says.
4. Add `Task Run: <id>` to the item (board: `Update item`; work log: edit
   the block).
5. Not for a spike: create the delivery record with `work_item`,
   `task_run` and `workspace`. Close the write with a log line linking the
   record.

## 3 Understand and plan the evidence

1. `design__reference__get` for each area you touch (deliver topics in
   design-mcp, with `permissions` when roles, permissions, login or tenant
   boundaries change); read only the pages the step needs.
2. Read the current state: `design__model__get_domain_model`,
   `get_playbook`, `design__page__inspect` and
   `design__page__dependencies_inspect` for affected pages, seed sets and
   test suites. Stop when you know the existing capability, the real gap,
   reusable parts and the smallest change; usually ten reads or fewer.
3. `design__workspace__status`; if the base is behind, handle it now
   ([recovery.md](recovery.md), Base drift).
4. Checkpoint (phase `discovery`): those four findings and the evidence plan
   ([evidence.md](evidence.md)).

## 4 Build

1. Existing artifact: `design__workspace__artifact_read`, then
   `design__workspace__artifact_patch` with `expectedHash`. New artifact:
   `design__workspace__artifact_upsert`. Pages and the design system: the
   `design__page__*` and `design__page_design_system__*` tools.
2. One write at a time; read the confirmed result before the next.
3. Extend what exists; add elements only for a new business meaning, no
   fields for imagined future needs. A spike builds only what its question
   needs.
4. Before renaming or removing anything pages or data use, inspect page
   dependencies; on live use it is BD-BREAKING.
5. Checkpoint (phase `editing`) with `changedArtifactRefs` after each
   meaningful edit.

## 5 Prove

1. Before each runtime call, read its tool contract for the Workspace
   selector and its default, and set it to this Workspace. No selector, real
   credentials or an outside effect: only with the builder's yes
   (BD-EXTERNAL, design-mcp).
2. Data: [evidence.md](evidence.md), Test data.
3. Tests: `design__testing__dry_run_spec`, then `design__testing__run_suite`.
   Long checks: follow the operation's `nextAction`.
4. Reads: `query_projection_data` with `workspaceId`.
5. Visible changes: [browser-qa.md](browser-qa.md).
6. Attach every test run, preview and screenshot; checkpoint the scenario
   status.

## 6 Package

1. `design__page__validate` for changed pages;
   `design__page_design_system__validate` when the design system changed.
2. `design__workspace__status` (base still current?), then
   `design__workspace__diff`: every changed artifact is explained by a
   scenario or a recorded decision. Remove the rest.
3. `design__change__summarize`.
4. `design__changeset__create` with `agentStatement`: `title` = the result
   in business words; `taskStatement` = `<ID> <title>` and the goal;
   `criteria` = one per scenario, `S<n> <short name>`, `satisfied` only with
   evidence, else `unmet` or `not_assessed`; `notes` = assumptions and
   decisions made.
5. `design__changeset__validate` on exactly that ChangeSet.
6. Attach ChangeSet and validation; fill `changeset` in the record (no log
   line).

## 7 Review

1. Revision check (SKILL.md), then `design__task_run__request_review` with
   `changeSetId`, `validationResultId`, test run ids and preview URLs
   (people's links only, [browser-qa.md](browser-qa.md)).
   Summary: first line `Review round <n> for work item <ID> revision <r>`,
   then what changed, scenario status, and for each earlier should-fix or
   contested finding what you did, with evidence.
2. Item to `in-review` (board `Move item`; work log moves the block, no log
   line).
3. Start the reviewer as [review-verdict](../../../shared/review-verdict.md)
   says. `{ROUTINE_PATH}` is the absolute path of
   `docs/wiki/routines/review.md` in this project. Running as a subagent
   yourself: checkpoint `Waiting for second check`, send or record the
   upstream reports, and stop with the final message `waiting for review`.
4. Read the verdict from `design__task_run__get`, not the reviewer's reply.
   A reviewer that ended without a verdict: [recovery.md](recovery.md),
   Lost review.
5. `changes_requested`: checkpoint status `running`, phase `editing`; item
   to `in-progress`; fix every blocking finding, answer every should-fix,
   back to step 4 or 5 and a new round.
6. After the third `changes_requested`: ask the builder as review-verdict
   says; their acceptance is the only review decision you record.

A valid SR-REVIEW declaration ([risk-and-release](../../../shared/risk-and-release.md))
never lets you skip review on your own. Within its scope you may ask the
builder whether to release without the second check; only their yes,
recorded as a decision, replaces the verdict, and the release is then
theirs (finish.md).
