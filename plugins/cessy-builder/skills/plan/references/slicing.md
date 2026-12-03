# Slicing, programs and spikes

How `plan` cuts a wish into items that can each be built, reviewed and made
live on their own, next to the live reference topic `scoping`.

## Slice by behaviour

One item is one observable behaviour with everything it needs. The model
change, the page and the tests for that behaviour belong in the same item.
Never cut by component.

Preferred cuts, in this order of preference:

1. One actor, one main goal: the most frequent case first.
2. The simple success path first, but keep the failure cases that matter in
   the same item.
3. Manual before automatic: a button a person presses before a rule that
   fires by itself.
4. One channel first (one form, one import, one message type).
5. One clear change of state first; further state changes later.
6. Normal data volumes first; rare imports and large volumes later.

Principles: the outcome counts, not the amount built. Simplify the existing
process before adding to it. Accept complexity only when a scenario needs
it. Nothing "for later" in the current scope: it goes to `Not in scope:` or
to a later item.

## Split signals

Consider splitting when an item has:

- several actors with different goals;
- several central actions (more than one `When` that stands on its own);
- results that are useful independently of each other;
- a migration, integration or automation without a shared first value;
- more than one new lifecycle;
- many scenarios without a shared starting state.

Two to five scenarios is typical. More than five is a signal to look for
independent results, not a hard limit.

## Size verdict

- **ready:** one coherent increment that can be verified on its own; goal,
  scope and scenarios are clear.
- **split:** two to five smaller items, each with its own value or risk
  gain, its own scenarios and a clear relation to the overall goal. If they
  can each go live alone, use a program.
- **spike first:** one concrete uncertainty prevents honest scenarios
  (below).
- **stop:** a duplicate exists, the result is already there, there is no
  value for users or risk, or the complexity is only speculative. Tell the
  builder plainly and write nothing.

## Programs

Use a program only for at least two parts that can each go live on their
own. Reuse an existing program item when the wish belongs to it.

- The program item holds `Intent:`, `Goal:`, `Not in scope:`, `Decisions:`,
  `Dependencies:` and `Sub-items:` in build order. It has no acceptance
  scenarios, risk class or Task Run of its own and is never built itself.
  Whoever finishes its last open sub-item moves it to `done`, or to
  `cancelled` when every sub-item was cancelled.
- Each sub-item is a full work item with `Program:`, its own scenarios and
  its own risk class.
- Order by real dependencies, then impact and urgency. Name the critical
  path: which spike or sub-item blocks which.
- Never bundle independent results into one item for a technical order.
- For a larger process change, note the desired effect, today's baseline (or
  that none exists) and when to re-check; a `Due check:` line can carry the
  re-check. Small fixes need none of this.

## Spikes

A spike answers one concrete question that blocks honest scenarios and that
neither reading the live app nor asking the builder can answer. "Look into
the technology" is not a spike. Write it as a work item:

- Title: the question ("Find out whether ...").
- `Goal:` the decision the answer enables, and the evidence required.
- `Not in scope:` making anything live.
- One scenario, whose `Then` is the builder's decision recorded with
  its evidence, not a built feature.
- The field `Spike: stops when <condition>`: the condition or date after
  which the spike stops even without a clear answer.

A spike is never released: `deliver` shows the evidence, the decision goes
on a decision page and the item is done with a link to it. Then come back
to `plan` to write the real item.

## Shaping a whole area

Only when the builder asks to plan a whole area, not for a single wish.

1. List the core business objects.
2. Check each object against the grid: create; view one and view a list;
   change or correct; deactivate, delete and reactivate; empty state; error
   case; state changes including the way back and abort; rules and
   calculations including recalculation; what comes in from outside; who
   uses the result outside; every piece of data has a place on a screen and
   every allowed action has a trigger; privacy, roles, retention and what
   deletion takes along; is there already a second way to do this?
3. Classify each cell: new item, uses something existing, already there, or
   deliberately left out.
4. Order foundations before what builds on them, the business objects before
   the screens, spikes before what depends on them.

Typical silent gaps: can be created but not corrected; deactivated but never
reactivated; empty and error states forgotten behind the success path; a
working rule whose data or actions no screen reaches; a value calculated but
never recalculated; personal data missing from roles or deletion; an
outgoing signal nobody receives.

The grid yields candidates, not items. Completeness means deliberate
coverage, not the largest number of items. Show the builder the candidates
and plan the first item they choose.
