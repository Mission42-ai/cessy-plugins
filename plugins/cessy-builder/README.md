# cessy-builder

A plugin for Claude and Codex that lets a business expert build and improve a
Cessy app together with an agent, in a closed loop: plan in business language,
deliver a validated change, review it with fresh eyes, release by risk, and
learn from what happened.

Skills: `setup`, `plan`, `deliver`, `review`, `wiki`, `steward`, `dream`.
Shared contracts that several skills load live in `shared/`. The reviewer
subagent for Claude is `agents/reviewer.md`.

The plugin holds the general workflow and is updated centrally. Each project
keeps its own routines and knowledge in its wiki under `docs/wiki/`; plugin
updates never overwrite them.

Install in Claude Code:

```text
/plugin install cessy-builder --marketplace Mission42-ai/cessy-plugins
```

Install in Codex:

```bash
codex plugin marketplace add Mission42-ai/cessy-plugins
codex plugin add cessy-builder@cessy-plugins
```

Other clients, prerequisites and status: see the marketplace README at
https://github.com/Mission42-ai/cessy-plugins#readme
