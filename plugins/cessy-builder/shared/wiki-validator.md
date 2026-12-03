# Contract: the wiki validator and closing a write

One standard-library Python 3 script checks the structure of a project wiki.
It checks structure, not truth: a green run never means the wiki matches
Cessy today. Never name it to the builder.

## Finding it

The plugin root is two folders above the folder of the running SKILL.md
(`<plugin root>/skills/<skill>/SKILL.md`); shared contracts are in
`<plugin root>/shared/`. This holds in Claude and Codex.

```text
python3 <plugin root>/skills/wiki/scripts/wiki_check.py check <project>/docs/wiki [--today YYYY-MM-DD]
python3 <plugin root>/skills/wiki/scripts/wiki_check.py index <project>/docs/wiki --write
```

Where `python3` is missing (common on Windows), use the first of `py -3`
or `python` that reports Python 3.9 or newer. Exit codes: 0 no errors
(notices allowed), 1 errors, 2 usage error or unreadable wiki (fix the path;
never edit plugin files). Standard output holds only finding lines,
`ERROR|NOTICE <code> <path>: <message>`.

## Closing a write

Once per request that changed the wiki, in this order:

1. `index --write`. `index.md` is never edited by hand.
2. One log line at the top of `log.md`, newest first:
   `- YYYY-MM-DD <at most three sentences> [<page title>](<path>)`. No
   counts, no current state.
3. `check`. Errors on paths this write touched, and errors it caused
   elsewhere (a link to a page it moved or removed), are fixed until none
   is left; fix notices on pages you touched where you can. Other errors do
   not block the commit: mention them once and suggest tidying the project
   notes with the `wiki` skill. A `secret` finding, in any file, is removed
   from the file, and the builder told in plain words, before anything is
   committed.
4. Commit silently, staging only named paths: `git add docs/wiki`, plus
   `AGENTS.md` and `CLAUDE.md` when they changed. Never `git add -A` or
   `git add .`; never stage `docs/files/` or anything else. Then
   `git commit -q -m "<skill>: <short English summary>"`.
5. Push only to the backup remote `setup` created and recorded in the
   local Git setting `cessy.backup` (never committed):
   `git push -q <that remote> HEAD`. No recorded remote, no push, whatever
   remotes the folder has. A failed push never stops work; mention it only
   when it fails again in the same conversation.

Exceptions: a write that touches only `meta/runs.md` skips steps 1 and 2,
and an error already in that file does not block it (mention it once);
`deliver` adds log lines only for the record steps in
[delivery-summary.md](delivery-summary.md). Without Python or Git, finish
the write, skip what is missing, and tell the builder once that `setup` can
fix it.

## Checks (for audits)

Errors unless marked notice:

1. **Structure:** `index.md`, `log.md`, `meta/project.md`, `meta/runs.md`
   exist; only the folders of [wiki-layout.md](wiki-layout.md); each page has
   the `type` of its folder; no hidden file or folder, no file that is not
   a page.
2. **Front matter:** flat `key: value` only; required keys and enum values
   per type; ISO dates and UTC times; no duplicate keys; no `{{...}}`
   placeholder left.
3. **Index:** matches what `index --write` would produce.
4. **Links:** every relative link inside the wiki resolves.
5. **Kit version:** above [kit.json](kit.json) `kit_version`: error "update
   the plugin"; below it: notice; a routine's `kit_version` older than the
   project's: notice.
6. **Routines:** file name allowed by [routines.md](routines.md); `skill`
   matches it; the five headings in order, none empty; only the title above the first; `## History` lines
   in their format.
7. **Loosening:** the declaration checks in
   [routine-changes.md](routine-changes.md), rule IDs from kit.json.
8. **Project and work log:** the five body sections exist and are not
   empty (`None.` allowed); `## Extra risk items` bullets start with
   `[PX-<slug>]`. By `work_lives_in`
   ([where-work-lives.md](where-work-lives.md)): `cessy-board` needs the
   fixed lines and no `work-log.md`; `wiki-work-log` needs `work-log.md`
   with its sections, block and line formats (Status matches section, a
   `done` line links its record, a program or a spike as shown, no ID
   twice).
9. **Decisions:** file name `YYYY-MM-DD-<slug>.md`; `superseded` needs
   `superseded_by` pointing to an existing decision.
10. **Deliveries:** file name `YYYY-MM-DD-<work_item in lower case>.md`;
    the rules of [delivery-summary.md](delivery-summary.md); one
    `task_run` in two records is an error.
11. **Run state:** keys and line formats of [run-state.md](run-state.md);
    every section newest first.
12. **Evidence markers:** `observed:` without tool or date, `decided:`
    without date and person, `correction:` without category, date and
    person.
13. **Log** (notice): an entry over three sentences or without a link.
14. **Stale** (notice): `review_by` in the past; a delivery `in-progress`
    with `updated` over 14 days ago; an open question raised over 30 days
    ago; a page over 1,500 words (not `index.md`, `log.md`,
    `meta/runs.md`).
15. **Secrets:** obvious key, token or password patterns in any file under
    `docs/wiki`, and in `AGENTS.md` and `CLAUDE.md`.
