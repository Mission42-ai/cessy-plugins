---
name: setup
description: Set up a folder as a Cessy project, once, or repair that setup. Use when docs/wiki/meta/project.md is missing and the builder wants to work on a Cessy app, or asks to set up, connect or reconnect the project or to set up the daily check-in again (for example "Projekt einrichten", "mit meiner Cessy-App verbinden", "richte den täglichen Check neu ein"). Not for planning, building or recording anything in a project that is already set up.
---
# Set up a Cessy project

Make the current folder a ready Cessy project in one conversation: tools
present, Cessy app confirmed, project notes written, daily check-in running.
The builder answers business questions only; you do everything else.

Stop when the summary in step 9 is given, or earlier with a plain
explanation when a gate cannot be passed. Never change the app itself here.

Talk as [language-and-tone](../../shared/language-and-tone.md) says: the
builder's language, plain words, one question at a time with your
recommendation first. Never name Git, Python, the validator or ids unless an
installation needs the builder's approval.

Setup has no routine of its own. In an existing project, read every file in
`docs/wiki/routines/` before changing anything, and never overwrite one.

## Steps

1. **Surface and folder.** You need a shell and write access to a project
   folder (Claude Code, the desktop Code tab, Cowork with a folder, Codex).
   Without them, stop and say where to continue. For the home folder or one
   with unrelated files, propose a new folder named after the app.
   *Gate: a suitable folder you can write to.*

2. **Already set up?** If `docs/wiki/meta/project.md` exists, check instead
   of creating: run step 4, then repair only what is missing (steps 6 to 8),
   keeping every existing page and answer. If its kit version differs from
   [kit.json](../../shared/kit.json), act as the kit version part of
   [project-start](../../shared/project-start.md) says.

3. **Prerequisites.** Check `git --version` and `python3 --version`; guide a
   missing install and set up Git silently with
   [prerequisites](references/prerequisites.md), then offer the optional
   online backup once. *Gate: both commands work.*

4. **Cessy connection and app.** Read
   [design-mcp](../../shared/design-mcp.md) and the app check in
   [project-start](../../shared/project-start.md). Find the Cessy tools; if
   none is for this app, connect it with
   [connect-cessy](references/connect-cessy.md). Identify the app as it
   says (read-only has no `get_app`), get the builder's yes that it is the
   right one, and in an existing project compare it. Tell the builder whether the connection can only
   read or can also make changes, and what that means. *Gate: the app is
   identified and the builder confirmed it.*

5. **Business answers.** Read what you can first (the app, the computer's
   time zone, the conversation language). Then ask, one at a time:
   - what the app is for and who works on it (propose from what you read);
   - where planned changes live: recommend a board in the app, explained
     with [board](references/board.md) and
     [where-work-lives](../../shared/where-work-lives.md);
   - whether general observations may go to the Cessy team: read "Before
     sending" in
     [interventions-and-feedback](../../shared/interventions-and-feedback.md)
     and say plainly that, until the platform offers a report without it,
     each report carries a copy of the whole app design (model, page texts,
     settings). `allowed` only on a clear yes, otherwise `off`;
   - how this project works differently from the defaults; offer the two
     tips in [tips](references/tips.md).
   Show the result in a few plain lines, including the daily check-in time
   (default 06:30), and get one yes before writing.

6. **Write the project notes.** Read
   [wiki-layout](../../shared/wiki-layout.md) and
   [run-state](../../shared/run-state.md). Create the files in
   [templates](references/templates.md) from the `wiki` skill's page
   templates, with the four run keys present and empty. Write a routine only
   for a difference the builder stated, as
   [routine-changes](../../shared/routine-changes.md) says; never an empty
   routine or a loosening (that goes through the `wiki` skill). If the
   builder chose the board, add it as the first planned change in the work
   log and offer to plan it next.

7. **Check and save.** Close the write as "Closing a write" in
   [wiki-validator](../../shared/wiki-validator.md) says, fixing every error
   yourself. *Gate: the check reports no errors.*

8. **Updates and daily check-in.** Read
   [daily-run](../../shared/daily-run.md), then follow
   [daily-run](references/daily-run.md): turn on automatic plugin updates
   with the builder; install the one daily task, on one computer only,
   with exactly the contract's prompt; set its permissions with
   [permissions](references/permissions.md), then run it once together.
   Without a qualifying scheduler, say the check-in runs only when asked. *Gate: the test run wrote its line under
   `## Steward runs` in `meta/runs.md`, or the builder knows there is no
   daily task.*

9. **Summary.** Run the check once more. Then tell the builder in a few
   lines: the confirmed app, where planned changes live, time zone,
   feedback, daily time, anything left open, and the next step: "Tell me
   what your app should do next."
