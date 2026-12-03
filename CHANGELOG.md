# Changelog

All notable changes to the `cessy-builder` plugin. Versions follow SemVer;
see [docs/contracts.md](docs/contracts.md#versioning) for what each part
means and when a wiki migration is needed.

## 0.1.0 - unreleased

First version, not yet exercised in a pilot.

- Marketplace `cessy-plugins` for Claude and Codex with the plugin
  `cessy-builder`.
- Shared contracts: project start, Design MCP use, project wiki layout,
  wiki validator and closing a write, routines and routine changes, risk
  classes, release procedure, work item, where work lives, review verdict,
  delivery summary, interventions and upstream feedback, run state of
  steward and dream, the daily run, language and tone. `shared/kit.json`
  holds kit versions and rule IDs.
- Seven skills: `setup`, `plan`, `deliver`, `review`, `wiki`, `steward`,
  `dream`.
- Reviewer subagent for Claude (`agents/reviewer.md`).
- Repository checks (`scripts/check.py`) with built-in confidentiality
  patterns, `--require-denylist`, link anchors and quoted section names,
  and no copies of the fixed prompts. CI runs them and the wiki
  validator's unit tests on Python 3.9 and 3.x, and Claude Code's plugin
  validator.
- Wiki kit version 1. Wiki migration: none (first version).
