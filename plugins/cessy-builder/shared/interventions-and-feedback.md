# Contract: human interventions and upstream feedback

The loop learns from two signals: corrections people make in a project, and
patterns that would occur in any project. The first is recorded in Cessy so
`dream` can find it. The second goes upstream to the Cessy team.

## Recording interventions

An intervention is any moment a person changes the agent's course:

- an answer to a question that differs from the agent's recommendation;
- an unprompted correction in chat ("that is wrong", "do it differently");
- a human review decision, a refused release, a requested rollback;
- the builder rewriting a plan, scenario or summary the agent wrote.

Record it at once, on the current open Task Run, with
`design__task_run__checkpoint`:

```text
phase: <the current phase>
summary: Builder correction: <category>
issues: [{ severity: "warning",
           code: "builder-correction:<category>",
           message: "<one sentence, paraphrased>" }]
```

- `<category>` is one of the categories below.
- Paraphrase in English. No names, no business data, no quotes.
- A question the agent needs answered on the Task Run goes through
  `design__task_run__request_input`, and the builder's answer through
  `design__task_run__answer_input`. Ask in chat as well: Cessy does not
  notify the builder.
- During `plan`, mark the decision line in the work item with
  `(correction: <category>, YYYY-MM-DD, <person>)`. In cessy-board mode also
  add it as a `## Corrections without a Task Run` line (skill `plan`),
  because `dream` reads only the wiki.
- With no open Task Run (after completion, in `steward` or `dream`, or the
  builder undoing a dream change), add a line to `meta/runs.md`
  `## Corrections without a Task Run` ([run-state.md](run-state.md)).
  `deliver` therefore writes the summary before it completes the Task Run.

## Categories

Shared by review findings, corrections, run-state lines and dream:
`scenario-coverage`, `scenario-drift`, `evidence`, `model-quality`,
`ui-quality`, `data-safety`, `access`, `risk-class`, `way-back`, `scope`,
`language`, `platform-friction`, `other`.

## Two kinds of upstream report

| | Platform friction | Plugin observation |
|---|---|---|
| What | Cessy behaves unexpectedly, a capability is missing, a tool contract is unclear | A skill instruction led to wrong, missing or needless work |
| Who sends | the skill that meets it (the reviewer leaves a finding; `deliver` sends) | only `dream` |
| Threshold | first occurrence | at least two independent occurrences |
| `category` | `bug_report` or `feature_request` | `general_feedback` |

An occurrence's source is a Task Run, a decision page, a work item without
a Task Run (`work-log W-7`, or the board item's ID) or a correction line
(`runs.md correction YYYY-MM-DD`). Occurrences are independent when their
sources differ and neither caused the other. A chat, its summary and a later
report about it are one occurrence.

## Before sending

1. `meta/project.md` `upstream_feedback` must be `allowed`. If `off`, record
   the report in `meta/runs.md` under `## Upstream reports` as "not sent" and
   stop. `allowed` is valid only after `setup` told the builder in plain
   words that, until the platform offers a report without it, every report
   carries a copy of the whole app design (model, page texts, settings), and
   the builder agreed.
2. Check `## Upstream reports` for the same pattern; never send it twice.
   A later occurrence only raises the local count.
3. `submit_feedback` needs the full connection. On read-only, record it as
   "not sent" and tell the builder.
4. Read the plugin version from `.claude-plugin/plugin.json` in the plugin
   root ([wiki-validator.md](wiki-validator.md); present in both installs)
   and the kit version from `meta/project.md`.

## Format of `description`

The first line may become a public issue title; keep it under 80
characters.

```text
[cessy-builder <plugin version>] <skill>: <one-line pattern>
Kind: platform friction | plugin observation
Skill: <skill>  Plugin version: <x.y.z>  Kit version: <n>
Occurrences: <n> independent, <first date> to <last date>
What happened (paraphrased): <two to four sentences>
Effect on the builder: <one sentence>
Suggested direction (hypothesis): <optional, one sentence>
Done locally: <routine tightened | nothing>
```

Never include in the text you write: company, app, tenant or person names;
ids of any kind; URLs; business data; chat quotes; screenshots. Describe the
pattern so it would read the same for any project. The design copy the
platform attaches is covered only by the consent in step 1.

After sending, add one line to `## Upstream reports` in the format of
[run-state.md](run-state.md).
