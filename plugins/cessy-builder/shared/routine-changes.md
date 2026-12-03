# Contract: writing and changing routines

For `wiki`, `dream` and `setup`. How skills read routines:
[routines.md](routines.md).

## Required format

```markdown
---
type: Routine
title: Our deliver routine
description: How this project delivers a work item.
skill: deliver
kit_version: 1
status: active
updated: 2026-12-03
---
# Our deliver routine

## When this applies
## Our steps
## Stricter rules
## Loosened rules
## History
```

- `skill` is one of `plan`, `deliver`, `review`, `release`, `steward`,
  `dream` and matches the file name.
- The five `##` headings are required, in this order, in English. Content is
  in the project language. An empty section says `None.`
- `## Our steps` holds only what differs from the skill default.
- `## History` lines read `- YYYY-MM-DD <who>: <what changed>`, newest
  first; `<who>` is the builder's name or role, or `dream run`. Name rules
  there without brackets.

Routine templates live only in the plugin (`wiki` references), with
`{{...}}` as the only placeholder syntax. `setup` and `wiki` create a routine
file only when the builder states a real difference from the defaults, and
fill or remove every placeholder first.

## Tighten, change a setting, loosen

- **Tighten freely.** Asking the builder more often, adding checks, adding
  risk items: no decision page needed. A **pure tightening** is defined in
  [risk-and-release.md](risk-and-release.md).
- **A setting** without a rule ID (a cap, threshold, time, size, format, or
  the order of steps) is changed in `## Our steps` as a builder decision
  (BD-GOVERNANCE) with a History line; no declaration. A step of the table
  in [routines.md](routines.md) never moves past the point it guards, and
  dream's limits listed there are not settings.
- **Loosening** a step, check or question of the table in
  [routines.md](routines.md) needs a declaration below and a decision page
  in `decisions/` with `decided_on` and `decided_by`. Rules marked never
  in [risk-and-release.md](risk-and-release.md) cannot be loosened at all.
  Anything else that removes or weakens a step, check or question is not
  routine content; say so plainly.
- **dream never loosens**, and never touches `meta/project.md`,
  `AGENTS.md` or `CLAUDE.md`.
- Undoing a dream tightening on the builder's word restores the earlier
  text, unless that goes below the plugin default.

## Declaring a loosening

Every loosening is one bullet under `## Loosened rules`, in this form:

```markdown
- [BD-PUBLIC] Help pages may be shared publicly without asking. Decision: [Public help pages](../decisions/2026-12-03-public-help-pages.md)
```

The linked decision page carries the flat key `loosens: BD-PUBLIC`. The
bullet names the scope in which it applies; outside that scope the rule
holds. The validator reads the rule IDs from `rules` in
[kit.json](kit.json) and checks:

1. Each bullet under `## Loosened rules` starts with a rule ID in brackets
   whose `loosenable` is `with-decision`, and names no other rule ID, with
   or without brackets.
2. The bullet links a page in `decisions/` that exists, has
   `type: Decision`, `status: active`, `decided_on`, `decided_by`, and
   `loosens` equal to the bullet's ID.
3. Bracketed IDs under `## Stricter rules` are allowed and mean "tightens
   that rule" (`BD-*`, `SR-*` or a project `PX-*`). Under `## When this
   applies`, `## Our steps`, `## History` and above the first heading they
   are errors.
4. A phrase from `loosening_phrases` in kit.json outside `## Loosened rules`
   is a notice.

`None.` is the only allowed non-bullet text in that section. Any error makes
skills treat the routine as having no loosening. The validator cannot judge
meaning: a bracketed bullet that in fact loosens passes check 3 and is still
ignored ([routines.md](routines.md), reading rule 5).

## Who changes routines

- The builder, through the `wiki` skill: any change. A loosening first gets
  its decision page.
- `dream`: at most one pure tightening per run, recorded in `## History` and
  reported to the builder, who can undo it in one sentence (through
  `wiki`, with a History line naming the builder). To hold it, dream may
  create a missing routine file in the required format. A clarification or
  anything else is a proposal to the builder. Run-state writes to
  `meta/runs.md` do not count toward the limit.
- Any other change to a routine is a builder decision (BD-GOVERNANCE).
