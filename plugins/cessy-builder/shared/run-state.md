# Contract: run state of steward and dream

`steward` and `dream` run unattended once a day
([daily-run.md](daily-run.md)). Their state lives in
`docs/wiki/meta/runs.md` ([wiki-layout.md](wiki-layout.md)) so a later run
continues where the last one stopped. That wiki is local, so the daily task
runs on one computer per project; only the claims in Cessy hold across
computers. "Today" is the local
date in `meta/project.md` `timezone`; stored times are UTC.

## Front matter of `meta/runs.md`

Besides the common keys, all four keys below are present from `setup` on,
empty until first written.

| Key | Format | Written |
|---|---|---|
| `steward_started_at` | `YYYY-MM-DDTHH:MM:SSZ` | when steward starts |
| `steward_last_run_date` | local `YYYY-MM-DD` | when steward completes |
| `dream_last_run_date` | local `YYYY-MM-DD` | when dream completes |
| `dream_sources_until` | `YYYY-MM-DDTHH:MM:SSZ` | when dream has read every source up to that time |

## Sections and line formats

`setup` creates the five sections in this order, without entries; an empty
section is valid. One line per entry, newest first, fields separated by
` | `.

```text
## Steward runs
- YYYY-MM-DD | completed or could not finish: <reason> | resumed: <item IDs or -> | <one-line summary>
## Dream runs
- YYYY-MM-DD | change or no-pattern or failed: <reason> | <pattern field> | <changed page link or -> | next check: <what> | unread: <sources or ->
## Patterns seen once
- YYYY-MM-DD | <category> | <source> | <one-line pattern>
## Upstream reports
- YYYY-MM-DD | <kind> | <skill> | <pattern> | count <n> | sent <feedback id> or not sent: <reason>
## Corrections without a Task Run
- YYYY-MM-DD | <category> | <skill> | <paraphrase>
```

- `<category>` is a category of
  [interventions-and-feedback.md](interventions-and-feedback.md), which
  also defines `<source>`; `<skill>` is a cessy-builder skill name; `<kind>`
  is `platform friction` or `plugin observation`.
- The dream pattern field is `-` when nothing qualified, otherwise
  `<pattern> (<n>)`, followed for `no-pattern` by `, already covered`,
  `, proposed to the builder` or `, reported upstream only`.
- `## Patterns seen once` gets one line per new occurrence, including those
  that complete a pattern, and is never trimmed: it is dream's memory for
  counting and de-duplication (same source and category). Paths are
  relative to `docs/wiki`.
- A run that cannot finish writes its line with the reason; it never fails
  silently. Exception: when the wiki must not be written
  ([project-start.md](project-start.md)), no line is written.
- Writes close as [wiki-validator.md](wiki-validator.md) says; those that
  touch only `meta/runs.md` need no index and no log line.

## What dream reads

1. `design__task_run__list` with status `all` and limit 100. Keep runs whose
   last update is after `dream_sources_until` minus 24 hours; drop
   occurrences already in `## Patterns seen once`. If 100 rows return and
   the oldest is still newer than the cursor, the sources are incomplete.
2. Of each kept run: review decisions, `builder-correction` issues, input
   requests and answers, failed or cancelled status.
3. In the wiki, dated on or after the cursor's local date (the overlap is
   de-duplicated against `## Patterns seen once`): decision and question
   pages, `log.md` entries, `(correction: ...)` markers in work items and
   delivery records, and `## Corrections without a Task Run` lines.
4. Optionally, local chat logs of this project on this computer, only to
   confirm an occurrence found in 1 to 3. They never count and never hold
   the cursor; if unreadable, the run line names `local chats` under unread.

Advance `dream_sources_until` to the time this read began only when every
source of 1 to 3 was read completely; otherwise keep it and name the unread
sources in the run line. A failed run changes neither the cursor nor
`dream_last_run_date`.
