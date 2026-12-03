# Reviewer checklist

What to check per verdict category. Categories are those of
[interventions-and-feedback.md](../../../shared/interventions-and-feedback.md).
Severity follows [review-verdict.md](../../../shared/review-verdict.md):
**blocking** when a scenario is not met or not evidenced, a safety rule is
broken, or the change does something the item does not ask for;
**should-fix** for a real quality problem that breaks no scenario; **note**
otherwise. Cite your evidence inline in each line.

You read nothing from Production, the board included: the latest
`Work item` block on the Task Run is the item.

## Evidence and scenario coverage

- Every `S<n>` of the latest work item block appears exactly once under
  `Scenarios:`.
- `met` only with runtime or browser evidence you opened or re-ran yourself:
  a test run with assertions, a projection read, an execution trace, or your
  own interaction in the preview. A green validation, a dry run, reading
  configuration or source, and the implementer's statement are not
  evidence (SR-EVIDENCE).
- Untested is never met. Use `blocked` only when you could not check it
  (platform failure, missing access) and say why.
- Evidence must belong to the reviewed state. A test run or screenshot made
  before the last change to the artifacts it covers is stale: re-run it or
  mark the scenario not met.
- Failure, empty, permission and repetition cases named in a scenario were
  actually triggered, not inferred.
- The ChangeSet statement lists each scenario as `S<n> <short name>`. A
  criterion marked satisfied without evidence: blocking `[evidence]`.

## Scenario drift

- Compare the scenario wording with earlier blocks on the Task Run and with
  the ChangeSet criteria. A scenario weakened, reinterpreted or dropped
  without a new revision: blocking `[scenario-drift]`.
- The block carries an `Approved:` line. Missing: blocking
  `[scenario-drift]`.
- An accepted deviation never makes a scenario met. If the builder narrowed
  the item, it needs a new revision ([work-item.md](../../../shared/work-item.md)).
- When `work_lives_in` is `wiki-work-log`, the item in
  `docs/wiki/work-log.md` has the same revision as the block. A mismatch:
  blocking `[scenario-drift]`.

## Change, validation and scope

- A passing validation exists, is bound to exactly this ChangeSet, and no
  Workspace change came after it. Otherwise blocking `[evidence]`.
- The ChangeSet holds the Workspace diff as a whole; no artifact is
  unexplained, no needed dependency missing.
- Anything the item does not ask for, or anything under `Not in scope`:
  blocking `[scope]`.

## Model quality

- New behaviour extends existing concepts instead of building a parallel
  copy; names fit the business words of the Playbook.
- No speculative fields "for later"; automatic reactions are real reactions
  to something that happened.
- Each scenario's `chapter` matches where the behaviour now lives in the
  Playbook.
- A new business rule, duty or restriction hidden as a technical default:
  blocking `[scope]`. Other problems: should-fix `[model-quality]`.

## Data safety

- Test data is invented. Live records copied into the Workspace need the
  builder's yes in the item's `Decisions` (SR-WORKSPACE); without it:
  blocking `[data-safety]`.
- Suites ran with external calls blocked, mocked or replayed; none recorded
  or live, and no cassette changed.
- No secret values in the Task Run, the ChangeSet statement or test specs.
- When stored facts, fields or events change: evidence shows records in the
  old shape still work, and the previous version still works with data the
  new one writes. Missing: blocking `[data-safety]`.

## Access

- When roles, permissions, login or tenant boundaries change: first read
  `design__reference__get` topic `permissions` if not read in this session.
  Then check both identities yourself, or open evidence that does: an
  attempt by an identity without the right is refused, and the same action
  by an identity with it is allowed. Reads with full design rights prove
  nothing. Missing: blocking `[access]`.
- Access loosened to make a check pass: blocking `[access]`.

## Way back

- Returning to the previous version undoes the change: no irreversible data
  change and no external effect on activation. If not, raise the class
  (BD-DATA or BD-EXTERNAL) and add a `[way-back]` finding stating what
  could not be undone.

## Language

- Visible text is in the project language, with correct characters and the
  form of address from `meta/project.md` `## Language and tone`. Problems:
  should-fix `[language]`.

## Risk class

Compute it against [risk-and-release.md](../../../shared/risk-and-release.md):

1. Start from the item's `Risk class`; missing or unclear means
   builder-decides.
2. Check the diff and the evidence against every built-in `BD-*` row, every
   `[PX-*]` item in `meta/project.md` `## Extra risk items`, and every
   bracketed ID under `## Stricter rules` of any routine.
3. Skip a `BD-*` row only for changes within the stated scope of a valid
   loosening under `## Loosened rules` of any routine, valid as
   "Declaring a loosening" in
   [routine-changes.md](../../../shared/routine-changes.md) says: the rule is
   loosenable with decision, and the linked decision page exists with
   `type: Decision`, `status: active`, `decided_on`, `decided_by` and
   `loosens` equal to the bullet's ID. Never skip a row marked never, a
   `[PX-*]` item or a stricter rule. An invalid loosening counts as absent;
   add a `note [risk-class]`.
4. Any hit makes it builder-decides; list the rule IDs and a one-line
   reason.
5. Write `confirmed <class>` when nothing raises it. Never lower it, even
   when the item's class looks too strict or a loosening now covers it.

## Platform friction

When Cessy blocks a correct check, behaves unexpectedly, or a tool contract
is unclear, add `note [platform-friction] <what happened, paraphrased, no
ids>`. Do not build a detour; mark the affected scenario `blocked`.
