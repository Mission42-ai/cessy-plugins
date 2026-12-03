# cessy-plugins

A plugin marketplace for Claude and Codex. It holds one plugin,
**cessy-builder**: a closed loop for building and improving apps on
[Cessy](https://cessy.ai) together with an agent.

## Who it is for

People who know their business but not software, and who build a Cessy app
together with an agent in Claude (desktop app or Claude Code) or Codex. The
agent speaks the builder's language and plain business words. The builder
never needs Git, GitHub or technical vocabulary.

## The loop

1. **Plan.** The builder describes an outcome. `plan` reads the project wiki
   and the live app first, asks only real business decisions, and writes a
   work item with examples of how it should work (acceptance scenarios) and
   a risk class.
2. **Deliver.** `deliver` builds one work item in its own draft copy of the
   app (a Cessy Workspace) with a work record in Cessy (a Task Run), until
   the change package is checked and the evidence is attached.
3. **Review.** A fresh reviewer agent, started with a fixed minimal prompt,
   judges the result and records its verdict in Cessy. After three rounds
   without agreement the builder decides.
4. **Release by risk.** Normal, reversible changes are made live by the
   agent, after saving the current live version as the way back. Anything on
   the risk list (data, access, external effects, money, public sharing,
   breaking changes, governance) waits for the builder.
5. **Summary.** Every delivery ends with a plain-language summary and
   screenshots.
6. **Steward.** A daily run keeps work moving according to the project's own
   steward routine. It continues paused work and starts the second check,
   but never makes anything live while the builder is away.
7. **Dream.** The project learns from recurring corrections: at most one
   routine is tightened per run, and general observations go to the Cessy
   team.

Skills: `setup` (once), `plan`, `deliver`, `review`, `wiki`, `steward`,
`dream`.

## Status: first version, not yet exercised in a pilot

Version 0.1.0 is a first version. The marketplace, manifests, shared
contracts and all seven skills are written, pass the repository checks and
install in Claude and Codex, but **no part of the loop has been exercised in
a pilot app yet**. This section will say plainly which parts have been
exercised and where.

| Part | State |
|---|---|
| Marketplace and manifests (Claude, Codex) | written, checked locally |
| Shared contracts (`plugins/cessy-builder/shared/`) | written, not yet exercised |
| Skills (setup, plan, deliver, review, wiki, steward, dream) | written, checked locally, not yet exercised |
| Full loop in a pilot app | not yet done |

## Prerequisites

- A Cessy app and its **Cessy Design MCP** connection in your client (in
  Cessy: Designer, Overview, MCP Connections). Building, reviewing and
  releasing need the full connection. The read-only one suffices only for
  planning with the wiki work log and for the daily check-in's report and
  review of lessons learned;
  planning onto a board modelled in your app writes to the live app and
  needs the full connection.
- **Git** and **Python 3** on the computer. `setup` checks both and guides
  the installation (on macOS one system dialog).
- A client with access to your project folder and a shell: Claude Code, the
  Code tab of the Claude desktop app, Cowork with a project folder, or Codex.
  The plain chat surface cannot run the loop; `setup` stops there and says
  so.

## Install

### Claude desktop app

Customize, Plugins, Add, Add marketplace: enter `Mission42-ai/cessy-plugins`,
then select **cessy-builder** and add it. Use it in the Code tab or in
Cowork with your project folder; both support the reviewer agent. Where no
reviewer agent can start, the review asks you to paste one prepared
sentence into a new conversation.

### Claude Code

```bash
claude plugin marketplace add Mission42-ai/cessy-plugins
claude plugin install cessy-builder@cessy-plugins
```

Without a GitHub SSH key, set `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1` first.

### Codex

```bash
codex plugin marketplace add Mission42-ai/cessy-plugins
codex plugin add cessy-builder@cessy-plugins
```

In the Codex app, install it from the Plugins directory after adding the
marketplace.

Then open your project folder and say, for example, "Set up this folder as my
Cessy project."

### From a local checkout (developers)

```bash
claude plugin validate .
claude plugin marketplace add ./ && claude plugin install cessy-builder@cessy-plugins
codex plugin marketplace add ./ && codex plugin add cessy-builder@cessy-plugins
```

A Claude marketplace added from a local path loads the plugin in place;
Codex copies it, so run `codex plugin add` again after each edit.

## How updates arrive

The plugin is maintained centrally; every release raises the version.

- **Claude desktop app:** Check for updates, or turn on Sync automatically
  for the marketplace.
- **Claude Code:** auto-update is off by default for third-party
  marketplaces. Turn it on under `/plugin`, Marketplaces, or run
  `claude plugin marketplace update cessy-plugins` and
  `claude plugin update cessy-builder@cessy-plugins`, then restart.
- **Codex:** `codex plugin marketplace upgrade cessy-plugins` and
  `codex plugin add cessy-builder@cessy-plugins`, then restart.

`steward` notices when the project wiki needs a migration after an update
and proposes it; nothing in your project is changed silently.

## What the plugin owns and what your project owns

| The plugin owns | Your project owns |
|---|---|
| The skills and their general workflow | Its wiki under `docs/wiki/` |
| The shared contracts and safety rules | Its routines in `docs/wiki/routines/`, which take precedence over the skill defaults |
| Updates, versioning, the release notes | Its identity and settings in `docs/wiki/meta/project.md` |
| | Its work items, on a board modelled in its own Cessy app or in the wiki work log |

Projects never edit plugin skills. A routine may tighten any rule freely;
loosening a built-in rule needs a recorded decision with date and person,
and some safety rules can never be loosened.

## Repository layout

```text
.claude-plugin/marketplace.json     Claude marketplace (Codex reads it too)
.agents/plugins/marketplace.json    Codex marketplace
plugins/cessy-builder/              the plugin
  .claude-plugin/plugin.json        Claude manifest
  .codex-plugin/plugin.json         Codex manifest
  agents/reviewer.md                Claude reviewer subagent
  shared/                           contracts loaded by several skills
  skills/<skill>/SKILL.md           the skills
docs/                               developer documentation
scripts/check.py                    repository checks
.github/workflows/check.yml         CI for the checks
```

## Contributing and feedback

- Developer documentation: [docs/contracts.md](docs/contracts.md) and
  [docs/skill-briefs.md](docs/skill-briefs.md).
- Run the checks before a change (Python 3.9 or newer):
  - `python3 scripts/check.py`
  - `python3 -m unittest discover -s scripts -p 'test_*.py'`
  - `python3 -m unittest discover -s plugins/cessy-builder/skills/wiki/scripts -p 'test_*.py'`
  - `claude plugin validate . --strict` and
    `claude plugin validate plugins/cessy-builder --strict`
- Never name a customer, project, person, tenant or app id in this
  repository. `check.py` always rejects ids and home-folder paths; set
  `CESSY_PLUGINS_DENYLIST` to a local list of names so it scans for them too
  (`--require-denylist` makes that mandatory, as in CI). CI fails closed
  until the repository secret `CESSY_PLUGINS_DENYLIST` holds those terms.
- Using the plugin in a project: observations about the plugin reach us
  through the `dream` skill via Cessy feedback. Issues and pull requests in
  this repository are welcome too.

## License

MIT, see [LICENSE](LICENSE).
