# Resume a Task Run

When started with a Task Run id (for example by the daily check-in), or
when intake finds an open Task Run for the item. Tool names and parameters
as in [loop.md](loop.md).

1. `design__task_run__get`. The item block is in the latest checkpoint
   starting `Work item <ID> revision <n>`. Re-read the item where work
   lives. A higher approved `Revision`: run the revision check
   ([SKILL.md](../SKILL.md), Throughout).
   A business change without the builder's yes goes back to plan.
2. `design__workspace__status`: if its own ChangeSet is the current
   Production Release, the change is live. Never promote again; go to
   [finish.md](finish.md), step 10.
3. Continue at the last phase backed by attached results; never a second
   Task Run or Workspace.
4. Find the delivery record by its `task_run:` key and continue it.
5. A review request without a verdict newer than it: start the reviewer if
   you can, otherwise stop as [loop.md](loop.md) step 7 says. A verdict
   newer than the latest request, approved or not: act on it from
   [loop.md](loop.md) step 7.4.
6. An open input request without an answer (release decision, third
   round):
   - Builder present in this conversation: put the question again in plain
     words (the change, the risk, the way back, or the third-round
     options). Record their answer with `design__task_run__answer_input`
     and continue: the third round at [loop.md](loop.md) step 7, a release
     decision at [finish.md](finish.md) step 9. A release decision binds
     the exact ChangeSet; re-run the gate before promoting.
   - No builder (a scheduled or resumed run): report that it waits for the
     builder and stop.
