# Acceptance scenarios

The scenario rules in [work-item.md](../../../shared/work-item.md) are
binding. This page adds how to make scenarios good.

## Shape

```text
S1 Cancelled booking frees the slot (chapter: Bookings; evidence: runtime)
  Given a confirmed booking for Friday at 10:00
  When the customer cancels the booking
  Then the Friday 10:00 slot can be booked again
  And the cancelled booking shows the status "cancelled"
```

Field labels and `Given`/`When`/`Then`/`And` stay English; the sentences are
in the project language. The `Given` states the starting state the reader
needs; nothing is hidden in it.

## Make every Then decidable

Replace vague words with what someone could check:

| Vague | Decidable |
|---|---|
| is displayed correctly | shows title, status and the person responsible |
| errors are handled | keeps the previous state and shows a message saying what failed |
| is fast | only a concrete limit the builder named and cares about |
| works for all users | names the roles that can and the role that cannot |

Business words only: no command names, screen addresses, tables or
technical selectors. One `When` corresponds to one thing a person or the
system does; the `Then` lines say what happened and what people now see.
Do not prescribe how deliver builds it.

## Choose scenarios by risk

Always the main success case first. Then, only where they matter: the
important failure, the empty start, the permission boundary, repetition or
two people at once, feedback while something is saved, recovery after an
interruption. When roles, permissions, login or tenant boundaries change,
the permission boundary has two scenarios: a person who may and one who may
not. Do not tick off every category mechanically. No scenario for anything
listed under `Not in scope:`.

High-value patterns that recur in business apps:

- The same message arrives twice or work restarts after an interruption:
  every business effect happens once.
- An older message arrives after a newer confirmed one: it does not
  overwrite it; a deliberate correction stays visible in the history.
- An identifier changes during the lifecycle: the old and the new one lead
  to the same case.
- A reference is ambiguous or missing: a clarification case appears; nothing
  is assigned to the wrong record.
- Two people take the same case at once: only one succeeds; the other sees
  the current state.
- Someone from another party searches, opens or exports: no foreign data
  appears.
- A batch has mixed results: each part stays traceable; the overall status
  does not claim completion.
- Received, accepted and effective dates stay separate where the business
  distinguishes them.

## Screens

When the item changes something people see, decide for each of these
whether it needs a scenario or a short reason under `Not in scope:`: small
and large screens, keyboard use, loading, empty, error, and an action that
is disabled or not permitted.

## Chapter

`chapter` names the Playbook chapter exactly as `get_playbook` shows it.
New behaviour names the chapter it joins, or proposes a new chapter name
followed by `(new)`. The Playbook is the generated description of the
model; the scenarios are the contract that review checks against evidence.

## Evidence type

Decide now how each scenario will be proven, so deliver and review agree.
All evidence is gathered in the draft copy (SR-WORKSPACE, SR-EVIDENCE in
[risk-and-release.md](../../../shared/risk-and-release.md)).

| Type | Use for |
|---|---|
| runtime | what someone does and what then happened: an action run in the draft copy and its effect |
| browser | what people see and do on a screen: the real screen operated and captured |
| test | rules and calculations with several examples: a repeatable automated test |
| data | the resulting records and views, read after the action |

Failure cases are provoked on purpose. Anything that reaches outside
(e-mail, other systems) is proven with a safe test or a recorded replay; a
real outside effect needs the builder's yes and raises the risk class.

## Checklist

The gate of step 6 passes when all hold:

- A clear actor or beneficiary and an observable result.
- One small, coherent increment, with `Not in scope:` preventing scope
  creep.
- Each scenario has exactly one central `When`, a stated `Given` and only
  decidable `Then` lines, in business words.
- The main success case comes first; the failure, empty, permission and
  repetition cases that matter are covered.
- Each scenario has a chapter and an evidence type.
- No scenario covers something out of scope.
- Dependencies and assumptions are visible.
- No open question would change the cut or a scenario. Open detail
  questions are fine; an unclear goal is not.
- No other item already covers this.
