# UI review in the Workspace preview

Use this when the change touches a page, a page module or asset, the design
system, or anything the builder sees. Reading page source or a successful
compile is not UI evidence.

## Before you start

- Read `design__reference__get` topics `pages` and `test-artifacts` if not
  read in this session.
- Read the tool contract of each browser tool before its first use
  (`design__tool_contract__get`), including its Workspace selector and its
  default ([design-mcp.md](../../../shared/design-mcp.md)).

## Steps

1. Open a Workspace-bound session: get an agent view for the page slug with
   the Workspace id (`design__page__preview`), then `design__browser__open_page`
   with that URL, or with `workspaceId` and `slug`. Never open a page
   without the Workspace id; that is Production.
2. `design__browser__snapshot`, then act as a user would for each UI
   scenario: the `When` of the scenario with the invented data in the
   Workspace. Actions in the preview affect only the draft copy; never type
   real personal data.
3. Take a new snapshot after every change of state.
4. Trigger the empty, failure, permission and repetition cases the item
   names.
5. `design__browser__eval_diagnostics`: no unexplained console errors,
   failed requests or page diagnostics. Unexplained ones are blocking
   `[ui-quality]` when they affect a scenario, otherwise should-fix.
6. `design__browser__screenshot` of the central success state and of each
   relevant different state, at the default desktop size and at one narrow
   width (about 390 pixels) when the page is used on phones. You attach
   nothing, so the verdict is the only way back to your screenshots: cite
   each as `screenshot <artifactRef> <state>, <width>` in the scenario line,
   with the `artifactRef` the tool returns. When it returns none, the
   screenshot was not stored; say so in the citation.
7. When a shared module, global style or the design system changed, open at
   least one other page that uses it (`design__page__dependencies_inspect`)
   and check it still works.
8. `design__browser__close` the session.

## Quality dimensions

For each, write it into the verdict only when it fails; check it or decide
it does not apply:

- clear hierarchy: the main action and the main information are obvious;
- desktop and narrow screens: nothing overlaps, cuts off or scrolls sideways;
- keyboard and focus: the flow works without a mouse, focus is visible;
- loading, empty and error states: present and in plain words;
- disabled and no-permission states: understandable, not silent.

A failing dimension is should-fix `[ui-quality]`; it is blocking when it
makes a scenario fail.

## Implementer screenshots

Screenshots attached to the Task Run count only when they name the scenario
and match the reviewed state. Your own observation decides when they differ.
