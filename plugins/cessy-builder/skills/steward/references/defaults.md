# Steward defaults

Defaults for the steward skill. `routines/steward.md` and
`routines/steward-*.md` change a setting in `## Our steps`, as
[routine-changes](../../../shared/routine-changes.md) says, but never
beyond the limit in the last column. The contract behind them is
[daily-run](../../../shared/daily-run.md).

## Thresholds

| Setting | Default | A routine may not go |
|---|---|---|
| Resume cap per day | 1 | above 3 |
| Review cap per run | 2 | above 3 |
| Stalled: no activity on an open Task Run for | 20 hours | below 6 hours |
| Waiting for review: request without a verdict for | 20 hours | below 6 hours |
| Another run may be active: `steward_started_at` within | 3 hours | below 1 hour |
| Stale draft copy: open, no open Task Run, unchanged for | 7 days | (listing only) |

Not settings, so no routine changes them: the same-day gate, the resume
and review claims, one review and one continuation per Task Run per day,
waiting for each subagent, and never building, reviewing, releasing,
moving items, acknowledging errors, or closing a draft copy without the
builder's word. A routine line crossing a limit is ignored and reported to
the builder.

"Activity" is the Task Run's latest update time as the live tool contract
returns it; read `design__task_run__get` when the list does not show it.
When the list returns 100 rows, say in the summary that older work may be
missing.

## Classifying open work

Classify by status and `reviewStatus`, read with `design__task_run__get`.
Check the rows top-down; the first match wins.

| What you see | Class | What steward does |
|---|---|---|
| An unanswered blocking input request (`needs_input`) | waiting for the builder | Read the open question; list it in plain words with the decision needed. Never stalled |
| `reviewStatus` `requested`, no verdict newer than the request | waiting for review | Start a reviewer when resumed in this run or older than the threshold ("Second checks"). Without a subagent or on read-only: list it with the id-free sentence of [review-verdict](../../../shared/review-verdict.md) |
| `needs_review`, a verdict newer than the latest review request, idle beyond the threshold | stalled | Resume candidate, whether the verdict approved or asked for changes |
| `planning` or `running`, idle beyond the threshold | stalled | Resume candidate |
| `blocked`, or the item has a `Blocked:` line | blocked | List cause and resume condition; never resume |
| `failed` since the last completed run | failed | List as proposed work; never resume |
| Item `in-progress` or `in-review` without an open Task Run | needs a look | List; change nothing |
| Open Task Run whose first `goal` token matches no item | needs a look | List; never cancel |

## Claims

A claim is a `design__task_run__checkpoint` with the phase unchanged, no
status, and a summary whose first line is the marker:

- resume claim: `Resumed by steward YYYY-MM-DD`, before every resume and
  every continuation;
- review claim: `Review started by steward YYYY-MM-DD`, before every
  reviewer.

"Today's marker" is a marker with today's local date. Claims live in
Cessy, so they hold across runs and computers; the wiki does not.

## Resuming

The cap counts the Task Runs carrying today's resume marker. Before the
first claim, read every Task Run of the complete list updated since local
midnight with `design__task_run__get`, count them, and keep the count
current during the run. Claim only while the count is below the cap.

Resume the longest-idle candidates first. Before the claim, read the Task
Run again; skip it when its status changed, a newer checkpoint appeared, or
it already carries today's resume marker. Name every candidate above the
cap in the summary.

## Second checks

Start reviewers oldest request first, at most the review cap. Before each,
read the Task Run again; skip it when it carries today's review marker or a
verdict newer than the request. Write the review claim, start the reviewer,
and wait. A reviewer that ends without a verdict gets no second one today;
list the work as waiting for review.

Once the verdict is on the Task Run, continue it once with the resume
prompt of daily-run, after a resume claim:

- The continuation counts toward the cap unless the Task Run already
  carries today's resume marker. Check the count first; at the cap, do not
  continue it, and list it as "checked, waiting to continue". The next run
  finds it stalled.
- A Task Run whose today's resume marker is newer than its latest verdict
  has had its continuation; never continue it again today.

## Due checks

A `Due check:` line lives in the item: the open block in `work-log.md`, the
board item, or the delivery record once the item is finished. Check the
criterion live and read-only. Only with evidence, append to that line:

```text
; met (observed: <tool or screen>, YYYY-MM-DD)
```

In cessy-board mode write it with the `Update item` command from
`meta/project.md` (full connection, fresh `idempotencyKey`, read the item
back). Without evidence write nothing and list the check as due and not met,
with the reason. Never change an item's status.
