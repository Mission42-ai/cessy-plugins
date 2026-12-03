# Auditing and repairing the project notes

Use when the builder asks to check, tidy or repair the notes, or when the
check reports errors you did not cause. The goal is a wiki that is small,
correct about its own dates and decisions, and passes the check. History is
never deleted to make it pass.

## 1. Run the check and sort the findings

Run `check` ("Checks (for audits)" in
[wiki-validator](../../../shared/wiki-validator.md)). Sort every finding into:

- **Mechanical**: the right content is certain. Fix it yourself.
- **Needs a fact**: the content is missing but can be read. Read it.
- **Needs the builder**: only a person can supply it. Ask, one question
  at a time, with a recommendation.

## 2. Mechanical fixes

- Index out of date: regenerate it.
- Log line without a link, too long, or out of order: shorten or reorder;
  keep what it says.
- Empty routine or project section: write `None.`
- A date in another format whose day is unambiguous: rewrite as
  `YYYY-MM-DD`.
- A link to a page that was renamed: point it to the new name.
- A front matter link written as a Markdown link: keep only the relative
  path.
- A system file the computer put there (`.DS_Store`, `Thumbs.db`,
  `desktop.ini`): delete it.
- A finished item still written as a block in the work log: shrink it to
  its one line in
  [where-work-lives](../../../shared/where-work-lives.md) when its delivery
  record, decision page (spike) or finished sub-items (program) exist.

## 3. Facts to read, never guess

- A delivery record missing a release, ChangeSet or Workspace id: read the
  Task Run and the ChangeSet named on it. Fill only what you can read;
  otherwise leave the key empty, keep `in-progress` and add an `(open)`
  marker.
- An `(observed: ...)` marker without a date or tool: re-observe in the
  live app and write a new dated marker, or mark the statement `(assumed)`.
- A page that states what is live, what is in progress or how many errors
  exist: remove the state. Keep only decisions, rules and dated
  observations.
- A board or work-log finding: compare `meta/project.md` with the live
  board as [where-work-lives](../../../shared/where-work-lives.md) says. A
  half-done switch to the board (open items not yet on it, or `work-log.md`
  still there) is finished only as its "Switching to a board" says.

## 4. Questions for the builder

- A decision without `decided_by` or `decided_on`: ask who decided and when.
  If nobody decided, turn it into a question page.
- A loosening that fails the check: skills already ignore it. Ask whether
  to keep it (then record the decision page and the declaration) or remove
  it. Explain the concrete risk first.
- A phrase that reads like a loosening outside `## Loosened rules`, on any
  page or in the project's `AGENTS.md` or `CLAUDE.md`: skills ignore it.
  Reword it as a neutral step, or, if the builder wants it, treat it as
  above. `AGENTS.md` and `CLAUDE.md` go back to the setup template only
  with the builder's yes; workflow rules move into a routine.
- Any other file or folder that is not a page (hidden ones included):
  everything in the notes folder is saved with them. Say what it is and,
  with the builder's yes, move it outside the notes, for example to
  `docs/files/`, or delete it.
- Text above a routine's first section: ask where it belongs. A rule
  named there is handled like a loosening that fails the check.
- Two pages that contradict each other: show both statements and ask which
  holds; supersede or correct, and keep one home for the fact.
- Open questions older than 30 days, pages past `review_by`: ask whether
  they still matter; close, re-date or keep.

- A `secret` finding, in any file of the notes or in `AGENTS.md` or
  `CLAUDE.md`: remove the value at once, tell the builder in plain words
  that it should be changed where it came from, and commit nothing before
  it is gone.

## 5. Size

A page over 1,500 words is split by business topic or compressed: drop
text that changes no future decision, merge near-duplicate pages, replace
adjectives with dates and states. Keep evidence markers. Never trim
`meta/runs.md`: its lines are the run memory.

## 6. Finish

Close the write as "Closing a write" in
[wiki-validator](../../../shared/wiki-validator.md) says. Tell the builder in a few lines what you
tidied and what needs their decision. Do not list mechanical fixes one by
one.
