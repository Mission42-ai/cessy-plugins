# Contract: risk classes and who decides on release

Every work item carries a risk class with a one-line reason; it decides who
makes a reviewed change live. Routines cite the stable rule IDs below
([routines.md](routines.md)). How a release is done:
[release-procedure.md](release-procedure.md) (`deliver` only).

## Risk classes

- **normal**: the agent may make it live itself once every condition of the
  release gate holds.
- **builder-decides**: the builder decides in chat before it goes live.

A missing or unclear class means builder-decides. `plan` sets the class as a
floor; `deliver` and the reviewer may raise it, never lower it.

The **effective class** is the highest of: the work item, deliver's own
classification, and the `Risk class` line of the latest verdict. Before the
release gate, deliver writes it into the item (no new revision), a
checkpoint and the delivery record `risk_class`.

Lowering: the builder may lower only a class `plan` set above this list. On
a change touching a BD rule, the builder's "go" is not a class change but
the release decision for that exact ChangeSet.

## Built-in list: always builder-decides

| ID | The change touches | Loosenable |
|---|---|---|
| BD-DATA | Production data: migration, deletion, backfill, or reinterpretation of existing records | with decision |
| BD-ACCESS | Roles, permissions, auth rules, login, tenant boundaries | with decision |
| BD-EXTERNAL | Adapters, credentials or HTTP modes with external effect: e-mail, messages, writes to third-party systems | with decision |
| BD-MONEY | Financial effects: payments, invoices, prices, bookings | with decision |
| BD-PUBLIC | Public page sharing or other public visibility | with decision |
| BD-BREAKING | Removing or renaming commands, events or projections used by live pages or data | with decision |
| BD-GOVERNANCE | `AGENTS.md`, `CLAUDE.md`, `meta/project.md`, or a routine change that is not a pure tightening | never |

A **pure tightening** adds a step, check, question or risk item and removes
or weakens nothing. Rewording that could change meaning is not one.

Projects add items in `meta/project.md` `## Extra risk items` as bullets
`- [PX-<slug>] <item>`; routines add them under `## Stricter rules`. Only the
builder removes a project item (BD-GOVERNANCE); a built-in item is removed
only by a declared loosening ([routine-changes.md](routine-changes.md)).

## Further safety rules

| ID | Rule | Loosenable |
|---|---|---|
| SR-WORKSPACE | Unreleased work is built and tested only in its Workspace, with invented data. Copying live records into a Workspace needs the builder's yes for that item (decision line) | never |
| SR-EVIDENCE | A scenario counts as met only with runtime or browser evidence; untested is never met | never |
| SR-WAYBACK | The current Production Release is captured before every promotion | never |
| SR-REVIEW | Every ChangeSet gets an independent review verdict before release | with decision |
| SR-VERIFY | Every promotion is followed by a live verification | with decision |

Both tables mirror `rules` in [kit.json](kit.json).

**What a declared loosening changes.** A valid BD declaration makes changes
within its stated scope normal for that rule. A valid SR-REVIEW or SR-VERIFY
declaration, within its stated scope, only lets the builder decide in chat
to release without the second check, or to finish without the live check;
it never permits a release without the builder. Outside the scope, the rule
holds. The agent names the declaration it relied on in a checkpoint and in
the delivery record.
