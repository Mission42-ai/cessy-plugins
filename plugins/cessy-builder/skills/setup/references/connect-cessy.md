# Connecting the Cessy app

Use this when no Cessy connection for this app is visible (connections of
other apps may be), or when the builder wants to add the connection that
can make changes. Once a connection works, the live
references (`design__reference__get`) and tool contracts are the source of
truth; screen names here may change.

## Two kinds of connection

| | Can only read | Can also make changes |
|---|---|---|
| Good for | looking around, explaining the app, planning in the work log, the daily check-in report | building and releasing changes, the second check, the board, resuming work, feedback to the Cessy team |
| What the builder risks | nothing in the app | changes still go through a draft copy, checks and the rules on going live |

Recommend the connection that can make changes for a builder who wants to
build. A builder who only wants to explore may start with read-only and add
the other later. Both may be configured at the same time; skills then use the
one that is needed.

## Where the builder finds the link

In Cessy: open the app in the Designer, then **Overview**, then **MCP
Connections**. It shows a ready-made link for each kind of connection. The
builder copies the link for the chosen kind and tells you the app's name as
it shows there. This link is the only thing the builder copies during setup;
it is not shown back in chat and is never written into the project notes.

## Names: one connection per app and kind

The builder may have several Cessy apps, each in its own project folder.
Name every connection after its app and kind, with a short slug of the app
name: `cessy-<app slug>-full` or `cessy-<app slug>-read`. Before adding,
look at the connections already configured. Never remove, rename or replace
one; one with this name that works for this app is reused, not added again.

## Adding it to the client

**Claude desktop, Cowork, claude.ai.** Settings, then **Connectors**, then
**Add custom connector**. Name: "Cessy", the app name and the kind, for
example "Cessy <app name> (full)". URL: the copied link. Claude opens a
Cessy sign-in in the browser; the builder signs in and allows access. Then
start a new conversation in the same project folder, or reload the
connectors, so the tools appear.

**Claude Code in a terminal.** Add it for this project folder yourself, at
the default scope (this folder only; never add `--scope`):

```text
claude mcp add --transport http cessy-<app slug>-full "<copied link>"
```

Then the builder types `/mcp` in the conversation, picks that entry and
signs in in the browser.

**Codex.** A Codex connection holds for every folder on this computer, so
list the existing ones first (`codex mcp list`), then add and sign in:

```text
codex mcp add cessy-<app slug>-full --url "<copied link>"
codex mcp login cessy-<app slug>-full
```

The builder signs in in the browser. Restart the conversation so the tools
are loaded.

If the client asks for anything else (client ids, secrets, scopes), stop and
tell the builder that the Cessy link should work on its own; check the Cessy
documentation's connect guide with them.

## Checking it

1. A Cessy connection has a tool whose name ends with
   `design__reference__get`; both kinds have it. A connector prefix in front
   is normal. It can make changes when a tool ending with
   `design__task_run__start` is present.
2. Identify the app (the app check of
   [project-start](../../../shared/project-start.md)):
   - Full connection: call `get_app` (no argument on an app connection);
     it gives name and id.
   - Read-only connection, which has no `get_app`: call
     `design__model__get_domain_model` (read its tool contract if a
     parameter is unclear) and take the id from `data.appId`. The name is
     not shown there: describe in a few business words what the model holds
     and ask the builder for the app's name as Cessy shows it.
3. Get the builder's yes that it is the right app. Record name and id in
   `meta/project.md`; the builder never sees the id.

Several Cessy connections for different apps: identify the app on each as
above, show the names (or what each model holds), and let the builder
choose; if none is this app, add one as above. In an existing project the `app_id` in `meta/project.md` decides; on
a different id stop and explain. If the id matches but `get_app` shows
another name (the app was renamed, or the name came from the builder on a
read-only connection), set `app_name` to the name `get_app` shows, with the
builder's yes.

If sign-in keeps failing or the tools do not appear after a restart, stop
setup at this point, explain in plain words, and offer to continue as soon as
the connection works. Do not continue without a confirmed app.
