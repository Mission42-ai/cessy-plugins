# Contracts index (for plugin developers)

The binding decisions are in program issue
[#1](https://github.com/Mission42-ai/cessy-plugins/issues/1); the layout and
contracts were defined in
[#2](https://github.com/Mission42-ai/cessy-plugins/issues/2). This page says
where each contract lives and why it is shaped the way it is. Per-skill
guidance is in [skill-briefs.md](skill-briefs.md).

## Where contracts live

Runtime contracts are in `plugins/cessy-builder/shared/`. Both Claude and
Codex install the whole plugin folder, so skills link them by relative path
(`../../shared/<file>.md`). Files outside the plugin folder (this `docs/`
folder, `scripts/`) are never installed and are for developers only.

| Contract | Holds | Main decision behind it |
|---|---|---|
| [project-start](../plugins/cessy-builder/shared/project-start.md) | the start of every skill: project file, kit-version outcomes, app check per connection | One gate, one wording, so skills do not diverge |
| [design-mcp](../plugins/cessy-builder/shared/design-mcp.md) | tool naming and discovery, read-only versus full, live reference topics, complete lists, always-on safety rules | Platform knowledge is read live; no workarounds in skills |
| [wiki-layout](../plugins/cessy-builder/shared/wiki-layout.md) | project wiki folders, page types, front matter, thin AGENTS.md, evidence classes, write rules, kit version definition | Two layers: the plugin is central, the project owns its wiki |
| [wiki-validator](../plugins/cessy-builder/shared/wiki-validator.md) | plugin root, validator CLI, closing a write (index, log line, check, commit of named paths, push), the check list for audits | Skills rely on one mechanical check of the wiki and one way to save it |
| [run-state](../plugins/cessy-builder/shared/run-state.md) | `meta/runs.md` keys, sections and line formats, what dream reads | Steward and dream run unattended and must continue where the last run stopped |
| [daily-run](../plugins/cessy-builder/shared/daily-run.md) | the one scheduled task and its exact prompt, same-day and overlap gates, how steward starts dream, resumes stalled work and starts reviewers, due checks, draft copies | One task per project; the prompt lives once, not in two skills |
| [routines](../plugins/cessy-builder/shared/routines.md) | which routine each skill reads, precedence, reading rules, which defaults belong to which rule | Routines override defaults; only a valid declaration loosens |
| [routine-changes](../plugins/cessy-builder/shared/routine-changes.md) | required format, tighten, settings, loosen, the mechanical loosening declaration, who changes routines | Loosening needs a decision page; dream never loosens |
| [risk-and-release](../plugins/cessy-builder/shared/risk-and-release.md) | risk classes, effective class, built-in list with rule IDs, pure tightening, what a declared loosening changes | Release by risk; the reviewer may raise, never lower |
| [release-procedure](../plugins/cessy-builder/shared/release-procedure.md) | the release gate (required for every promotion, builder decision, autonomous), procedure, live check, rollback | A builder "go" never replaces the required conditions |
| [work-item](../plugins/cessy-builder/shared/work-item.md) | fields and ID, programs and spikes, scenario rules, status across item, Task Run and record, handover to the Task Run | Work lives in Cessy; one item = one Task Run = one Workspace = one final ChangeSet |
| [where-work-lives](../plugins/cessy-builder/shared/where-work-lives.md) | board commands versus work log, finished-item lines, switching to a board | There is no native board; a project starts with the work log |
| [review-verdict](../plugins/cessy-builder/shared/review-verdict.md) | fixed reviewer prompt, how to start the reviewer per client and when running as a subagent, id-free fallback, verdict format, round counting | Review by a fresh-context subagent with a fixed minimal prompt |
| [delivery-summary](../plugins/cessy-builder/shared/delivery-summary.md) | plain-language summary, delivery record, how a delivery ends (release, stop, spike) | Every delivery ends in business language with screenshots and the way back |
| [interventions-and-feedback](../plugins/cessy-builder/shared/interventions-and-feedback.md) | recording corrections, the categories, sources and independence, consent and format of upstream reports | Learning signals live in Cessy; general observations go upstream via `submit_feedback` |
| [language-and-tone](../plugins/cessy-builder/shared/language-and-tone.md) | builder language, glossary, what to ask and never ask | The audience is a business expert, not a developer |
| [kit.json](../plugins/cessy-builder/shared/kit.json) | kit versions, rule IDs with `loosenable`, skills with topic routines, loosening phrases | Single machine-readable source for the wiki validator; `check.py` keeps it equal to the risk tables |

The reviewer subagent for Claude is
[agents/reviewer.md](../plugins/cessy-builder/agents/reviewer.md). Codex
plugins cannot ship agents, so on Codex `deliver` spawns a sub-agent without
the conversation history; see the review-verdict contract.

## Choices made where #1 left details open

- Two risk classes (`normal`, `builder-decides`); a missing class means
  builder-decides. Rule IDs (`BD-*`, `SR-*`) make routines and loosening
  declarations machine-checkable.
- Some safety rules can never be loosened: SR-WORKSPACE, SR-EVIDENCE,
  SR-WAYBACK, BD-GOVERNANCE.
- BD-GOVERNANCE covers routine changes "that are not a pure tightening", so
  `dream` may apply one pure tightening per run without asking (issue #1:
  "routines may tighten freely") but nothing else, not even a
  clarification. This narrowing awaits the owner's confirmation (below).
- A builder "go" on a BD change is a release decision bound to the
  ChangeSet, not a class change. A session instruction never waives an SR
  rule.
- The program criterion "a loosening without a linked decision page is
  rejected" means exactly declaration checks 1 and 2 in routine-changes.
  The validator cannot judge meaning, so loosening phrases elsewhere are
  notices, and the reading rules in routines make skills ignore and report
  any text outside a valid declaration that weakens a step, check or
  question.
- Routine templates live only in the plugin; `setup` writes a routine only
  for a real difference (issue #9 says setup writes the templates).
  `<skill>-<topic>.md` exists only for plan, deliver and steward.
- One daily scheduled task: steward, which then starts dream (issue #1
  assumed two tasks). Steward does not check for plugin updates.
- In cessy-board mode the board item is a Production command through
  `execute_command`, so plan needs the full connection there.
- Copying live records into a Workspace is allowed only with the builder's
  yes for that item (SR-WORKSPACE).
- `AGENTS.md` is a thin pointer and holds no workflow rules.
- The work item is carried into the Task Run as the first checkpoint, so the
  reviewer needs only the Task Run id.
- In work-log mode open items live in `work-log.md`; a finished item shrinks
  to one line and the delivery record keeps the full contract. No separate
  page per item.
- Verdicts are a fixed text block inside the review decision `summary`,
  because the platform decision has only `approved` or
  `changes_requested`.
- Routine headings and front-matter keys are English and fixed; content is
  in the project language.
- Run state for `steward` and `dream` lives in `meta/runs.md` with fixed
  line formats (run-state).

Settled after the skills were first written (contract gaps the authors
reported; the reading already implemented was kept where it fit #1):

- `setup` and `wiki` have no routine of their own.
- App errors and end-user feedback are steward routines from the `setup`
  tips, not built into `steward` (#1: tips, not built in).
- Programs and spikes have defined ends; spikes are the only items done
  without a release and have no delivery record.
- A project switches from the work log to a board only with no item in
  progress or in review; the work log is then removed.
- Every commit is pushed silently, but only to the backup remote `setup`
  created and recorded in the local Git setting `cessy.backup`; any other
  remote is never pushed to.
- `meta/runs.md` is never trimmed in kit version 1 and is exempt from the
  page size notice, like `index.md` and `log.md`.

Settled in the first contract review (reviewers' findings on the written
skills):

- Release gate in two parts: conditions every promotion needs (validation,
  an approved verdict or the round-three acceptance, the captured Release,
  a planned live check) and conditions that make it a builder decision. A
  builder "go" never replaces the first part. If the live promote contract
  requires human approval, the release is a builder decision (the live
  contract wins on platform behaviour).
- A valid SR-REVIEW or SR-VERIFY declaration never permits a release
  without the builder; it only lets the builder release without that step.
  Issue #1 defines autonomous release as "validated, reviewed".
- A resumed `deliver` runs as a subagent and cannot start a reviewer
  (Claude subagents cannot nest; Codex limits spawn depth). It stops after
  requesting review; steward, at top level, starts the reviewer and one
  continuation. Steward does not review; it only starts the reviewer.
- Defaults that protect the app or the builder's control map to a rule ID
  (routines table). Other defaults are settings a routine changes as a
  builder decision without a declaration. Plugin mechanics are not routine
  content.
- The read-only connection has no `get_app`; its app check compares only
  the id. Dream runs on either connection.
- Wiki commits stage named paths only; `docs/files/` is never committed;
  a secret finding blocks the commit.
- Upstream reports carry the platform's copy of the app design until a
  report without it exists (#1 platform prerequisite); `upstream_feedback`
  is `allowed` only after the builder agreed to exactly that.

Settled in the walkthrough review:

- One daily task per project, on one computer; the run state is local.
  Resume and review claims live in Cessy. A continuation after a review is
  a resume and fits the daily cap; a reviewed run not continued is stalled
  the next day. Default thresholds are 20 hours, below the daily interval.
- A write blocks only on errors on paths it touched or caused, and on any
  secret finding.
- Dream's limits are protected defaults (BD-GOVERNANCE), not settings; a
  routine may reorder steps but never move a guarded step past its point.

Awaiting the owner's confirmation (then recorded in #1, with the criteria
of #7 and #9 edited to match):

- Runtime errors: #7 lists them as a steward default, #1 lists the error
  watch as a `setup` tip. The contract follows #1 (only with a steward
  routine).
- `setup` writes a routine only for a real difference, not the templates
  (#9).
- One daily task, steward then dream, instead of two (#1).
- BD-GOVERNANCE narrowed so `dream` applies one pure tightening per run
  without asking (#1 lists every routine change as a builder decision).
- A run without the builder (the daily check-in and what it starts)
  never makes anything live; a reviewed normal change waits for the
  builder's word. #1 lets the agent release normal changes itself and
  does not name unattended runs. Chosen for 0.1.0 because nothing has
  run against a live app yet; the client permission for promotion stays
  on asking.

## Versioning

**Plugin version.** Strict SemVer, identical in
`plugins/cessy-builder/.claude-plugin/plugin.json` and
`.codex-plugin/plugin.json`, and present as a heading in `CHANGELOG.md`.
`scripts/check.py` enforces all three. Bump on every release, because Claude
pins installs to the version and Codex names its cache after it. Tag
releases as `cessy-builder--v<version>`.

- MAJOR: a kit version bump (wiki migration needed), or a contract change
  that breaks existing routines.
- MINOR: new behaviour or skill, backward-compatible contract additions.
- PATCH: wording and fixes with no contract change.

**Kit version.** An integer in `shared/kit.json` and in each project's
`meta/project.md`. It changes only when existing project wikis must be
migrated: a new required key, heading or folder, or a renamed or removed
one. Optional additions do not bump it. Each bump:

1. Raise `kit_version` in `shared/kit.json`; keep
   `min_supported_kit_version` at the previous value for at least one minor
   release.
2. Add a `Wiki migration` section to the CHANGELOG entry with exact steps.
3. Ship the migration steps in the `wiki` skill references.
4. `steward` detects the older wiki and proposes the migration; the builder
   decides (it changes `meta/project.md`, BD-GOVERNANCE).

## Checks

Run `python3 scripts/check.py`,
`python3 -m unittest discover -s scripts -p 'test_*.py'`, the validator's
tests,
`python3 -m unittest discover -s plugins/cessy-builder/skills/wiki/scripts -p 'test_*.py'`,
and `claude plugin validate . --strict`. Besides budgets, manifests and
links, `check.py` verifies link anchors and quoted section names
(`"Rounds" in [x](x.md)`), rejects copies of the fixed prompts outside
review-verdict and daily-run, and notes descriptions over 500 characters.
CI runs the Python checks on 3.9 and the current 3.x, and Claude Code's
plugin validator in a throwaway configuration.

Confidentiality: built-in patterns (UUIDs, Task Run ids, `tenantId=` or
`appId=` values, home-folder paths) always run. Customer and person names
need the denylist: point `CESSY_PLUGINS_DENYLIST` at a local file with one
term per line; it is never committed. `--require-denylist` makes a missing
denylist an error; CI (`.github/workflows/check.yml`) writes the list from
the repository secret `CESSY_PLUGINS_DENYLIST` and uses it on pushes and
same-repository pull requests. The secret must exist before the first
push.
