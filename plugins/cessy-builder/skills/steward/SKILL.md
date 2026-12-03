---
name: steward
description: >
  Daily check-in for a Cessy project in the cessy-builder loop. Use when the
  scheduled daily run starts, or when the builder asks what is waiting,
  stuck or due, for example "what is waiting for me", "was steht heute an",
  "was wartet auf mich". Resumes stalled work within a cap, starts pending
  second checks, lists decisions, old draft copies and due checks, follows
  the project's steward routines, then starts dream.
  Never builds, reviews or makes anything live. Not for pull requests.
---

# Steward: the daily check-in

Keep the project's work moving once a day and tell the builder only what
needs them. You resume stalled work through `deliver` and start reviewers;
you never build, review, release, move work items or acknowledge errors.

Read `docs/wiki/routines/steward.md` and `docs/wiki/routines/steward-*.md`
if present; they take precedence over these defaults within the limits in
[defaults](references/defaults.md).

## Steps

1. **Start** as [project-start](../../shared/project-start.md) says, with
   [design-mcp](../../shared/design-mcp.md) loaded. Note whether the
   connection is full or read-only.
2. **Gate.** Read `meta/runs.md` and the routines; load
   [run-state](../../shared/run-state.md) and
   [daily-run](../../shared/daily-run.md). If the wiki must not be written
   (project-start), or the daily-run gates say report only: do steps 3, 7
   and 8 without writing anything, start nothing, not even `dream`, and go
   to step 12. Else write `steward_started_at`.
3. **Reconcile.** Load [work-item](../../shared/work-item.md) and
   [where-work-lives](../../shared/where-work-lives.md). List Task Runs as
   "Complete lists" in design-mcp says; map each to its item by the first
   token of `goal`, never by a similar title. Read the items where
   `work_lives_in` says. Classify open work (defaults).
4. **Resume.** Full connection and a subagent only. Within the daily cap,
   write the resume claim and resume with `deliver` as defaults says, in a
   fresh context, and wait; it stops at review. Otherwise list the stalled
   work.
5. **Second checks.** Same conditions. For work waiting for review, write
   the review claim, start a reviewer with the fixed prompt in
   [review-verdict](../../shared/review-verdict.md) and wait. Then continue
   that Task Run once; the continuation counts toward the cap (defaults).
   Otherwise list it with the id-free review sentence.
6. **Topic routines.** Carry out the steps of every `routines/steward-*.md`
   Without one, report no app errors or end-user feedback.
7. **Draft copies.** Read `design__reference__get` topic
   `workspace-changesets`. List stale draft copies (defaults). Close one
   only when the builder says so in this conversation, no open Task Run
   uses it, and the connection is full.
8. **Due checks.** For every `Due check:` dated today or earlier, look for
   the evidence live and read-only. Record it only when found (defaults);
   otherwise list it as not met, with the reason.
9. **Kit version.** Project older than the plugin: propose the update of
   the project notes through `wiki`; the builder decides.
10. **Record.** Add the run line, also when you stop early ("could not
    finish: <reason>"); set `steward_last_run_date` only when the run
    completed. Close the write as "Closing a write" in
    [wiki-validator](../../shared/wiki-validator.md) says.
11. **Dream.** On either connection, start `dream` as daily-run says, in a
    fresh context, and wait; without a subagent, run it here after step 10.
12. **Tell the builder** as [summary](references/summary.md) says, with
    what the subagents told the builder. When asked, always answer. Never
    ask for an id.

## Rules

- On read-only, list and report; say that resuming and second checks need
  the full connection.
- Handle a builder answer to a listed decision as
  [summary](references/summary.md) says; a conversation started by the
  scheduled task never hands over to `deliver`.
- A builder correction goes to `## Corrections without a Task Run`;
  platform friction is reported as
  [interventions-and-feedback](../../shared/interventions-and-feedback.md)
  says.
