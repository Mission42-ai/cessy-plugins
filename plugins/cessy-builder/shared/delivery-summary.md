# Contract: delivery summary and delivery record

Every delivery ends twice: with a plain-language summary to the builder in
chat, and with a delivery record in the wiki. The summary is for reading
now; the record is history. Neither replaces the structured results on the
Task Run.

## The summary in chat

In the builder's language, following
[language-and-tone.md](language-and-tone.md). Short paragraphs, no IDs, no
tool names. Use these parts in this order; leave out a part only where
marked optional.

1. **What works now.** One to three sentences on the result in business
   words.
2. **Where to see it.** The page by its visible name, with a link: the live
   page if it is live, otherwise the preview of the draft copy (the link
   meant for people, never an agent or session link, which expires).
3. **What was checked.** One line per acceptance scenario in business words,
   each marked checked, not met, or could not be checked. Say where the test
   data came from (invented, or copied from the live app with your yes) and
   whether anything was sent outside, only as observed.
4. **Screenshots.** The screenshots of the main flow and of each distinct
   state, one line each saying what it shows. Show them in the conversation
   where the client displays images; otherwise save them under
   `docs/files/screenshots/<item ID in lower case>/` (never in `docs/wiki`,
   never committed) and link each file. Give the preview or live link
   too.
5. **What I decided for you.** Reversible choices the agent made and open
   assumptions, each in one line. Write `Nothing.` if there were none.
6. **Is it live?** Exactly one of:
   - "It is live since <date, time>. I checked it in the live app."
   - "It is ready but not live, because <concrete risk>. I need your
     decision: <smallest decision>."
   - "It is live since <date, time> after your approval. I checked it in the
     live app."
   - "It is live since <date, time> after your approval. As you decided, I
     did not check it in the live app." (only under an SR-VERIFY
     declaration, [risk-and-release.md](risk-and-release.md))
   - "It was live from <time> and I returned the app to the previous version
     at <time>, because <observed problem>. Nothing of this change is live."
7. **The way back.** One sentence: the app can be returned to the version
   from <date> in one step, and what that would mean for data entered since.
8. **What I need from you** (optional). Only a real decision or access.

Never call something live that was not verified live. Draft-only work is
named as such.

## The delivery record

One page per work item: `docs/wiki/deliveries/YYYY-MM-DD-<item ID in lower
case>.md` (`2026-12-01-w-7.md`), dated by the day work started. `deliver`
creates it when the Task Run starts and completes it at release. Find an
existing record by its `task_run:` key and continue it; never write a
second one. At creation:

```markdown
---
type: Delivery
title: <the result in business words>
description: Delivery record for <short result>.
status: in-progress
updated: YYYY-MM-DD
work_item: <ID>
task_run: <id>
workspace: <id>
changeset:
risk_class:
review:
released_on:
released_by:
release:
previous_release:
rollback_release:
---
# <title>

## What changed for the business
## Work item
## How it was checked
## Decisions made during delivery
## Way back
```

When released, for example: `status: released`, `changeset`, `risk_class:
normal`, `review: approved`, `released_on`, `released_by: agent`, `release`
and `previous_release` filled.

Rules:

- `status`: `in-progress`, `released`, `rolled-back` or `abandoned`.
- `released` requires `changeset`, `release`, `previous_release`,
  `released_on`, `released_by` (`agent` or `builder`) and a filled
  `## Way back`. `rolled-back` also requires `rollback_release`.
- Never invent an id. Leave a key empty until the value exists. A promotion
  with unknown outcome keeps `in-progress` with an `(open)` marker until it
  is checked live.
- `review` holds only the final verdict (`approved`, or `builder-accepted`
  after the three-round rule); the rounds stay on the Task Run. A release
  under an SR declaration leaves it empty and links the declaration's
  decision page under `## Decisions made during delivery`.
- `## Work item` holds the final field block from
  [work-item.md](work-item.md), so the contract survives when the work log
  line shrinks.
- `## How it was checked`: one line per scenario with result and an
  `(observed: <tool>, <date>)` marker, naming the screenshots attached to
  the Task Run. Image files are never stored in `docs/wiki`.
- `## Way back`: the previous Release, how to return, and what data written
  since would mean.
- The record is history. It never states what is live today.

`deliver` adds a log line linking the record when it creates it and when
the record becomes `released`, `rolled-back` or `abandoned`. Other updates
of the record or the work log close the write without a log line. On the
work log, a finished item shrinks to one line
([where-work-lives.md](where-work-lives.md)).

## How a delivery ends

- **Released and verified:** summary, record `released`, item `done`, then
  `design__task_run__complete` (summary starts `Released`), then
  `design__workspace__close`.
- **Stopped by the builder:** `design__task_run__cancel`, record
  `abandoned`, item `cancelled`. The Workspace stays open; `steward` lists
  it as a stale draft copy.
- **Spike answered:** no ChangeSet, review or release, and no delivery
  record. `deliver` shows the evidence to the builder, records the
  builder's decision as a decision page, completes the Task Run
  with a summary starting `Not released: spike answered`, closes the
  Workspace and moves the item to `done`, linking the decision page.
- After the last open sub-item of a program ends, the program item moves
  too ([work-item.md](work-item.md)).
