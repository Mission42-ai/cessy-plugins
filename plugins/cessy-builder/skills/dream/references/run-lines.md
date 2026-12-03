# Run lines written by dream

The binding formats are in the run-state contract. These examples show how
dream fills them in `docs/wiki/meta/runs.md`. Newest line first in each
section; fields separated by ` | `; paraphrases in English, without names,
business data or quotes. Markdown links are relative to `meta/`; the
source field of `## Patterns seen once` is a path relative to `docs/wiki`.

When the wiki must not be written (kit version), dream writes no line at
all. Every other run ends with its `## Dream runs` line. These writes touch
only `meta/runs.md` unless the run changed a page: then they share the
run's one closing and commit.

## Front matter

```text
dream_last_run_date: 2026-12-05
dream_sources_until: 2026-12-05T05:12:40Z
```

`dream_sources_until` is the start time T of the run, set only when every
run-state source was read completely and the run did not fail.
`dream_last_run_date` is the local date, set only when the run did not
fail. A failed run changes neither, so the next run tries again.

## Dream runs

```text
## Dream runs
- 2026-12-05 | change | empty lists lack an example (2) | [Our review routine](../routines/review.md) | next check: the next two list changes cite an empty-list screenshot | unread: -
- 2026-12-04 | no-pattern | - | - | next check: - | unread: local chats
- 2026-12-03 | no-pattern | summaries name technical terms (2), already covered | - | next check: - | unread: -
- 2026-12-02 | no-pattern | the board order is unclear (2), proposed to the builder | - | next check: - | unread: -
- 2026-11-30 | no-pattern | plan asks the same question twice (2), reported upstream only | - | next check: - | unread: -
- 2026-11-28 | failed: the wiki check found a new error | approval wording rule (3) | - | next check: - | unread: -
```

- Field 2 is `change`, `no-pattern` or `failed: <reason>`.
- `change`: one page changed; the link names it.
- `no-pattern`: no local change. The pattern field is `-` when nothing
  qualified; otherwise `<pattern> (<n>)` followed by exactly one of
  `, already covered`, `, proposed to the builder` or
  `, reported upstream only`. Use `proposed to the builder` when a
  proposal and an upstream report both happened.
- `change` and `failed:` lines take the pattern field as `-` or
  `<pattern> (<n>)`, without a disposition.
- `failed: <reason>`: the run could not finish or its change was restored
  after the wiki check. Tell the builder the reason in one plain sentence.
- `unread`: run-state sources not read completely, plus `local chats` when
  they could not be read. Local chats never hold the cursor and never
  count.

## Patterns seen once

One line per new occurrence, including those that completed a pattern.
Earlier lines are never trimmed: they are dream's memory for counting and
de-duplication. Skip an occurrence already listed with the same source and
category; a correction marker is matched as the occurrences reference says.

```text
## Patterns seen once
- 2026-12-05 | scenario-coverage | <Task Run ID> | no example for an empty list
- 2026-12-05 | language | <Task Run ID> | summary used a technical term
- 2026-12-04 | scope | work-log W-1 | plan left out a step the builder expected
- 2026-12-04 | language | decisions/2026-12-04-summary-wording.md | summary used a technical term
- 2026-12-03 | language | runs.md correction 2026-12-03 | the daily summary used a technical term
```

## Upstream reports

```text
## Upstream reports
- 2026-12-05 | plugin observation | plan | empty lists lack an example | count 2 | sent <feedback-id>
- 2026-12-05 | plugin observation | deliver | screenshots missing for small text changes | count 2 | not sent: upstream feedback off
- 2026-12-04 | plugin observation | plan | the same question is asked twice | count 2 | not sent: read-only connection
```

A later occurrence of a reported pattern raises the count in the existing
line; it is never sent again.

## Corrections without a Task Run

When the builder corrects or undoes a dream change:

```text
## Corrections without a Task Run
- 2026-12-06 | other | dream | builder undid the stricter review rule added on 2026-12-05
```
