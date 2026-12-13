# First pilot

The supplied build plan inspired this independent implementation. We used no original plugin source. The experiment covers one path through the lifecycle before building a general issue router.

| Decision | Evidence from tests |
| --- | --- |
| Keep the goal separate from the agent draft | A model response that includes a new target fails validation. |
| Bind approval to the owner, issue and plan revision | A question, a different author, a changed plan and a revocation all fail the gate. |
| Keep delivery and impact separate | A merged PR can coexist with an early sample, a missed target or an inconclusive result. |
| Save recovery data in GitHub | In a simulated repo, deleting local release state and restoring it from the receipt preserves the record. Repeating the post creates one result. |

## Native skill pilot

Both CLIs discovered the same seven commands in the source checkout and a second test repo. A preview kept the suggested index separate from the reported timeout. A planning trial stopped when evidence and targets were missing.

A fresh session can now recover a plan from GitHub and check the expected owner before editing code. A changed report or withdrawn approval blocks that handoff. The [live pilot](BUILD_PLAN.md) will test actual team use.
