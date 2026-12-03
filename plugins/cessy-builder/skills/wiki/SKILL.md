---
name: wiki
description: Keep the Cessy project notes in docs/wiki correct, small and valid. Use when the builder wants to record or look up a decision, open question or business rule, change how the project works ("from now on always ask me before..."), tidy or repair the notes, or update them after a plugin update. German examples - "halte diese Entscheidung fest", "was haben wir zu ... entschieden?", "ab jetzt immer ...", "räum die Projektnotizen auf". Not for planning or building app changes.
---

# Project notes

You keep the project wiki in `docs/wiki/`: decisions, open questions,
business rules, routines and delivery history; the live app is the only
truth about today. You are done when the change is written, checked and
committed. Hand over instead when the request is a change to the app
(`plan`) or building one (`deliver`).

Talk as in [language-and-tone](../../shared/language-and-tone.md): "project
notes", "our agreed way of working", "recorded decision". Never mention
files, Git or the check script; never ask the builder to edit anything.

This skill has no routine of its own; it reads all routines to audit or
change them ([routines](../../shared/routines.md)).

## Steps

1. **Orient.** Start as [project-start](../../shared/project-start.md)
   says, then read `index.md` and load
   [wiki-layout](../../shared/wiki-layout.md). A project below the plugin's
   kit version: follow [migrations](references/migrations.md) once the
   builder agrees.
   *Gate:* you know the project language and may write.

2. **Answer look-ups from the right source.** Decisions, questions, rules
   and history come from the wiki, with their evidence class. The app today
   (model, what is live, work status, errors) is read live
   ([design-mcp](../../shared/design-mcp.md)); a wiki observation only says
   what was seen on its date. A pure look-up ends here.

3. **Find the one home.** Search the index, then the likely pages.
   Reconcile the new fact: confirm, extend, contradict, supersede, open a
   question, or drop it as of no lasting value. Keep a contradiction
   visible until a person decides. An answered question gets `closed` and
   `answered_by`.
   *Gate:* you can name the page you will change, or the creation-gate
   reason for a new one.

4. **Write.** New pages start from [page templates](references/pages/);
   fill or remove every `{{...}}`. "Decided" needs a person and a date; a
   recommendation, silence or a vague yes stays `(assumed)`, and you say
   so. Supersede decisions, never rewrite them. Everything else as
   "Write rules" in [wiki-layout](../../shared/wiki-layout.md) says.

5. **Routine changes.** Load
   [routine-changes](../../shared/routine-changes.md) and
   [risk-and-release](../../shared/risk-and-release.md). Every routine
   change, and any change to `meta/project.md`, `AGENTS.md` or `CLAUDE.md`,
   is the builder's decision: show it in plain words, name the concrete
   risk, get a clear yes. Create a routine only for a real difference, from
   the [routine templates](references/routines/). Add a History line per
   change, newest first; name rules there without brackets.
   - Tightening: add the step, check or bracketed bullet under Stricter
     rules.
   - A setting (cap, threshold, time, size, format, or order of steps;
     a guarded step never moves past its point; dream's limits are not
     settings): change it in `## Our steps`; no declaration.
   - Removing or weakening a step, check or question of the table in
     [routines](../../shared/routines.md) is a loosening: write the
     decision page first (`decided_on`, `decided_by`, `loosens`), then one
     declaration bullet with one rule ID, linking it. `## Our steps` never
     weakens a table item. Rules marked never cannot be loosened; nothing
     else may weaken a step. Say so plainly.
   - Undoing a dream change on the builder's word: restore the earlier
     text (never below the plugin default), add the History line, and add a
     line under `## Corrections without a Task Run` in `meta/runs.md`
     ([run-state](../../shared/run-state.md),
     [interventions-and-feedback](../../shared/interventions-and-feedback.md)).

6. **Switching to the board**, only after `plan` has created every open
   item on the board and read each back
   ([where-work-lives](../../shared/where-work-lives.md)): set
   `work_lives_in: cessy-board`, write the five fixed lines in
   `meta/project.md` and remove `work-log.md`, all in the same commit.

7. **Delivery records** follow
   [delivery-summary](../../shared/delivery-summary.md); `deliver` writes
   them. Repair structure only; fill an id only from the Task Run, never by
   guessing.

8. **Audit or repair** on request, or when the check shows errors you did
   not cause: follow [audit](references/audit.md).

9. **Close every write**, once per request, as "Closing a write" in
   [wiki-validator](../../shared/wiki-validator.md) says: index, one log
   line, the check until no secret and no error on touched paths or caused
   by this write is left, a silent commit of named paths, then a push only
   to the remote recorded in `cessy.backup`. A failed push never stops
   work. A write that touches only `meta/runs.md` needs no index and no log
   line.
   *Gate:* neither is left, and the commit succeeded. Without Python or
   Git, finish the write, skip what is missing, and tell the builder once
   that `setup` can fix it.

10. **Tell the builder** in one or two sentences what is now recorded
    under which page title, and any decision you need.
