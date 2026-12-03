# Switching to the board

How `plan` moves the open items of the work log to a board that the project
built as its own planned change.

Only when the builder decided to switch (BD-GOVERNANCE), the board is live
and verified, and no work-log item is `in-progress` or `in-review`, as
"Switching to a board" in
[where-work-lives.md](../../../shared/where-work-lives.md) says. While
`work_lives_in` is still `wiki-work-log`:

1. Create every open item of `work-log.md` on the board, `ready` items in
   their order, then `backlog`, with the cessy-board steps of
   [writing](writing.md). Keep each item's fields, `Revision` and
   `Approved:` unchanged; set its status with `Move item`.
2. Read each one back. A board key that equals any ID the work log used,
   open or finished, is a stop: tell the builder the board needs a small
   fix first.
3. Leave `work-log.md` untouched and continue with the wiki skill. It sets
   `work_lives_in: cessy-board`, writes the five lines and removes
   `work-log.md` in the same commit.

If you stop halfway, the work log stays the place of work; a later run finds
the created items through the `List` search and continues.
