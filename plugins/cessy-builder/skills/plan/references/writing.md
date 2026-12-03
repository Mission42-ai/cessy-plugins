# Writing the item and reading it back

Step 9 of `plan`. `meta/project.md` `work_lives_in` names the place:
`cessy-board` or `wiki-work-log`. The rules of both, and the formats of
finished lines, are in [where-work-lives.md](../../../shared/where-work-lives.md).

## The stored item

- Use the field block of [work-item.md](../../../shared/work-item.md).
  Labels and `Given`/`When`/`Then`/`And` in English, the text in the
  project language.
- Dates are the local date in `meta/project.md` `timezone`. `Approved:`
  names the builder as `## Who works on it` in `meta/project.md` does.
- `Revision: 1` for a new item. `Task Run:` is left out; deliver adds it.
  Plan never writes to a Task Run.
- Store the complete contract. Never shorten it to fit a text limit; the
  short view in the chat is not a second specification.
- A `backlog` item needs only ID and title, `Status`, `Revision`, `Intent`
  and `Goal`; add other fields only once they are settled. Moving it to
  `ready` completes steps 3 to 8 for it, with a new yes and `Approved:`.
- No secrets, no single end-user records, no ids of live records.

## wiki-work-log

1. Open `docs/wiki/work-log.md`. If it is missing, create it from the
   [work-log template](../../wiki/references/pages/work-log.md).
2. New ID: the highest `W-n` over open blocks and finished lines, plus one.
3. Write a `### <ID> <title>` block with the fields under `## Ready` at the
   position the builder chose (default: at the end; order is priority), or
   under `## Backlog`.
4. A program: one block for the program with `Sub-items:`, one block per
   sub-item with `Program:`.
5. A new revision: edit the block in place, raise `Revision`, replace
   `Approved:`. Never renumber a scenario; a removed number stays unused.
6. Plan changes status only between `ready` and `backlog`, and to
   `cancelled` when the builder drops an item that has not started: shrink
   it to one line under `## Done and cancelled`, for example
   `- W-7 <title> | cancelled 2026-12-03 | <reason in a few words>`.
   If that was the last open sub-item of a program, shrink the program too:
   `cancelled` with a short reason when every sub-item was cancelled,
   otherwise `- W-5 <title> | done 2026-12-03 | sub-items W-6, W-7`.
   Every other status belongs to deliver.
7. Set `updated` in the front matter.

Close the write as "Closing a write" in
[wiki-validator.md](../../../shared/wiki-validator.md) says, with a log line
such as `- 2026-12-03 Planned W-7 <title>. [Work log](work-log.md)`. When
the check finds errors in pages you did not touch, also suggest the wiki
skill to the builder ("the project notes need tidying"), without naming the
check. Never show Git to the builder.

Read the block back from the file and compare it with the approved item.

## cessy-board

The board is a process in the project's own app, so writing an item changes
live data on purpose. It needs the full connection and the app check of
[project-start.md](../../../shared/project-start.md) before every write.

1. Read `## Where our work lives` in `meta/project.md`: the `Create item`,
   `Move item` and `Update item` commands, the `List` view and the
   `Status values` mapping. Use no other command and never write a view
   directly.
2. Read the live definitions of these commands (`get_commands`, or
   `design__tool_contract__get` for `execute_command`). The live definition
   wins over this page.
3. Search the `List` view for an item with the same result before creating
   one.
4. Run `Create item` with `execute_command`, without `workspaceId`, with a
   fresh UUID as `idempotencyKey`. Fill the board's own fields from the
   field block; whatever has no field of its own stays in the item's text,
   so the whole block is stored.
5. The board must give the item a short key that matches the ID pattern of
   the work-item contract. If it does not, stop and tell the builder that
   the board needs a small fix, planned as its own item.
6. Set the status with `Move item`, mapped through `Status values`; place it
   in `ready` at the position the builder chose.
7. A new revision uses `Update item`. If the command replaces the text,
   send the complete new block, never a part.
8. An item the builder drops before work started moves to `cancelled`. If
   it was the last open sub-item of a program, move the program too:
   `cancelled` when every sub-item was cancelled, otherwise `done`.
9. After a timeout or a lost answer, read the `List` view first. Repeat the
   identical call with the same `idempotencyKey` only when the item is
   absent. Never try a different command instead.
10. Read the item back from the `List` view and compare it with the approved
    item. A view can lag for a moment; read again before you conclude
    anything failed.

A rejected command: explain the reason to the builder in plain words and
stop; do not route around it.

In cessy-board mode the wiki changes only for a correction line in
`meta/runs.md`, for example
`- 2026-12-03 | scope | plan | Builder narrowed the goal to one channel`,
newest first under `## Corrections without a Task Run`. That write needs no
index and no log line: run the check and commit silently, as the exceptions
of "Closing a write" in [wiki-validator.md](../../../shared/wiki-validator.md)
say. Decision pages go through the wiki skill.

Moving every open item from the work log to a new board:
[board-switch](board-switch.md).
