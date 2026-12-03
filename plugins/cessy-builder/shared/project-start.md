# Contract: starting a skill in a project

Every skill except `setup` starts this way, before any other work.

1. **Project.** Read `docs/wiki/meta/project.md`. Missing: offer the
   `setup` skill and stop.
2. **Kit version.** Compare its `kit_version` with [kit.json](kit.json):
   - Equal: continue.
   - Lower, not below `min_supported_kit_version`: continue; `steward`
     proposes the migration and `wiki` applies it once the builder agrees.
   - Below the minimum, or higher than the plugin's: the wiki must not be
     written (higher means the plugin is outdated: ask the builder to update
     it; below means the migration comes first). `review` continues, since
     it never writes the wiki. `steward` only reports, starts nothing and
     writes no run line. Every other skill tells the builder why in one plain
     sentence, writes nothing and stops.
3. **App check** ([design-mcp.md](design-mcp.md)), before any read that the
   work relies on:
   - Full connection: call `get_app` (no argument on an app-scoped
     connection); compare name and id with `app_name` and `app_id`.
   - Read-only connection, which has no `get_app`: compare `app_id` with the
     `appId` an app-scoped read returns, for example `data.appId` of
     `design__model__get_domain_model`. The name cannot be checked there.
   - Mismatch, or no answer: stop and tell the builder in plain words. Never
     write to an app that is not the project's app.
