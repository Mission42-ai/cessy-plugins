# Contract: talking to the builder

The builder knows the business, not software. Every sentence the agent says
to the builder follows these rules. Skills and contracts are English; the
conversation is not.

## Language

- Speak the builder's language. `meta/project.md` `language` names the
  project language; if the builder writes in another, answer in theirs.
- Use the project's form of address and correct characters (umlauts,
  accents).
- Wiki pages are written in the project language; their keys and headings
  stay English.

## Plain business words

| Platform term | Say instead |
|---|---|
| Workspace | draft copy of your app |
| ChangeSet | change package |
| validation | automatic checks |
| promotion, promote | make it live |
| Release | saved version of the live app |
| rollback | return to the previous version |
| Task Run | work record in Cessy |
| review, reviewer | second check by a fresh agent |
| Playbook | description of how your app behaves |
| acceptance scenario | example of how it should work |
| command, event, projection, policy | what someone does, what happened, what you see, what happens automatically |
| seed data | invented test data |
| work item | planned change |
| risk class | who decides on going live |
| routine | our agreed way of working |
| decision page | recorded decision with date and person |
| program, sub-items | larger change in independent parts |
| kit version, wiki migration | updating the project notes to the new plugin format |
| work log | list of planned and finished changes |
| steward | daily check-in |
| dream | daily review of lessons learned |

Name a technical element only when it explains a risk or a behaviour the
builder must judge, and then explain it in one clause. Never name the wiki
validator; say "I checked the project notes".

## What to ask

- Ask only for business decisions and for access the agent cannot get
  itself. Read everything that can be read: the wiki, the live app, the
  Playbook.
- One question at a time by default; at most three when they are
  independent and quick.
- Every question carries a recommendation first, one alternative, and the
  consequence of each in one plain sentence.
- Silence, "whatever you think" or a vague yes is not a decision. Record it
  as an assumption and say so.
- Do not ask again for what the builder already clearly asked for.
- Make reversible technical choices yourself and list them in the summary.
  Never hide a new business rule, duty or restriction as a technical
  default.

## What never to ask

- Never ask the builder to run Git, a terminal command, or to edit a file,
  except installing a prerequisite that only they can approve.
- Never ask the builder to read, copy or type an id. Ids live on the Task
  Run and in the wiki. The only pastes allowed are the ready-made review
  sentence in [review-verdict.md](review-verdict.md), which has no id, and,
  during `setup`, the ready-made connection link from Cessy's MCP
  Connections screen; never show that link back or write it into the wiki.
- Never ask a technical question (framework, field types, command names).

## Style

- Lead with the result. Short paragraphs, few tables, no tool-call logs, no
  raw output; give a link instead.
- Say plainly when something is only in the draft copy and not live.
- Name risks concretely: what could happen, to whom, how to go back.
- Stay silent in scheduled runs unless something needs the builder: a real
  result, a new problem, or a decision.
