# Contract: where work items live

Cessy has no native list of work items across Task Runs. `meta/project.md`
`work_lives_in` names the place; the item itself is defined in
[work-item.md](work-item.md).

## cessy-board

A board process modelled in the project's own Cessy app.
`## Where our work lives` in `meta/project.md` holds exactly these lines:

```text
Create item: <command>
Move item: <command>
Update item: <command>
List: <projection view>
Status values: <app value>=<status>, ...
```

The agent writes items only with these commands through `execute_command`
(flat name). Without `workspaceId` it changes real Production data, so it
needs the full connection: pass a fresh UUID `idempotencyKey`, then read the
item back from the view. Order within `ready` is priority. Start of work is
the move to `in-progress`; only the agent whose move succeeded starts a
Task Run.

## wiki-work-log

`docs/wiki/work-log.md`. Sections in this order: `## In progress`,
`## In review`, `## Ready`, `## Backlog`, `## Done and cancelled`. Each open
item is a `### <ID> <title>` block with the fields of the work item; its
`Status:` line matches its section. Next ID: the highest `W-n` over open
blocks and finished lines, plus one. Order within `## Ready` is priority. A
status change moves the block. No ID appears twice.

A finished item shrinks to one line; its delivery record keeps the
contract. The third field is the link to that record, or as shown for the
other cases:

```text
- W-7 <title> | done 2026-12-03 | [delivery](deliveries/2026-12-01-w-7.md)
- W-8 <title> | cancelled 2026-12-03 | <short reason>
- W-5 <title> | done 2026-12-09 | sub-items W-6, W-7
- W-9 <title> | done 2026-12-04 | [decision](decisions/2026-12-04-<slug>.md)
```

Line two: cancelled before work started, so no record exists (a cancelled
item with a record links it). Line three: a finished program. Line four: an
answered spike, linking its decision page.

## Both places

Before starting an item, re-read it and list the Task Runs as "Complete
lists" in [design-mcp.md](design-mcp.md) says; never start an item twice.

## Switching to a board

A project starts in wiki-work-log, because the board is built as an
ordinary planned change. Once that board is live and verified and no item
is `in-progress` or `in-review`, the builder may switch (BD-GOVERNANCE):

1. `plan` creates every open item on the board, in order, and reads each
   back. Board keys never reuse an ID of the work log.
2. `wiki` sets `work_lives_in: cessy-board`, writes the five lines and
   removes `work-log.md` in the same commit. Delivery records and Git keep
   the history.
