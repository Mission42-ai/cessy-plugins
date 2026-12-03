# Interview method

How `plan` finds out what the builder needs: every question comes with a
recommended answer, and questions are asked in rounds along the frontier of
still-open decisions.

## Read before you ask

Everything that can be read is read, not asked:

- the wiki: `meta/project.md`, routines, decisions, open questions, topics,
  existing items and delivery records;
- the live app: the model, the Playbook, pages, and read-only views of live
  data where they show how the business runs today;
- the live references named in the skill steps.

Never ask the builder for a fact you can establish this way. Read only what
the wish touches; a small wish does not need a full inventory.

## The minimum picture

Before cutting, know these six things. Ask for what you cannot read.

| What | A plain way to ask |
|---|---|
| Trigger | What starts this? What happens just before? |
| Actor | Who does it, and who benefits? |
| Business object | What is it about: an order, a booking, a request? |
| Bottleneck | What goes wrong or takes too long today? |
| Verifiable end | How would you see in the app that it works? |
| Manual case | Walk me through one typical case and one you handle by hand today. |

Worth asking when relevant: Who notices the improvement first? What is the
smallest result that would already help? What can safely come later? What
should visibly happen when something fails? Which states can the thing have,
which changes are not allowed, who may do what, and what should happen
automatically afterwards?

## Question format

Each question carries, in this order:

1. why it matters, in one clause;
2. your recommendation (usually the simplest option that meets the goal);
3. one viable alternative;
4. the consequence of each, in one plain sentence.

Example: "When a booking is cancelled, should the slot become free at once?
I recommend yes: others can book it immediately. Alternative: free it only
after someone confirms; nothing is released by mistake, but someone has to
check every day."

## Frontier rounds

- Start with the decisions that determine other decisions (who, what
  result, what is out).
- In each round ask only questions whose prerequisites are settled. Wait for
  the answer before asking anything that depends on it.
- One question at a time by default; at most three when they are
  independent and quick to answer.
- Challenge an uncertain claim with a concrete case, including evidence
  against your own recommendation.
- Settle each question once. Reopen it only when a premise changed, and say
  so before building on the change.
- Stop when the frontier is empty: no branch is left that would change the
  cut or a scenario, and you can predict how the builder would answer your
  next question.
- If two rounds do not make the picture clearer, step back and ask whether
  the wish should be framed differently.
- Do not ask the builder to confirm again what they already clearly asked
  for.

## Recording what you learned

Use the evidence classes of the wiki layout inside the item:

- **Decided:** a `Decisions:` line with date and person. Only an explicit
  answer counts.
- **Assumed:** an `Assumptions:` line saying what would confirm it.
  Silence, "whatever you think" or a vague yes is an assumption; tell the
  builder so.
- **Open:** an `Open questions:` line only when the answer changes neither
  the cut nor a scenario. Otherwise the item is not ready.
- **Observed:** a load-bearing fact from Cessy, written as
  `(observed: <tool or screen>, YYYY-MM-DD)` in the text where it matters.

Never introduce a duty, deadline, role, restriction or business rule as a
technical default. It is a business decision; ask.

## Do not ask

- Technical questions: framework, field types, command, event or view names.
- Every theoretical edge case; choose the ones that matter by risk.
- Ids, links, or anything only Cessy or the wiki holds.
- That the builder runs, opens or edits anything.
