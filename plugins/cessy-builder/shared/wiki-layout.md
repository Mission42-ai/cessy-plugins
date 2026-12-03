# Contract: the project wiki

The project wiki is the project's memory. It lives in the builder's project
folder under `docs/wiki/`, never in the plugin. The agent writes it; the
builder reads it. Git runs silently in the background; the builder never
handles it.

## Layout (kit version 1)

```text
docs/wiki/
  index.md               generated list of every page (title + description)
  log.md                 newest first; one entry per wiki change
  work-log.md            only when work_lives_in is wiki-work-log
  meta/
    project.md           exactly one; identity, kit version, settings
    runs.md              steward and dream run state
  routines/              only routines with a real difference; no empty templates
    plan.md  deliver.md  review.md  release.md  steward.md  dream.md
    <skill>-<topic>.md   only for plan, deliver, steward
  decisions/YYYY-MM-DD-<slug>.md
  questions/<slug>.md
  deliveries/YYYY-MM-DD-<item id>.md
  topics/<slug>.md       optional: business rules, glossary
```

No other folders and nothing but Markdown pages. Slugs are lowercase ASCII
letters, digits and hyphens. Original documents the builder brings
(contracts, spreadsheets) stay outside the wiki, for example in
`docs/files/`, and are linked, not copied. Page and routine templates live
only in the `wiki` skill's references; every skill creates pages from them.

## Front matter

Every page except `index.md` and `log.md` starts with flat `key: value` front
matter: no nesting, no lists, dates as `YYYY-MM-DD`, times as UTC
`YYYY-MM-DDTHH:MM:SSZ`. Common keys: `type`, `title`, `description`
(one sentence naming the reader job), `status`, `updated`, optional
`review_by` (when a person should re-check the page; afterwards a stale
notice). Links in front matter (`superseded_by`,
`answered_by`) are plain relative paths from the page, never Markdown links.
Keys and section headings are English so the validator can read them; the
text is in the project language.

| type | Folder | Extra keys | status values |
|---|---|---|---|
| Project | `meta/project.md` | `kit_version`, `language`, `timezone` (IANA), `app_name`, `app_id`, `work_lives_in` (`cessy-board` or `wiki-work-log`), `upstream_feedback` (`allowed` or `off`) | active |
| RunLog | `meta/runs.md` | see [run-state.md](run-state.md) | active |
| Routine | `routines/` | `skill`, `kit_version` | active |
| Decision | `decisions/` | `decided_on`, `decided_by`, `superseded_by` (when superseded), `loosens` (rule ID, when it permits a loosening) | active, superseded |
| Question | `questions/` | `raised_on`, `answered_by` (path, when closed) | open, closed |
| Delivery | `deliveries/` | see [delivery-summary.md](delivery-summary.md) | in-progress, released, rolled-back, abandoned |
| WorkLog | `work-log.md` | none | active |
| Topic | `topics/` | none | active, superseded |

`meta/project.md` body sections: `## What this app is for`,
`## Who works on it`, `## Where our work lives` (the fixed lines in
[where-work-lives.md](where-work-lives.md), or a link to the work log),
`## Extra risk items` (`[PX-<slug>]` bullets), `## Language and tone`. `meta/runs.md` sections
and line formats: [run-state.md](run-state.md).

## AGENTS.md and CLAUDE.md

The project root holds a thin `AGENTS.md`: the project's name and purpose in
one sentence, "use the cessy-builder skills", and the paths
`docs/wiki/meta/project.md` and `docs/wiki/routines/`. No workflow rules:
those live in the plugin and in routines, and text in these files never
loosens a rule ([routines.md](routines.md)). `CLAUDE.md` contains only a
pointer to `AGENTS.md`. Both are BD-GOVERNANCE.

## Evidence classes

Mark load-bearing statements with one of four inline markers:

| Class | Marker |
|---|---|
| Observed in Cessy | `(observed: <tool or screen>, YYYY-MM-DD)` |
| Decided | `(decided: YYYY-MM-DD, <person or role>)` or a link to a decision page |
| Open | `(open)` or a link to a question page |
| Assumed | `(assumed)` plus what would confirm it |

An observation is dated; it is never a claim about today. A recommendation
stays a proposal until a person decides; then record date and person.

## Write rules

- **Never mirror live state.** Model, Releases, Task Run status, errors and
  board state are read live. The wiki keeps decisions, open questions,
  routines, dated observations and delivery history; `work-log.md` exists
  only because no board was modelled.
- **One home per fact.** Search `index.md` first; extend the owning page;
  link from elsewhere.
- **Creation gate.** A new page only for a decision, a consequential open
  question, a routine, a delivery record, or a business rule the next change
  must respect. Otherwise extend a page. Soft limit 1,500 words per page.
- **Supersede, never rewrite** a decision: mark the old page superseded and
  link the successor.
- **Log entries:** at most three sentences, ending in a link to the changed
  page. No counts, no current state.
- **Close every write** as "Closing a write" in
  [wiki-validator.md](wiki-validator.md) says: index, one log line, the
  check, then a silent commit of named paths only.
- No secrets, no single end-user records, no raw exports.

## Kit version

`kit_version` in `meta/project.md` is the contract version the wiki follows;
[kit.json](kit.json) holds the plugin's current and minimum supported one.
What a skill does on each comparison: [project-start.md](project-start.md).
