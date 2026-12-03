# Browser QA and screenshots

Required for any change the builder can see: page source or metadata, a
shared module, an asset, the design system, or behaviour shown on a page. A
successful compile is not evidence. Read `design__reference__get` topics
`pages` and `design-system` first.

## Flow in the draft copy

1. Open the Workspace page with the browser tools (`design__browser__*`),
   passing the Workspace as the live tool contract says. Use only
   Workspace-bound URLs.
2. Take a snapshot to get stable element references.
3. Walk the main flow as a user would, with the invented data.
4. Trigger the cases that matter: empty, error, retry, a refused
   permission, a repeated action.
5. Snapshot again after every state change; never act on stale references.
6. Read the diagnostics (`design__browser__eval_diagnostics`). No
   unexplained console error, failed request or page diagnostic may remain.
7. Screenshot the main flow and each distinct state that a scenario names.
8. Close the browser session.

When a shared module, global style or the design system changed, open at
least a sample of the other pages that use it.

Never loosen an access rule, guard or role to make a test pass. If a check
cannot be run, the scenario is `blocked`, not `met`.

## Quality dimensions

Mark each one `required` or `not applicable: <one sentence>`, and check the
required ones:

- clear hierarchy and wording in the project language, correct characters;
- desktop layout;
- narrow or mobile layout;
- keyboard use, focus and readable contrast;
- loading state;
- empty state;
- error state and what the user can do next;
- disabled or refused actions for people without the right.

## Screenshots

- Each screenshot is tied to a scenario, a screen size and the Workspace
  state it shows; invented data only.
- Attach each one to the Task Run (`design__task_run__attach_result`) so
  the reviewer and the builder can open it later. Attach the durable
  artifact reference from the screenshot result, as the attach contract
  asks, never a link that expires. A screenshot the result reports as not
  stored is not evidence.
- Image files never go into `docs/wiki`; how the builder sees them:
  [finish.md](finish.md), step 11.
- Screenshots do not replace interaction or diagnostics.
- In the summary, one line per screenshot says what it shows, in business
  words ([delivery-summary](../../../shared/delivery-summary.md)).

## Showing the builder

For the builder's own look, give the preview of the draft copy
(`design__page__preview`) and say plainly that it is not live yet. Give
only the link the live preview contract offers for people (the normal
preview or focus-mode link), never the agent view or session link: it
expires. The same holds for `previewUrls` and the summary. Never write
preview links into the wiki.

## Live check after release

As [release-procedure](../../../shared/release-procedure.md) says: open
the changed page in the live app and screenshot it. Do not submit
forms, click actions that write, or create test records in the live app. If
only a real write could prove a scenario, ask the builder.
