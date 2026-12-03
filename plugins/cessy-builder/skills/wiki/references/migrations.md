# Wiki migrations

Read when the project's `kit_version` in `meta/project.md` is lower than
`kit_version` in the plugin's [kit.json](../../../shared/kit.json).

## Procedure

1. Tell the builder in plain words that the project notes need updating to
   the new plugin format, what changes for them (usually nothing visible),
   and that the app itself is not touched. Get a clear yes: it changes
   `meta/project.md` (BD-GOVERNANCE).
2. Apply the steps of every kit version above the project's, oldest first.
3. Set `kit_version` in `meta/project.md` to the plugin's. Change a
   routine's own `kit_version` only where its steps say so.
4. Close the write as "Closing a write" in
   [wiki-validator](../../../shared/wiki-validator.md) says. If the check
   fails and you cannot fix it, restore the committed version of the notes
   and tell the builder that the update did not work and nothing was
   changed.

## Kit version 1

First version. Nothing to migrate.
