# Implementation notes

The supplied build plan inspired this independent implementation. We used no original plugin source.

| Decision | Evidence from tests |
| --- | --- |
| Keep the goal separate from the agent draft | A model response that includes a new target fails validation. |
| Bind approval to the owner, issue and plan revision | A question, a different author, a changed plan and a revocation all fail the gate. |
| Keep delivery and impact separate | A merged PR can coexist with an early sample, a missed target or an inconclusive result. |
| Save recovery data in GitHub | In a simulated repo, deleting local release state and restoring it from the receipt preserves the record. Repeating the post creates one result. |

## Native skill checks

In v0.1.0 both CLIs discovered the same seven commands in the source checkout and a second test repo. A preview kept the suggested index separate from the reported timeout. A planning trial stopped when evidence and targets were missing.

In v0.2.0 Codex discovers eight workflows. The [feature walkthrough](BUILD_PLAN.md#codex-feature-walkthrough) checks whether the assistant honors decisions across sessions. Offline tests cover Git exclusion, fresh reads and rejection of stale saves.

In v0.3.0 the Codex feature workflow checks whether a shared example is available, asks about potential data loss and carries open questions into revisions. The [planning walkthrough](BUILD_PLAN.md#planning-before-approval) covers these cases. Keep independent expectations in separate checks. A check that combines two behaviors can change IDs when only one behavior changes.

In v0.3.1 the [feedback walkthrough](BUILD_PLAN.md#from-feedback-to-a-first-try) checks how Slate gets from a rejected design to a trial. In two scripted Codex trials, Slate grouped independent decisions and presented a plan for approval after one answer. Preserving the original check alongside a smaller milestone kept the intended outcome visible. The assistant can still repeat a question or put confirmation in the same command block as inspection. Run one step at a time and decide when the work is complete.

A fresh session can recover a plan from GitHub and check the expected owner before editing code. A changed report or withdrawn approval blocks that handoff. The [live handoff test](BUILD_PLAN.md#live-handoff-test) remains unverified.
