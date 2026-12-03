# Skill briefs (for skill authors)

Developer-facing. One brief per skill of `cessy-builder`. Read
[contracts.md](contracts.md) and program issue
[#1](https://github.com/Mission42-ai/cessy-plugins/issues/1) first.

## Rules for every skill

- File: `plugins/cessy-builder/skills/<name>/SKILL.md`, folder name = `name`.
- Front matter: `name` and `description` only (`license` and `metadata` are
  also accepted by `scripts/check.py`). Description at most 1,024
  characters, no angle brackets; aim for 300 to 500 characters. It must say
  when to use the skill, so the model picks it over built-ins such as
  Codex's own `plan` or `review` helpers.
- Claude-only keys (`context`, `agent`, `disable-model-invocation`,
  `allowed-tools`, ...) are not used: Codex ignores them silently, so
  behaviour would differ per client.
- The word budget counts the words of the SKILL.md body (everything after
  the front matter). `scripts/check.py` holds the authoritative table and
  also checks that the budgets below match it.
- Shared contracts are linked by relative path from SKILL.md:
  `../../shared/<file>.md`. Skill-own detail goes to
  `references/<file>.md` and is linked the same way. Both clients install
  the whole plugin folder, so these paths resolve. Never link outside
  `plugins/cessy-builder/`.
- Scripts and `.claude-plugin/plugin.json` are found from the plugin root
  as defined in `shared/wiki-validator.md`; never rely on
  `${CLAUDE_PLUGIN_ROOT}` in a skill, because Codex does not set it.
- The SKILL.md says which contract to load at which step ("before
  releasing, read `../../shared/release-procedure.md`"), not "read all
  contracts first". The first step of every skill except `setup` is
  "start as `../../shared/project-start.md` says" plus one skill-specific
  outcome.
- Every skill with a routine reads it as in `shared/routines.md`; the
  SKILL.md states only "read `docs/wiki/routines/<skill>.md` if present; it
  takes precedence over these defaults". `setup` and `wiki` have no routine
  of their own; they read all routines and never overwrite one.
- A text that two skills need (a prompt, a template) lives once: prompts in
  `shared/`, page and routine templates in the `wiki` references. Other
  skills link it, never copy it.
- Tool names: canonical `design__...` names or the flat names listed in
  `shared/design-mcp.md`. No connector prefix, no workaround for platform
  defects, no customer, project or person names.
- Optional Codex UI metadata: `skills/<name>/agents/openai.yaml`
  (`interface.display_name`, `short_description` 25 to 64 characters,
  `default_prompt` mentioning `$<name>`). Keep
  `policy.allow_implicit_invocation` true for `review`, because the reviewer
  is started by a plain-text prompt.

## setup

- **Purpose:** make a folder a ready Cessy project in one conversation.
- **Trigger description draft:** Set up a folder as a Cessy project for the
  cessy-builder loop, once per project. Use when the builder wants to start
  building or improving a Cessy app with an agent, wants to connect this
  folder to a Cessy app, or when docs/wiki/meta/project.md is missing.
  Checks Git and Python 3, verifies the Cessy connection and the app,
  creates the project wiki and AGENTS.md, chooses where work lives, and
  installs the daily steward run.
- **Inputs:** the project folder; the builder's answers; the Design MCP
  connection.
- **Steps outline:** stop with a plain explanation on a surface without
  access to the project folder and a shell (supported: Claude Code, the
  desktop Code tab, Cowork with a folder, Codex); check Git and Python 3 and
  guide installation (on macOS one system dialog for the command line
  tools); initialise Git silently and set a repo-local `user.name` (the
  builder's name) and a placeholder `user.email` without asking; offer an
  optional GitHub backup; verify the Design MCP connection, full versus
  read-only, and the app with `get_app`; write `meta/project.md` (identity,
  language, `timezone`, `kit_version` from `shared/kit.json`),
  `meta/runs.md`, `index.md`, `log.md`, a thin `AGENTS.md` and a `CLAUDE.md`
  pointing to it (wiki-layout); ask how the project differs from the
  defaults and write a routine only for a real difference (no empty
  templates); recommend modelling a board process in the app (as a normal
  plan/deliver item), otherwise create `work-log.md`; offer the tips
  end-user feedback triage and error watch, recorded as
  `routines/steward-*.md`; ask about `upstream_feedback` and say that a
  model snapshot is attached; ask the builder to turn on plugin
  auto-update; install the one daily task (run-state: steward, then dream;
  Claude scheduled task or Codex automation, early morning local time,
  self-contained prompt); run that prompt once with the builder present and
  approve the needed tool permissions persistently, in plain words; run the
  validator; summary.
- **Contracts loaded:** design-mcp (app check as in project-start),
  wiki-layout, wiki-validator (closing a write), routines, routine-changes
  (writing a routine), run-state, daily-run (scheduled task and its exact
  prompt), where-work-lives, interventions-and-feedback (consent part),
  language-and-tone.
- **Word budget:** 700
- **References instead of SKILL.md:** install guides for Git and Python per
  OS; the board blueprint (concepts, statuses, commands, views, claim by
  revision-checked move, a short item key, the fixed `## Where our work
  lives` lines); the daily task prompt and its permissions for each client;
  AGENTS.md template. Page and routine templates live in the `wiki`
  references; the daily prompt lives in `shared/daily-run.md`.

## plan

- **Purpose:** from an outcome in business words to an approved work item.
- **Trigger description draft:** Turn a business wish for a Cessy app into
  an approved work item with acceptance scenarios and a risk class. Use when
  the builder describes something the app should do, change or fix, asks to
  plan, shape or scope a change, or when a request is too vague to build.
  Researches the wiki and the live app first, asks only real business
  decisions with a recommendation, and writes the item to the project's
  board or work log. Never opens a draft copy or changes the app.
- **Inputs:** the builder's wish; wiki (project, `routines/plan.md`,
  decisions, questions, existing items); live model and Playbook. Read-only
  is enough in wiki-work-log mode; cessy-board mode needs the full
  connection, because writing the item is a Production command
  (work-item).
- **Steps outline:** read context and existing items, check for duplicates;
  state the intent hypothesis in one sentence; capture trigger, actor,
  business object, bottleneck, verifiable end, and one case handled by hand
  today; check what already exists; cut the smallest releasable slice
  (ready, split, spike first, stop); interview: one question at a time with
  a recommendation, only real decisions; write scenarios with chapter and
  evidence type; set the risk class with reason; program only for
  independently releasable parts; show the short view, get an explicit yes;
  write the item and read it back; mark corrections with the
  `(correction: ...)` marker.
- **Contracts loaded:** project-start, design-mcp, work-item,
  where-work-lives, risk-and-release, language-and-tone, routines,
  interventions-and-feedback (corrections and categories),
  wiki-validator (closing a write).
- **Word budget:** 900
- **References instead of SKILL.md:** slicing patterns and split signals;
  scenario quality checklist and high-value scenario patterns; completeness
  grid for shaping a whole area; spike format. Describe the interview
  method (recommended answer per question, frontier rounds) without naming
  its authors or linking personal accounts.

## deliver

- **Purpose:** one approved work item from start to verified result.
- **Trigger description draft:** Build one approved work item in a Cessy
  app from start to verified result. Use when the builder asks to build,
  implement, continue or finish a planned change, or when steward resumes
  stalled work. Works in its own draft copy and Task Run, tests with
  invented data, collects screenshots, creates and validates one change
  package, starts an independent review, releases by risk with the way back
  captured, verifies live, and ends with a plain-language summary.
- **Inputs:** one approved work item (or a Task Run id to resume);
  `routines/deliver.md`, `routines/release.md`, `routines/review.md` (what
  the reviewer checks), rule bullets of all routines; full Design MCP
  connection.
- **Steps outline:** intake gate (item approved, unambiguous; otherwise back
  to plan); resume an existing Task Run instead of starting a second one;
  start the Task Run and Workspace from published, hand over the work item
  block, create the delivery record; explore current state; evidence plan
  per scenario; edit with typed Workspace tools and hash checks, checkpoint
  after meaningful edits; seeds and runtime tests with explicit
  `workspaceId`; browser evidence and screenshots for UI changes; validate,
  create exactly one ChangeSet with `agentStatement`, validate it; attach
  evidence, request review (summary starts with the round line), start the
  reviewer with the fixed prompt; fix blocking findings, three-round rule;
  write the effective risk class; release by risk; verify live; summary and
  delivery record; then complete the Task Run; record corrections and send
  platform friction, including the reviewer's `platform-friction` notes.
- **Contracts loaded:** project-start, design-mcp, work-item,
  where-work-lives, review-verdict, risk-and-release, release-procedure
  (release gate onwards), delivery-summary, interventions-and-feedback,
  language-and-tone, routines, wiki-validator (closing a write).
- **Word budget:** 700
- **Shape:** the SKILL.md keeps the gates as numbered must-do lines (intake,
  evidence before review, release gate, summary before completion) and links
  a required `references/loop.md` that holds the per-step tool sequence.
- **References instead of SKILL.md:** `loop.md`; evidence gate before review; proof
  type per behaviour; browser QA flow and UI quality dimensions; seed data
  rules; base drift and rebase handling; failure and recovery rules (read
  before retry, lost promotion, partial seed runs).

## review

- **Purpose:** an independent verdict on one Task Run.
- **Trigger description draft:** Independently review one Cessy Task Run and
  record a verdict. Use only when started with the fixed review prompt that
  names a Task Run and a routine path (by the deliver skill in a fresh
  subagent), or with the id-free sentence asking to review the change
  waiting for review in this project. Checks every acceptance scenario
  against evidence it gathers itself, may raise but never lower the risk
  class, and never changes the app.
- **Inputs:** exactly the Task Run id and the routine path from the fixed
  prompt, or the id-free fallback sentence (then find the one Task Run with
  `reviewStatus` `requested`, else stop); full Design MCP connection (needed
  to record the decision and to click through the preview).
- **Steps outline:** derive the project root from the routine path; read
  `meta/project.md` and run the `get_app` check; read the routine if
  present; take the round from the request summary; read the Task Run with
  checkpoints and linked results; find the work item block and its
  revision; read ChangeSet, validation, Workspace diff; check every
  scenario against evidence it opens or re-runs (drive the Workspace
  preview where UI changed); check model quality, data safety, access,
  way back; compute the risk class; put platform friction into a
  `note [platform-friction]` finding; record the verdict in the fixed
  format; return the verdict text.
- **Contracts loaded:** project-start, design-mcp, review-verdict,
  work-item, risk-and-release, routines, interventions-and-feedback
  (categories), language-and-tone (only the line for the builder).
- **Word budget:** 500
- **References instead of SKILL.md:** reviewer checklist per category;
  UI review steps.

## wiki

- **Purpose:** keep the project wiki correct, small and valid.
- **Trigger description draft:** Keep the Cessy project wiki in docs/wiki
  correct and small. Use when the builder wants to record or look up a
  decision, open question, business rule or routine, change how the project
  works, audit or repair the wiki, or migrate it after a plugin update.
  Writes in the project language, marks evidence, never mirrors live app
  state, regenerates the index, logs the change, runs the wiki validator
  and saves silently.
- **Inputs:** the request; the wiki; for routine changes the builder's
  decision.
- **Steps outline:** locate the canonical home via the index; reconcile
  (confirm, extend, contradict, supersede, open a question, or drop); apply
  the creation gate; write with evidence markers; routine changes with
  History line, loosening only with a decision page; regenerate index, one
  log line; run the validator; commit silently.
- **Contracts loaded:** project-start, wiki-layout, wiki-validator,
  routines, routine-changes, risk-and-release (rule IDs), delivery-summary
  (record format), run-state, language-and-tone.
- **Word budget:** 700
- **References instead of SKILL.md:** page templates per type; routine
  templates per skill with `{{...}}` placeholders; migration steps per kit
  version. The validator (standard-library Python 3) lives at
  `skills/wiki/scripts/wiki_check.py` with one test per check; its CLI,
  exit codes and checks are fixed in `shared/wiki-validator.md`; it reads
  `shared/kit.json` for kit versions, rule IDs, topic-file skills and
  loosening phrases.

## steward

- **Purpose:** the daily entry point that keeps work moving.
- **Trigger description draft:** Daily check-in for a Cessy project that
  keeps work moving. Use when the scheduled daily run starts, or when the
  builder asks what is waiting, stalled or new. Follows the project's
  steward routine: resumes stalled work within a cap, lists what waits for
  the builder and stale draft copies, checks due checks of work items,
  proposes wiki migrations after plugin updates, then starts dream. Never
  builds, reviews or releases itself. App errors and end-user feedback
  only when a steward routine asks for them (setup tips, #1).
- **Inputs:** `meta/project.md`, `meta/runs.md`, `routines/steward*.md`;
  Task Runs, Workspaces. Read-only suffices for listing, reporting and
  starting dream; resuming and starting reviewers need the full
  connection.
- **Steps outline:** write `steward_started_at`; read routine and run
  state; if already run today, only report changes and start nothing;
  reconcile open Task Runs by id and map them to items by the first token
  of `goal`; classify waiting / stalled / blocked / failed; resume stalled
  work within the cap (default 1) with the fixed resume prompt after the
  claim checkpoint; start reviewers for work waiting for review, then one
  continuation per Task Run (daily-run); list stale Workspaces (close one only on the
  builder's word); follow steward topic routines; check `Due check:` lines
  due today (tick only with evidence); compare kit versions and propose
  migrations; record the run in `meta/runs.md`, including "could not
  finish"; one short summary or silence; start `dream` in a fresh context.
- **Contracts loaded:** project-start, design-mcp, run-state, daily-run,
  review-verdict (starting a reviewer), wiki-validator (closing a write),
  work-item, where-work-lives, routines, language-and-tone.
- **Word budget:** 500
- **References instead of SKILL.md:** default thresholds (stalled after N
  hours, stale after N days); summary template.

## dream

- **Purpose:** the project learns; the plugin learns from all projects.
- **Trigger description draft:** Let a Cessy project learn from its own
  history. Use after the daily steward run, or when the builder asks what
  the project should learn from recent work. Reads review decisions, builder
  corrections and new decisions since the last run, finds patterns with at
  least two independent occurrences, tightens at most one routine or wiki
  page, never loosens a safety rule, and reports general observations about
  the plugin upstream without customer data.
- **Inputs:** `meta/runs.md` (cursor, patterns seen once, upstream reports,
  corrections without a Task Run); the exact read in run-state ("What dream
  reads"); local chat logs only as a cross-check where readable.
- **Steps outline:** read state; exit if a run completed today; collect
  occurrences by category with provenance; drop repeats of one chain;
  match with patterns seen once; for a pattern with at least two
  occurrences choose the ladder: nothing (already covered) > wiki fact >
  pure routine tightening > upstream report (a clarification is only a
  proposal to the builder); apply at most one local change with a "next
  check"; run the validator, revert on failure; send upstream reports in
  the fixed format; advance the cursor only as run-state allows; record the
  run; tell the builder only about a real change.
- **Contracts loaded:** project-start, routines, routine-changes,
  run-state, daily-run (gates), interventions-and-feedback (categories,
  sources, upstream reports), wiki-layout, wiki-validator,
  risk-and-release (pure tightening, never loosen), language-and-tone.
- **Word budget:** 800
- **References instead of SKILL.md:** provenance and independence rules
  with examples; rule quality bar (trigger, scope, counter-case, check);
  examples of run lines (format in run-state); reading local Claude and
  Codex logs read-only.
