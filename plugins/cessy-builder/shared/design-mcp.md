# Contract: working with the Cessy Design MCP

Every skill that talks to Cessy loads this file first. It holds the rules
that do not change with the platform version. Platform detail is read live.

## Find the tools

- Tool names in this plugin are the canonical Design MCP names, for example
  `design__task_run__start`. Your client shows them with a connector prefix
  (for example `mcp__<connector>__design__task_run__start`). Use the tool whose
  name ends with the canonical name. Never assume a prefix.
- Some tools exist only under a flat name (`get_app`, `get_changeset`,
  `list_changesets`, `get_playbook`, `rollback_environment`,
  `submit_feedback`, runtime reads such as `list_errors`). Flat names of
  canonical tools are transitional aliases; prefer the canonical one.
- If a named tool is missing or its parameters are unclear, call
  `design__tool_contract__get` with the name, or `design__capabilities__list`.
  The live contract wins over this plugin on tools, parameters and platform
  behaviour; who decides on a release is fixed in
  [risk-and-release.md](risk-and-release.md). Never invent parameters.
- Several Cessy connections may be configured. Use only the one whose app
  matches `docs/wiki/meta/project.md` (next section).

## Check the app before any write

The app check is part of [project-start.md](project-start.md).

## Read-only versus full connection

The read-only connection cannot record Task Run state, review decisions,
feedback, browser clicks, test runs, edits, ChangeSets, promotion or
`execute_command`.

- Read-only suffices for: `plan` in wiki-work-log mode; `steward` listing,
  reporting and starting `dream`; `dream` except sending (it records reports
  as not sent).
- Full connection needed for: `plan` in cessy-board mode (it writes the
  board item, see [where-work-lives.md](where-work-lives.md)); `steward`
  resuming work, starting a reviewer, recording a due check on a board or
  closing a draft copy; `deliver`; `review`; `dream` sending
  `submit_feedback`.

If a needed write tool is absent, say which connection is needed and only
report; do not route around it.

## Live references instead of memory

Read `design__reference__get` before acting in an area you have not read in
this session. Topics by skill:

- plan: `modeling-interview`, `playbook`, `scoping`, `permissions`
- deliver: `workspace-changesets`, `large-edits`, `pages`, `design-system`,
  `workspace-seeding`, `test-artifacts`
- review: `workspace-changesets`, `test-artifacts`, `pages`
- deliver and review, when roles, permissions, login or tenant boundaries
  change: `permissions`
- steward: `error-handling`, `workspace-changesets`

Large topics are paged: continue with `nextOffset`; read only what the
current step needs.

## Complete lists

`design__task_run__list` takes the most recently updated runs up to its
limit and filters by status afterwards, so a status filter can miss older
runs. Wherever a list must be complete (before starting an item, finding a
run that waits for review, steward, dream), call it with status `all` and
limit 100 and filter locally. 100 returned rows may be incomplete: say so
instead of concluding that nothing else exists.

## Safety rules that always hold

- **Workspace, not Production.** Before any runtime call while testing
  unreleased work (test, probe, seed, preview, browser, adapter or policy
  test), read the tool contract for its Workspace selector and its default,
  and set the selector to the Workspace; a call without one may address
  Production. A tool with no Workspace selector, or whose contract says it
  uses real credentials or reaches outside systems, is not used for
  unreleased work without the builder's yes (BD-EXTERNAL). A Workspace
  binding alone does not prove there is no outside effect. Production is
  never a test data source; copying live records into a Workspace needs the
  builder's yes (SR-WORKSPACE in [risk-and-release.md](risk-and-release.md)).
- **Read before retry.** After a timeout or lost answer on a write, read the
  current state first (artifact hash, operation, Task Run, ChangeSet). Repeat
  only the identical call, and only when the read proves it did not happen or
  the platform marks it retryable.
- **Contract before memory.** Unknown or risky action: read its tool contract
  first.
- **No workarounds.** When the platform blocks a correct path, do not build a
  detour into a skill or routine. Report it (see
  [interventions-and-feedback.md](interventions-and-feedback.md)) and stop
  or continue by an equally safe documented path.
- **No secrets.** Never put secret values into Task Runs, ChangeSet
  statements, test specs, the wiki or feedback.
