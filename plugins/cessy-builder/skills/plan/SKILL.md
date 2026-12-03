---
name: plan
description: Turn a business wish for the project's Cessy app into an approved planned change, with examples of how it should work and who decides on going live. Use when the builder describes something the app should do, change or fix, asks to plan, shape, scope or split a change, or a wish is too vague to build (for example 'die App soll ...', 'ich hätte gern, dass die App ...', 'plane das', 'neue Anforderung'). Writes only the planned change and never changes the app; building is the deliver skill.
---

# Plan a change

Turn the builder's wish into one approved work item (for the builder: a
"planned change") that `deliver` can build and `review` can judge. You are
done when the approved item is written where the project's work lives and
reads back unchanged, or when the builder stops, the wish already exists, or
nothing should be built. Plan never starts or writes to a Task Run, never
opens a draft copy or change package and never changes the app. Its only
write to Cessy is the board item in cessy-board mode.

Talk as [language-and-tone](../../shared/language-and-tone.md) says, from
the first sentence: the builder's language, plain business words, no ids,
never the raw field block. Plan only with the builder present; in an
unattended run, list the wish as proposed work and stop.

Read `docs/wiki/routines/plan.md` and `docs/wiki/routines/plan-*.md` if
present; they take precedence over these defaults, as
[routines](../../shared/routines.md) defines.

## Steps

1. **Context.** Start as [project-start](../../shared/project-start.md)
   says, with [design-mcp](../../shared/design-mcp.md) loaded. In
   cessy-board mode on a read-only connection, tell the builder now that
   the change can be shaped but not saved. Read the wiki index and the
   existing items, wherever
   [where-work-lives](../../shared/where-work-lives.md) puts them. Open only
   the decisions, open questions, topics and parts of the live model
   (`design__model__get_domain_model`) and Playbook (`get_playbook`) that
   the wish touches. Read the `design__reference__get` topics
   `modeling-interview` and `scoping` once per session.
   *Gate:* you can say what exists today. An overlapping item is extended
   with a new revision, never duplicated.

2. **Intent.** Say your hypothesis in one sentence: when (trigger), (actor)
   wants (outcome), so that (why). Capture trigger, actor, business object,
   today's bottleneck, the verifiable end, and one case handled by hand
   today. Method: [interview](references/interview.md).
   *Gate:* the builder confirmed or corrected the sentence.

3. **What exists.** Check which feature, page or outside system already
   covers part of the wish, and which one is the source of truth for each
   record and status. A second mechanism next to an existing one is a stop
   signal: tell the builder.

4. **Cut.** Choose the smallest releasable slice and a verdict: ready,
   split, spike first or stop ([slicing](references/slicing.md)). Use a
   program with sub-items only for at least two parts that can each go live
   on their own. Never split one behaviour into model, page and test items.
   *Gate:* each item has one central behaviour and its own value.

5. **Interview.** Ask only real business decisions: one at a time (at most
   three when independent and quick), each with your recommendation first,
   one alternative and the consequence of each
   ([interview](references/interview.md)). Whatever the wiki or the live app
   answers, read instead of asking. Make reversible technical choices
   yourself.
   *Gate:* no open question would change the cut or a scenario; everything
   unconfirmed is recorded as an assumption.

6. **Scenarios.** Write the acceptance scenarios by the rules in
   [work-item](../../shared/work-item.md) and
   [scenarios](references/scenarios.md), each with its Playbook chapter and
   evidence type. Read the `playbook` topic before proposing a new chapter.
   *Gate:* the checklist at the end of the scenarios reference passes.

7. **Risk class.** Use the classes and the built-in list in
   [risk-and-release](../../shared/risk-and-release.md). Add
   `## Extra risk items` from `meta/project.md` and the rule bullets under
   `## Stricter rules` and `## Loosened rules` of every routine file, read
   as [routines](../../shared/routines.md) says (a loosening counts only
   when validly declared). Read the `permissions` topic when roles, login,
   visibility or tenant boundaries are involved. Set the class with a
   one-line reason and the rule IDs it touches; when unsure,
   builder-decides. Testing with copies of live records needs the builder's
   yes as a decision line; the default is invented data.
   *Gate:* the class is set and not below the list.

8. **Approval.** Show the short view in plain words: the result, why, what
   changes for whom, the examples, what is left out, who decides on going
   live and why, the assumptions, and where it waits in the queue. Ask for
   an explicit yes. Silence or a vague yes is not approval.
   *Gate:* explicit yes. Record `Approved:` with the date and the builder's
   name. Status `ready`, or `backlog` when the builder wants it later or the
   cut still waits on an answer; a backlog item needs only the fields
   [writing](references/writing.md) lists.

9. **Write and read back.** Follow [writing](references/writing.md) for the
   place `work_lives_in` names. cessy-board needs the full connection; on a
   read-only one, keep the approved item in the chat and write nothing.
   *Gate:* the item read back equals the approved item.

10. **Hand over.** Tell the builder in one or two sentences what is planned
    and where it waits. If they already asked to build it, continue with the
    deliver skill without asking again.

## Changes and corrections

- A business change to an approved item raises `Revision`, keeps the
  scenario numbers and needs a new yes. Never weaken or reinterpret a
  scenario silently. If the item is already being built, say that the build
  continues with the new revision.
- When the builder's answer differs from your recommendation, or they
  correct or rewrite your plan, mark the matching `Decisions:` line (add
  one if needed) with `(correction: <category>, YYYY-MM-DD, <person>)`, a
  category of
  [interventions-and-feedback](../../shared/interventions-and-feedback.md).
  In cessy-board mode also add a line with skill `plan` to
  `## Corrections without a Task Run` in `meta/runs.md`
  ([run-state](../../shared/run-state.md)), because `dream` reads only the
  wiki; close it as [writing](references/writing.md) says.
- A decision or business rule that later changes must also respect gets its
  own decision page through the wiki skill once the item is written.
