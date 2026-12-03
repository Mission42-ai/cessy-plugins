# Where planned changes live: board or work log

Cessy has no built-in list of planned changes across work records. A project
keeps them either on a board modelled in its own app (`cessy-board`) or in a
work log page in the project notes (`wiki-work-log`). The contract for both is
[where-work-lives](../../../shared/where-work-lives.md); the item itself is
defined in [work-item](../../../shared/work-item.md).

## What to tell the builder

Recommendation first, then the alternative, each with its consequence:

- **A board in your app (recommended when the app will grow or more people
  plan changes).** You see all planned changes in Cessy, in order of
  priority, and two agents can never start the same change. Building it is
  itself a normal planned change: it is planned, built in a draft copy,
  checked and made live like any other, and it adds an area to your app that
  must be kept working.
- **A list in the project notes (fine for a start or a single builder).**
  Nothing changes in the app; the list lives in this folder. You can switch
  to a board later.

Setup always starts with the work log, because the board does not exist yet.
If the builder chooses the board, add it as the first planned change in the
work log (status `backlog`, title in business words, for example "See and
order our planned changes in the app") and offer to plan it right away with
the `plan` skill. Planning it, not setup, decides the details below with the
builder.

## The board blueprint (input for planning the board)

Concept level only; the actual names come from planning and the live model.

**What exists**
- A board: a name, a revision number that rises with every change, and one
  ordered list of items per status. The order inside a list is the priority.
- An item: a short key matching `^[A-Z]{1,4}-[0-9]+$` (for example `W-12`),
  given by the app and never reused; a title that names the result; the full
  field block of the work item as text; its status.

**Statuses**: `backlog`, `ready`, `in-progress`, `in-review`, `done`,
`cancelled`, mapped one to one to the app's own values. There is no
`blocked` status; a blocked item keeps its status and carries the `Blocked:`
line.

**What someone does** (one each):
- Create item: appends a new item to the backlog and returns its key.
- Move item: changes status and position in one step. It carries the board
  revision that was read, the item's previous status and the target, and is
  refused when either is stale.
- Update item: replaces the item's title and text as a whole after a
  business change.

**What you see**: one list view of the board, by status in priority order,
with each item's key, title, status and text. It is the view the agent reads
back after every write.

**Claim**: starting work is the move from `ready` to `in-progress` with the
revision just read. Only the agent whose move succeeded starts a work record
in Cessy. On a refused move: read again, decide again, retry at most once,
then stop and tell the builder. A lost answer is checked by reading the view,
never by sending the move again blindly.

**Who may do it**: who may create and move items is a permissions question
and therefore the builder's decision when the board is planned.

## Switching later, and the work log format

Both are in [where-work-lives](../../../shared/where-work-lives.md). In
short: the switch is a builder decision, possible once the board is live and
verified and no item is `in-progress` or `in-review`. `plan` creates every
open item on the board and reads each back; board keys never reuse an ID of
the work log. Then `wiki` sets `work_lives_in: cessy-board` and the five
fixed lines in `meta/project.md` and removes `work-log.md` in the same
commit; delivery records and the saved history keep what was done.
