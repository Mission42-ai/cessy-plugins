# Contract: the work item

A work item states what the business needs and how to tell it is done; no
technical design. `plan` writes it, the builder approves it, `deliver`
builds it, `review` judges against it.

## One item, one delivery

One work item = one Task Run = one Workspace = one final ChangeSet (the
promoted one; earlier ones may exist after fixes). Never split one behaviour
into model, page and test items. Two special kinds:

- **Program**: only for at least two parts that can each be released on
  their own. It holds `Intent`, `Goal`, `Not in scope`, `Decisions`,
  `Dependencies` and `Sub-items` in build order; no scenarios, risk class or
  Task Run. `deliver` never starts it. The skill that finishes its last open
  sub-item moves it to `done` (`cancelled` when every sub-item was
  cancelled).
- **Spike**: answers one question that blocks honest scenarios. Title: the
  question; `Not in scope`: making anything live; one scenario whose `Then`
  is the decision recorded with its evidence; a `Spike:` line with its end
  condition. Spikes are the only items done without a release
  ([delivery-summary.md](delivery-summary.md)).

## Fields

```text
<ID> <title: the result, not the implementation>
Status: backlog | ready | in-progress | in-review | done | cancelled
Revision: <n>                       raised on every business change
Risk class: <normal | builder-decides>: <reason> [<rule IDs it touches>]
Approved: YYYY-MM-DD, <person>       the builder's explicit yes
Program: <parent ID>                 or Sub-items: <IDs>, when used
Spike: stops when <condition>        only for a spike
Task Run: <id>                       added by deliver when work starts
Blocked: <cause>; resume when <condition>   only while blocked
Due check: YYYY-MM-DD <criterion>; evidence: <type>   optional, for steward

Intent: why, for whom.
Goal: the observable result.
Not in scope: what this item deliberately leaves out.

Acceptance scenarios:
S1 <short name> (chapter: <Playbook chapter>; evidence: runtime | browser | test | data)
  Given <starting state>
  When <one action or trigger>
  Then <observable result>
  And <further inseparable result>

Decisions: <what> (decided: YYYY-MM-DD, <person>)
Assumptions: <what> (assumed; confirmed by <what>)
Open questions: only those that change neither cut nor scenarios
Dependencies: <other items or external conditions>
```

The ID matches `^[A-Z]{1,4}-[0-9]+$` (`W-7`); a board must provide such a
short key. Field labels and `Given`/`When`/`Then`/`And` stay English as
machine keys; the text is in the project language. In chat the agent shows
the item in plain words, never the raw block. A `backlog` item needs only
ID and title, Status, Revision, Intent and Goal; the rest is required from
`ready` on.

Scenario rules:

- `S1`, `S2`, ... are never renumbered; a removed number stays unused, a
  new scenario takes the next free one. Verdicts and evidence cite them.
- Exactly one central `When`. Every `Then` is decidable by evidence; no vague
  words such as "correctly" or "fast".
- Business words only: no command names, routes, tables or selectors.
- Main success case first, then the failure, empty, permission or
  repetition cases that matter.
- `chapter` is the chapter name exactly as `get_playbook` shows it, or a
  proposed new name followed by `(new)`; `evidence` says how it is proven.
- A scenario is never weakened or reinterpreted silently. A business change
  raises the revision and needs the builder's yes again.

A blocked item keeps its status and gets the `Blocked:` line.

## Status across item, Task Run and record

| Moment | Skill | Item | Task Run | Delivery record |
|---|---|---|---|---|
| Builder approves | plan | `ready` (or `backlog`) | none | none |
| Work starts | deliver | `in-progress` | started, phase `discovery` | `in-progress` |
| Review requested | deliver | `in-review` | `needs_review` | `in-progress` |
| Changes requested | deliver | `in-progress` | checkpoint: status `running`, phase `editing` | `in-progress` |
| Waiting for the builder (release decision, third round) | deliver | `in-review` | blocking `request_input` | `in-progress` |
| Rolled back | deliver | `in-progress` | checkpoint: status `running`, phase `editing` | `rolled-back` |
| Live and verified | deliver | `done` | `completed` (`design__task_run__complete`, `completionType` `other`, summary starts `Released`) | `released` |
| Stopped | deliver, builder | `cancelled` | `cancelled` (`design__task_run__cancel`) | `abandoned` |

A checkpoint keeps the Task Run status unless it passes one; a review
decision leaves `needs_review` in place. Only a live-verified
release, or an answered spike, makes an item `done`.
`steward` never moves items. How a delivery ends:
[delivery-summary.md](delivery-summary.md). Where items live and how a
finished item is written: [where-work-lives.md](where-work-lives.md).

## Handover to the Task Run

`deliver` records the item so the reviewer can read it from Cessy alone:

1. `design__task_run__start` with `goal` = `<ID> <title>`. The first token
   of `goal` is how `steward` and `dream` map a Task Run to its item.
2. A first `design__task_run__checkpoint` (phase `discovery`) whose
   `summary` starts with the line `Work item <ID> revision <n>` followed by
   the full field block above. No other checkpoint starts with `Work item`.
3. `design__task_run__attach_result` of type `resource` with `uri` = the
   board item's runtime id, or `docs/wiki/work-log.md#<id in lower case>`.
4. The ChangeSet's `agentStatement.criteria` lists each scenario as
   `S<n> <short name>` with its status; never `satisfied` without evidence.

`plan` never writes to a Task Run. `deliver` re-reads the item before every
review request and before the release gate; if `Revision` rose, it writes a
new checkpoint starting `Work item <ID> revision <n>` with the new block,
and review rounds restart at 1. A business change goes back to `plan`.
