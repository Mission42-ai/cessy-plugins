# Quality bar for a dream change

Dream changes at most one page per run, and only by adding. A weak rule
makes every later run slower; a wrong one teaches the agents a false
belief. When in doubt, change nothing and keep the pattern for later.

## Pure tightening test

A routine change is applied only when every answer is yes:

- It adds one step, check, question or risk item.
- It removes, weakens or rewords nothing that is already there.
- It does not change the meaning of another rule, a decision page or a
  `## Loosened rules` declaration.
- It needs no technical detail: no command, tool or field names, no
  detour around platform behaviour.

Any no makes it a proposal for the builder.

## The four parts of a rule

Write one bullet, at most three sentences, in the project language:

- **Trigger:** when it applies ("when a change adds or alters a list").
- **Scope:** which step of which skill it changes.
- **Counter-case:** when it does not apply, so it does not spread.
- **Check:** what a reviewer or the next dream run can observe to see it
  was followed.

Prefer a rule the reviewer can check, in `routines/review.md`, over a
reminder the builder must remember.

## Where it goes

- An added step or question: `## Our steps` of `routines/<skill>.md`,
  naming the default step it extends.
- An added check: `## Stricter rules`; it may start with the bracketed ID
  of the rule it tightens (`[SR-EVIDENCE]`).
- A new risk item: `## Stricter rules` as `- [PX-<slug>] <item>`, never in
  `meta/project.md`.
- Topic files `<skill>-<topic>.md` only for plan, deliver and steward, and
  only when one exists for that topic.
- If the routine file does not exist, create it in the required format of
  the routine-changes contract: the five headings in order, `None.` in
  empty sections, `skill`, `kit_version` of the project, `status: active`.
- Set `updated:` to today and add one line at the top of `## History`
  (newest first, replacing `None.`), in the form
  `- YYYY-MM-DD dream run: <what changed>`. Name rules there without
  brackets (SR-EVIDENCE, not `[SR-EVIDENCE]`); a bracketed ID in History is
  a validator error.

```text
- 2026-12-05 dream run: added an empty-list screenshot to SR-EVIDENCE after 2 occurrences of missing empty-list examples.
```

## Wiki fact

- Only a business rule of the app's domain: what the app must do, show,
  calculate or allow for its users. A decided statement about who decides,
  what is checked, when to ask or how agents work is never a wiki fact,
  even when a person said it twice. It is a proposal to the builder, which
  the wiki skill records as a routine change or a declared loosening.
- Only a rule a person decided: link the decision page, or cite the dated
  answer or correction it comes from, with
  `(decided: YYYY-MM-DD, <person or role>)`.
- If people decided differently, never pick one: create or extend a
  question page marked `(open)`.
- One home per fact: extend the owning page; create a topic page only when
  the creation gate in the wiki-layout contract allows it.

## Next check

Name an observable signal that later runs can find in the sources:

- good: "the next two items that change a list carry an empty-list
  example";
- good: "no new review finding about missing empty-list examples within
  30 days";
- bad: "works better", "fewer mistakes".

## Examples

Good, added to `## Stricter rules` of the review routine:

```text
- [SR-EVIDENCE] When a change adds or alters a list, open it once with no
  entries and attach the screenshot. Not needed when the list is
  unchanged. Check: the verdict cites the empty-list screenshot.
```

Not applied:

- "Be more careful with examples." No trigger, no check.
- "Text-only changes need no screenshot." A loosening.
- "Reword step 3 of our plan routine." A rewording; propose it.
- "Always use a particular tool for imports." A technical detour; report
  platform friction instead.
- The builder twice answers a release question with "text changes need no
  go from me". Not a wiki fact and not a tightening: it would loosen a
  rule. Propose it to the builder; only a declared loosening through the
  wiki skill can make it hold.

Good wiki fact, after two input requests answered the same way:

```text
- Orders above the credit limit are held for the sales lead (decided: 2026-12-04, sales lead).
```
