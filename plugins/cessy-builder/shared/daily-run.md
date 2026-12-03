# Contract: the daily run

One scheduled task per project runs `steward` early each morning; steward
starts `dream` at its end. State and line formats:
[run-state.md](run-state.md).

## The scheduled task

`setup` installs it on one computer only, since the gates read that
computer's wiki. Steward never creates, changes or removes it. Only a
local scheduled task of the Claude desktop app (Code tab, Cowork) or an
automation of the Codex app qualifies; cloud schedules cannot see the
project folder. Without one, `setup` tells the builder the check-in runs
only when asked. Name: "Daily check-in" in the project language, then the
project name. Default time 06:30 local. It runs only while the app is open
and the computer on.

The task runs exactly this prompt; `setup` fills `{PROJECT_FOLDER}` with the
absolute project folder and adds nothing else:

```text
Use the cessy-builder steward skill for the daily check-in of the Cessy project in this folder: {PROJECT_FOLDER}
This is the scheduled daily run. Follow the skill and the project's steward routine. Never build, review or make anything live yourself. If the cessy-builder skills are not available, stop and say only that the cessy-builder plugin is missing.
```

## Gates

- Steward only reports, and starts nothing, not even dream, when
  `steward_last_run_date` is today, or when `steward_started_at` lies within
  the routine's window (default 3 hours) and `steward_last_run_date` is not
  today: another run may be active. An older start without completion
  counts as a run that could not finish.
- Dream exits when `dream_last_run_date` is today. Started by the builder on
  such a day, it starts nothing and tells them what today's line says.

## Starting a fresh context

Steward starts `dream`, a resumed `deliver` and a reviewer each in a fresh
context and waits for it to finish before going on:

- Claude: the Agent tool, a general-purpose subagent for dream and deliver,
  the reviewer agent for a review ([review-verdict.md](review-verdict.md)),
  with the prompt as its message.
- Codex: `spawn_agent` with `fork_turns` `none` and the prompt as its
  message.

Dream prompt, with the current project folder:

```text
Use the cessy-builder dream skill for the Cessy project in this folder: {PROJECT_FOLDER}
```

Steward starts dream on either connection. Without a subagent, steward runs
dream in the same run after it has written its own run line, and lists
stalled work and work waiting for review for the builder instead of
continuing it.

## Resuming stalled work

Stalled means an open Task Run in `planning` or `running`, or in
`needs_review` with a verdict newer than its latest review request (an
approved run nobody continued is stalled too); with no unanswered blocking
input request; and whose latest update time, as the live contract returns
it, is older than the routine's threshold (default 20 hours, so work
touched by one morning's run counts the next morning). A run waiting on an
unanswered input request is listed as waiting for the builder; a resumed
`deliver` that finds one reports it and stops.

Steward resumes at most the routine's cap (default 1), each with exactly:

```text
Use the cessy-builder deliver skill to resume one Cessy Task Run.
Task Run: {TASK_RUN_ID}
```

Before starting, it records a claim: a `design__task_run__checkpoint` with
the phase unchanged, no status, and a summary whose first line is
`Resumed by steward YYYY-MM-DD`. The cap counts the Task Runs carrying
today's marker, across runs and computers; a Task Run already carrying it
is not resumed again, except for its one continuation below. A resumed
`deliver` runs as a subagent and cannot start a reviewer itself: it stops
after requesting review ([review-verdict.md](review-verdict.md)).

## Work waiting for review

Waiting for review means an open Task Run whose `reviewStatus` is
`requested` with no verdict newer than the request. Steward starts a
reviewer with the fixed prompt for each such run that it resumed in this
run, or whose request is older than the routine's threshold (default 20
hours), oldest first, at most the routine's review cap (default 2). Before
each, it records a claim like the resume claim, first line
`Review started by steward YYYY-MM-DD`; a Task Run carrying today's review
marker gets no second reviewer from steward.

Once the verdict is on the Task Run, steward continues that Task Run once
more with the resume prompt and a resume claim. That continuation counts
toward the cap unless the run already carries today's resume marker. When
the cap is used up, steward lists the run as "checked, waiting to
continue"; the next run finds it stalled.
One review and one continuation per Task Run per day. Starting a reviewer
is not reviewing.

## What else steward does

- **Kit version:** compares the wiki `kit_version` with
  [kit.json](kit.json) and proposes a migration; it does not check for
  plugin updates (the client updates the plugin).
- **Due checks:** checks every `Due check:` dated today or earlier, live
  and read-only. Only with evidence it appends
  `; met (observed: <tool or screen>, YYYY-MM-DD)` to that line where the
  item's full block lives (work log, board item through `Update item`, or
  delivery record).
- **Draft copies:** lists stale ones; closes one only when the builder says
  so in the same conversation and no open Task Run uses it.
- **App errors, end-user feedback:** only when a project steward routine
  asks for them (the tips in `setup`); not built in.
