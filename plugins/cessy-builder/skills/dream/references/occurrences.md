# Occurrences: what counts, and when two are independent

An occurrence is one moment where work went wrong or a person changed the
agent's course, tied to exactly one source. Categories, source kinds and
independence are defined in the interventions-and-feedback contract.

## Signals per source

| Signal | Counts as an occurrence | Category |
|---|---|---|
| Review round with `changes_requested` | each blocking or should-fix finding | the finding's bracket |
| Review verdict with a raised risk class | the raise | `risk-class` |
| Third round decided by the builder | the disputed finding | the finding's bracket |
| Checkpoint issue `builder-correction:<category>` | the correction | from the code |
| Input request answered against the agent's recommendation | the answer | the closest category, else `other` |
| Task Run `failed` or cancelled | the stated cause | the closest category |
| `(correction: <category>, YYYY-MM-DD, ...)` marker on a work item | the marker, once (see below) | from the marker |
| `## Corrections without a Task Run` line | the line | from the line |
| Decision page dated on or after the cursor's date | only when it corrects agent work or states a rule agents got wrong | the closest category |
| Question page raised for a subject that was already answered | the repeat | `scope` or `other` |

Not occurrences: `note` findings (only to rank), approvals, a new
decision that corrects nothing, `log.md` entries (use them only to find
changed pages), steward summaries and claims, dream's own lines, upstream
reports, `platform-friction` findings (deliver reports those), and
anything only a local chat shows.

## Where a Task Run keeps its signals

`design__task_run__get` returns a Task Run's checkpoints and linked
results:

- **Review rounds:** every linked result of type `human-decision` is one
  round, with its decision and the verdict summary. The run's review state
  holds only the latest decision, so never count from it alone.
- **Builder corrections:** checkpoint `issues` whose code starts with
  `builder-correction:`.
- **Input requests, answers and status** from the same answer.

Field names belong to the live tool contract (`design__tool_contract__get`);
when a signal cannot be found, name the run as unread.

## The source field

Write the source of a `## Patterns seen once` line as:

| Occurrence from | Source |
|---|---|
| a Task Run | its Task Run ID |
| a decision page | its path relative to `docs/wiki` (`decisions/<file>.md`) |
| a correction marker | its work item: `work-log W-7`, or the board item's key |
| a correction line | `runs.md correction YYYY-MM-DD` |

## A correction marker counts once

`plan` marks a correction on the work item; deliver later copies it into
the `Work item <ID> revision <n>` checkpoint and the delivery record. All
copies are one occurrence, with the work item as source, even once a Task
Run exists. A marker is identified by its work item, category and date.

In cessy-board mode `plan` also writes a `## Corrections without a Task Run`
line (skill `plan`), which is all dream sees until delivery. A marker whose
category and date match an earlier line with source
`runs.md correction <that date>` is already counted. When unsure, count
once.

## One chain is one occurrence

Occurrences are independent when their sources differ and neither caused
the other. These are one occurrence:

- a correction in chat, its checkpoint, a review finding on the same thing
  in that Task Run, the summary and a later decision page recording it;
- a correction marker and all its copies;
- several findings of one category in one verdict;
- the same finding repeated over review rounds of one Task Run;
- one Task Run before and after a steward resume;
- one wrong decision copied into several sub-items of a program;
- a pattern and any report or dream line written about it.

## Same pattern

Two occurrences show the same pattern when the same kind of situation led
to the same kind of miss: same category and same trigger. "Scenarios for
an empty list were missing" twice is a pattern; two unrelated
`scenario-coverage` findings are not.

Write the pattern in one line a builder would recognise, in business
words. For an upstream report rewrite it so it reads the same for any
project.

If several patterns qualify, take the one with the most occurrences, then
the one with blocking findings or builder corrections, then the most
recent.

## Reading fairly

- Judge a decision by what was known when it was made. Duration, round
  count or number of questions alone prove no problem.
- Keep apart the problem someone experienced, the solution they proposed,
  an explicit decision, and a claim about the cause.
- Judge statements, not people.

## Examples

1. Two Task Runs for different items each get a blocking
   `[scenario-coverage]` finding: no example for an empty list. Two
   independent occurrences; the pattern qualifies.
2. In two different items the builder answers an input request with the
   same business rule the agent had not known. Two independent
   occurrences; a candidate for a wiki fact.
3. During planning the builder corrects the scope of W-1 (a marker), and
   later corrects the wording on W-2's Task Run (a `builder-correction`
   checkpoint). Two occurrences in different categories: no pattern yet. When W-1 is delivered,
   its marker in the delivery record is not counted again.
