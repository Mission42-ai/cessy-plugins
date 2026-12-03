# Contract: independent review and its verdict

Every ChangeSet is judged by a reviewer that starts with a fresh context and
gathers its own evidence.

## The fixed prompt

The reviewer is started with exactly this text, the two placeholders
filled:

```text
Use the cessy-builder review skill to review one Cessy Task Run.
Task Run: {TASK_RUN_ID}
Routine: {ROUTINE_PATH}
```

- `{TASK_RUN_ID}` is the Task Run id (`wtr_...`).
- `{ROUTINE_PATH}` is the absolute path of `docs/wiki/routines/review.md` in
  the project folder, even when the file does not exist. The project root is
  three folders above it; the reviewer starts there as
  [project-start.md](project-start.md) says.
- No summary, hints, earlier findings or expectations are added.

## Starting the reviewer

`deliver` starts it, and `steward` for work waiting for review
([daily-run.md](daily-run.md)):

- **Claude with subagents** (Claude Code, Cowork): the Agent tool with
  `subagent_type` `cessy-builder:reviewer` (`agents/reviewer.md`) and the
  fixed prompt.
- **Codex**: `spawn_agent` with `fork_turns` `none` and the fixed prompt as
  its message; wait for it to finish.
- **Running as a subagent** (`deliver` resumed by `steward`), unable to
  start one: request review, checkpoint
  `Waiting for second check`, and stop with the final message
  `waiting for review`. Never ask anyone to paste in such a run.
- **No subagent available, builder present**: ask the builder to open a new
  conversation in the same project folder and paste this one sentence,
  which carries no id:

  ```text
  Use the cessy-builder review skill to review the change waiting for review in this project.
  ```

  The review skill takes the routine at the default path, lists Task Runs
  as "Complete lists" in [design-mcp.md](design-mcp.md) says, and keeps the
  open ones whose `reviewStatus` is `requested`; if not exactly one, it
  stops and says so. Otherwise it tells the builder, without ids, the
  result in one sentence and a sentence to paste in any conversation in
  this project folder, in their language, naming the planned change by its
  title: `Continue the planned change "<title>".` `deliver` then reads the
  verdict.

Each round gets a new reviewer; none is reused or resumed.

## What the reviewer may do

It reads the Task Run (checkpoints and linked results), the work item block,
the ChangeSet, its validation, the Workspace diff and preview. In the
Workspace it may run existing test suites (HTTP mode `block`, or
`mock`/`replay` with the suite's cassette; never `record` or `live`), drive
the preview and read runtime data. It changes nothing, never touches
Production (not even a board read) and never promotes. Its only record is
the review decision, citing its own evidence inline (a test run id, or
`screenshot <state>, <width>`). Platform friction goes into a
`note [platform-friction]` finding; `deliver` reports it upstream.

The latest `Work item <ID> revision <n>` checkpoint is the item; in
wiki-work-log mode a different revision in `work-log.md` is a blocking
`[scenario-drift]` finding. Without a work item block or a ChangeSet it records
`changes_requested` with a blocking `[evidence]` finding, `none` for each
missing id, and stops.

## Verdict format

Recorded with `design__task_run__record_review_decision`:

- `decision`: `approved` only if every scenario is met, no finding is
  blocking, and the validation is bound to the reviewed ChangeSet.
  Otherwise `changes_requested`.
- `decidedBy`: `review-agent`.
- `summary`: exactly this structure.

```text
cessy-builder review verdict v1
Round: <n> of 3
ChangeSet: <id>  Validation: <id>  Work item: <ID> revision <n>
Risk class: confirmed <class> | raised to builder-decides [<rule IDs>]: <reason>
Scenarios:
- S1 met: <evidence the reviewer opened>
- S2 not met: <what was observed>
- S3 blocked: <why it could not be checked>
Findings:
- blocking [<category>] <finding>: <evidence>
- should-fix [<category>] <finding>: <evidence>
- note [<category>] <finding>
For the builder: <at most two plain sentences in the project language>
```

Write `Findings: none` when there are none. Severity:

- **blocking**: a scenario is not met or not evidenced, a safety rule is
  broken, or the change does something the item does not ask for.
- **should-fix**: a real quality problem that breaks no scenario; fixed, or
  answered in the next request.
- **note**: observation only.

`<category>` is one of the categories in
[interventions-and-feedback.md](interventions-and-feedback.md).

The reviewer computes the risk class itself against
[risk-and-release.md](risk-and-release.md), raising it, never lowering it.
An approving verdict with a raised class means: ready, but the builder
decides on release.

## Rounds

`deliver` starts every `design__task_run__request_review` summary with
`Review round <n> for work item <ID> revision <r>`. The reviewer takes `n`
from the latest such line; if it is missing or disagrees with the earlier
verdicts for that revision, it uses their number plus one and adds a
`note [other]`.
Rounds count per revision and restart at 1 when the revision changes; a
re-review after a rebase with no changed artifacts keeps `n`. A reviewer
that ends without a recorded verdict is no round: start a new one for the
same request.

1. After `changes_requested`, `deliver` checkpoints status `running`, fixes
   every blocking finding, cuts a new ChangeSet, validates it and starts a
   new reviewer.
2. The implementer may contest a finding by stating evidence in the next
   request summary. Only a new verdict clears it.
3. After the third `changes_requested`, no fourth round. `deliver` asks the
   builder with a blocking `design__task_run__request_input` and in chat
   what is disputed, with options: accept as is, narrow the item, or stop.
   In a scheduled run the question stays open and `steward` lists it. A builder acceptance is recorded with `record_review_decision`
   (`approved`, `decidedBy` `builder: <name or role>`); its release is then
   a builder decision too.
