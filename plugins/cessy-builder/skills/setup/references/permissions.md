# Permissions for the daily check-in

The morning run works alone, so everything it may need is allowed before
it first runs. The test run proves only the check-in's own reads and its run
line: it resumes and reviews nothing on a fresh project, so it never asks for
what a resumed change or a reviewer needs. Set the list below first.

## Where to set it

With the builder, in the client's per-tool settings for the Cessy
connection that can make changes (Claude: Settings, then Connectors, then
the Cessy connector's tool permissions; Codex: the connection's tool
approvals, and an automation setting that lets it edit this folder and use
the Cessy connection, not full access). If a screen looks different, find
the matching setting together. Go through the tools the connection shows,
one by one, by the groups below; never "allow all" for the whole connection.
Explain each group in its plain sentence, not by tool names.

A read-only connection has only reads: allow group 1 and stop there.

Where the client has no per-tool setting, allow these when the test run asks
and tell the builder that a later morning may wait once on such a request;
they allow it only when it is on this list, and you can tell them which
group it belongs to.

## Always allowed

1. **"Reading your Cessy app."** `design__reference__get`,
   `design__tool_contract__*`, `design__capabilities__*`,
   `design__resources__list`, `design__model__get_domain_model`,
   `design__operation__get`, `design__surface__get_api_endpoints`,
   `design__frontend_sdk__get`, `get_app`, `get_playbook`,
   `get_changeset`, `list_changesets`; the runtime reads `list_errors`,
   `get_error`, `query_projection_data`, `get_projection_rebuild_status`;
   and the other reads (names starting with `get_`, `list_`, `inspect_` or
   `query_`) of the model, pages, design system, errors, projections,
   roles and permissions. Not reads of credentials, API keys, members,
   invitations or connected accounts.
2. **"Noting progress on work records."** `design__task_run__*`.
3. **"Working and testing in a draft copy."** `design__workspace__*`,
   `design__change__*`, `design__testing__*`, `design__browser__*`,
   `design__page__*` except the two public-share tools,
   `design__page_design_system__*`.
4. **"Packaging a checked change."** `design__changeset__create`,
   `design__changeset__validate`, `design__changeset__review`,
   `design__changeset__preview_apply`.
5. **"Updating the board."** `execute_command`, only once a board is in
   use.
6. **"Reporting to the Cessy team."** `submit_feedback`, only when feedback
   is `allowed`.
7. **"Updating and saving the project notes."** Editing files in this
   project folder, and running `git` and the Python command from
   [prerequisites](prerequisites.md) in it.

## Always asking

- Making a change live or undoing a release: `design__changeset__promote`
  and `rollback_environment`. A run without the builder never makes
  anything live
  ([release-procedure](../../../shared/release-procedure.md)), so the
  morning run never needs them.
- Public sharing (`design__page__public_share_*`), deleting or disabling
  the app, credentials, members, invitations, API keys, agent permissions,
  connected accounts, and every tool not in the groups above.

Never recommend a mode that skips all approvals or gives access to the whole
computer.

## After the test run

Tell the builder that the test only showed the check-in itself works, and
that continuing paused work in the morning should not ask for anything. If a
morning run ever waits on an approval anyway, the builder allows it only
when it belongs to a group above; anything else stays on asking.
