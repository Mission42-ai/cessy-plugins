# Steward summary

How steward tells the builder what happened. Load
[language-and-tone](../../../shared/language-and-tone.md) first.

## Summary template

In the builder's language, plain words, no ids, no tool names. Leave out
every empty part. In a scheduled run with all parts empty, send nothing.
Take each subagent's builder-facing text into its line; drop ids and tool
names.

```text
Daily check-in, <date>
Waiting for you: <decision needed, one line each>
I continued: <planned change>: <result in one sentence>
Live now: <planned change>: <what works now>. <is it live>. <the way back>. Screenshots: <where to see them>
Second check: <planned change>: <result in one sentence>
Checked, waiting to continue: <planned change>. To go on today, paste in a new conversation in this project folder: Continue the planned change "<title>".
Stuck: <planned change>: <cause>; continues when <condition>
Old draft copies: <name>, unchanged for <n> days. Continue or close it?
Due checks: <criterion>: met | not met, because <reason>
<one line per steward topic routine, as that routine asks>
Learned: <dream's sentence, including how to undo it>
Project notes: the plugin was updated; your project notes need a short update. Shall I do it?
I could not: <what and why>
```

"Live now" takes parts 1, 6 and 7 of the delivery summary
([delivery-summary](../../../shared/delivery-summary.md)) and where its
screenshots are. A sentence to paste is in the builder's language and
names the planned change by the title of its work item. When the last
completed run is more than one day old, start with "The last check-in was
on <date>." (the computer was probably off).

## Answering a listed decision

When the builder started steward in chat, hand over to `deliver` for that
item in this conversation, not in a subagent; it records the answer and
continues.

A conversation that began with the scheduled prompt forbids building or
making anything live there. Do not hand over: ask the builder, in plain
words, to paste `Continue the planned change "<title>".` in their language
into a new conversation in this project folder; `deliver` asks the open
question there.

## When the builder says the check-in did not run

The last line of `## Steward runs` in `meta/runs.md` tells when it last
ran. Explain that the scheduled task runs only on the computer where it was
set up, while the app is open and the computer on. If the task is missing,
offer `setup` to set it up again.
