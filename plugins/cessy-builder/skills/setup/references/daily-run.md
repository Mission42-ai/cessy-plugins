# Plugin updates and the daily check-in

## Automatic plugin updates

The plugin is improved centrally; the project's own notes and routines are
never touched by an update. Ask the builder to turn on automatic updates and
guide them through the screen in plain words:

- **Claude desktop, Cowork, claude.ai:** Customize, then Plugins, then the
  `cessy-plugins` marketplace: turn on **Sync automatically**.
- **Claude Code:** the builder types `/plugin`, opens **Marketplaces**,
  selects `cessy-plugins` and turns on automatic updates.
- **Codex:** there may be no switch. Then say: "When I tell you an update is
  available, or you want the newest version, just ask me to update the Cessy
  plugin." On that request run
  `codex plugin marketplace upgrade cessy-plugins` and
  `codex plugin add cessy-builder@cessy-plugins`, then ask for a restart.

If a screen looks different, find the matching setting with the builder; do
not skip the step silently. Never change files inside the installed plugin.

## The one daily task

What the task is, which schedulers qualify, its name, its default time and
its exact prompt are fixed in "The scheduled task" in
[daily-run](../../../shared/daily-run.md). Install that prompt as it stands:
fill `{PROJECT_FOLDER}` with the absolute project folder and add nothing.
Name the task "Daily check-in" in the project language, then the project
name. Use the time the builder agreed (default 06:30 local). Tell the
builder that it runs only while the computer is on and the app is open, and
that a missed run starts when the app opens again.

Only a local scheduled task of the Claude desktop app or an automation of
the Codex app qualifies. Never use cloud scheduled tasks (they cannot see
this folder), and never a terminal scheduler or command-line client.

### One computer, one task

The check-in reads the project notes on the computer it runs on, so each app
has exactly one, on one computer, in one folder. Before installing:

- Ask whether this app already has a daily check-in on another computer or
  in another folder. If yes, install none and say why: two check-ins would
  each pick up and check the same work, and neither sees the other's notes.
- In an existing project, recent lines under `## Steward runs` in
  `meta/runs.md` while this computer has no such task mean it may run
  elsewhere: ask before installing.
- Look in the scheduler for a task already set up for this folder. Repair
  that one (time, prompt) instead of adding a second.

### Claude desktop (Code tab, Cowork)

1. Create it with the scheduled-task tool from this conversation, so it runs
   in this project folder: an id such as `cessy-daily-<project slug>`, the
   name above as title, the contract's prompt, a one-line description, and
   the cron expression `30 6 * * *` (local time) or the builder's time. Do
   not set a model. Do not create it from a conversation that skips all
   approvals, since the task may keep that mode.
2. If no scheduling tool is available in this conversation, walk the builder
   through the app's scheduled tasks screen (new task, this folder, daily at
   the chosen time, the contract's prompt).

### Codex app

Use the Codex app's **Automations**: a new automation for this project
folder, daily at the chosen time, with the contract's prompt. It must run
locally in this folder, never in a separate copy (worktree) or the cloud:
otherwise its notes are saved outside this folder and the morning checks
see no run. Create it with an automation tool if this conversation has one;
otherwise walk the builder through the screen. Do not write automation files
by hand.

### No qualifying scheduler

Claude Code in a terminal, Codex without the app, and other surfaces: tell
the builder that the check-in runs only when they ask for it, for example
"What is waiting in my Cessy project?". Offer to set up the daily task later
from the Claude desktop app or the Codex app in this same folder.

## Test run with the builder present

First set the permissions with [permissions](permissions.md), together with
the builder. Then start the task once ("Run now", or the tool that runs a
scheduled task) while the builder watches. If it asks for something on that
list, the builder chooses "always allow"; for anything else, "ask each
time".

After the run, read `docs/wiki/meta/runs.md`: a new line under
`## Steward runs` means it worked. If it is missing in Codex, check first
that the automation runs locally in this folder. If the run stopped on a
question that needs an approval on the list, have the builder allow it and
run it once more. If it failed for another reason, tell the builder plainly
and note it in the summary; setup is still complete.
