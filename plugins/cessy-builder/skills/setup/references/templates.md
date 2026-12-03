# Files setup creates

Page templates live only in the `wiki` skill's references; setup fills them
and keeps no copies. Fill every `{{...}}` placeholder; none may remain. Keys,
section headings and field labels stay English; titles, descriptions and
text are in the project language. Dates are local `YYYY-MM-DD`. Paths are
relative to the project folder. Layout and rules:
[wiki-layout](../../../shared/wiki-layout.md).

## Values you find yourself

- `language`: the language the builder writes in (for example `de`, `en`).
- `timezone`: the computer's IANA time zone. macOS: `readlink /etc/localtime`
  (the part after `zoneinfo/`). Linux: `timedatectl show -p Timezone --value`
  or `/etc/timezone`. Windows: `tzutil /g` gives a Windows name; translate it
  (for example `W. Europe Standard Time` to `Europe/Berlin`). Ask the builder
  only when this fails or the result looks wrong.
- `app_name`, `app_id`: on the full connection from `get_app`; on the
  read-only one `app_id` is the `appId` an app-scoped read returns and
  `app_name` the name the builder confirmed
  ([connect-cessy](connect-cessy.md)).
- `kit_version`: `kit_version` in [kit.json](../../../shared/kit.json).
- `work_lives_in`: `wiki-work-log` at setup (see [board](board.md)).
- `upstream_feedback`: `allowed` only on the builder's clear yes after the
  explanation in step 5, otherwise `off`.
- Form of address: how the builder writes (for example "du" or "Sie" in
  German).

## Pages, each from its `wiki` template

| Page | Template | What setup puts in |
|---|---|---|
| `docs/wiki/meta/project.md` | [project](../../wiki/references/pages/project.md) | the values above; `## Where our work lives`: one sentence linking `../work-log.md`; `## Extra risk items`: `None.` unless the builder named one |
| `docs/wiki/meta/runs.md` | [runs](../../wiki/references/pages/runs.md) | the four run keys present and empty; the five sections without entries ([run-state](../../../shared/run-state.md)) |
| `docs/wiki/work-log.md` | [work-log](../../wiki/references/pages/work-log.md) | the five sections; the board item below, if chosen |
| `docs/wiki/log.md` | [log](../../wiki/references/pages/log.md) | its one line is the log line of this write |

`docs/wiki/index.md` is never written by hand: generate it as "Closing a
write" in [wiki-validator](../../../shared/wiki-validator.md) says.

If the builder chose the board, add it under `## Backlog` as `W-1` in the
block format of [work-item](../../../shared/work-item.md) with only what a
backlog item needs: ID and title (the result in business words, for example
"See and order our planned changes in the app"), `Status: backlog`,
`Revision: 1`, and `Intent` and `Goal` in the builder's words. The `plan`
skill completes the rest.

Routines, if any: from the `wiki` skill's routine templates, as
[routine-changes](../../../shared/routine-changes.md) says.

## `AGENTS.md` (project root)

Thin pointer only, no workflow rules. In English, so every agent reads it the
same way:

```markdown
# {{project name}}

{{One sentence: what the app is for.}} This folder holds the project notes for
the Cessy app "{{app name}}".

Use the cessy-builder skills for all work on this app.

- Project identity and settings: `docs/wiki/meta/project.md`
- How this project works: `docs/wiki/routines/`
```

## `CLAUDE.md` (project root)

Only the pointer, which Claude reads as an import:

```markdown
@AGENTS.md
```

## Existing files

If `AGENTS.md` or `CLAUDE.md` already exists with other content, do not
overwrite it: show the builder in one sentence what is there, propose to keep
it outside these files (for example in `docs/files/`), and change them only
with their yes. If that content holds workflow rules, tell the builder
plainly that rules there never loosen anything and that how the project
works belongs in its routines; offer to record a real difference there.
Existing wiki pages are never replaced by these templates.
