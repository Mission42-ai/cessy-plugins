# Tips to offer during setup

Two habits many projects want in their daily check-in. They are not built
into the plugin: these two steward routine topic files are the only way the
daily check-in reports app errors or end-user feedback. Without them it says
nothing about either. Tell the builder this plainly when you offer them.

Offer each in one or two plain sentences with your recommendation; write the
routine only on a clear yes. Write it as
[routine-changes](../../../shared/routine-changes.md) says, from the `wiki`
skill's template
([error watch](../../wiki/references/routines/steward-error-watch.md),
[feedback triage](../../wiki/references/routines/steward-feedback-triage.md)),
every placeholder filled, text in the project language, headings in English.

## Error watch: `routines/steward-error-watch.md`

**Offer:** "Each morning I can look at new errors your live app reported and
list them for you as possible changes, with how often they happened.
Recommended once real people use the app."

**What the routine says** (under `## Our steps`):
- Read new error groups since the last check-in with the runtime error reads
  of the Design MCP (see the `error-handling` reference topic).
- List each new or clearly growing group once, in business words: where it
  happens, since when, how often, who is affected.
- Propose a planned change for a group only when it affects real work; the
  builder decides whether it is planned.
- Never acknowledge, resolve or hide errors and never create suppression
  rules, unless a later builder decision allows it.

Useful questions before writing it: from what level an error is worth
mentioning (every new one, or only repeated ones), and whether quiet days
should say "no new errors" or stay silent (default: silent).

## End-user feedback triage: `routines/steward-feedback-triage.md`

**Offer:** "If the people using your app send feedback, I can sort new
feedback each morning: what is a mistake in the app, what is a wish, what
needs your answer. Recommended when you collect feedback somewhere I can
read."

Ask first where feedback arrives. Only a source the agent can read without
the builder copying anything qualifies: a feedback area modelled in the app,
or a folder in this project (for example `docs/files/feedback/`). Another
inbox or tool needs its own connection; if there is none, do not write the
routine and say why.

**What the routine says** (under `## Our steps`):
- Where feedback arrives and how to recognise what is new since the last
  check-in.
- Sort each new piece into: something does not work as agreed, a wish for
  something new, a question to the builder, or nothing to do.
- Group pieces that describe the same thing; count them.
- Show the builder at most a short list; propose a planned change only for a
  group the builder confirms. Never answer end users and never change data
  on their behalf.
- Never copy personal details of end users into the project notes; describe
  the pattern instead.

## Other differences

When the builder says the project works differently from the defaults,
write it into the routine of the skill it concerns, as
[routine-changes](../../../shared/routine-changes.md) says:

- Asking more often or adding checks is always allowed, for example "always
  ask me before anything goes live" as a stricter rule in
  `routines/release.md`.
- A setting such as the check-in's waiting time, a cap or the order of
  steps goes into `## Our steps` with a `## History` line, as the builder's
  decision. A guarded step never moves past the point it guards, and
  dream's limits are not settings.
- Anything that skips or weakens a step, check or question is a loosening:
  explain that it needs a recorded decision with date and person, that some
  safety rules can never be loosened, and leave it to the `wiki` skill.

Never write a routine "just in case".
