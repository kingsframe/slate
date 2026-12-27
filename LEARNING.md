# Implementation notes

The supplied build plan inspired this independent implementation. We used no original plugin source.

| Decision | Evidence from tests |
| --- | --- |
| Keep the goal separate from the agent draft | A model response that includes a new target fails validation. |
| Verify historical approval against the owner, issue and plan revision | A question, a different author, a changed plan and a revocation all fail the gate. |
| Keep delivery and impact separate | A merged PR can coexist with an early sample, a missed target or an inconclusive result. |
| Save recovery data in GitHub | In a simulated repo, deleting local release state and restoring it from the receipt preserves the record. Repeating the post creates one result. |

## Native skill checks

In v0.1.0 both CLIs discovered the same seven commands in the source checkout and a second test repo. A preview kept the suggested index separate from the reported timeout. A planning trial stopped when evidence and targets were missing.

In v0.2.0 Codex discovers eight workflows. The [feature walkthrough](BUILD_PLAN.md#codex-feature-walkthrough) checks whether the assistant honors decisions across sessions. Offline tests cover Git exclusion, fresh reads and rejection of stale saves.

In v0.3.0 the Codex feature workflow checks whether a shared example is available, asks about potential data loss and carries open questions into revisions. The [planning walkthrough](BUILD_PLAN.md#planning-before-approval) covers these cases. Keep independent expectations in separate checks. A check that combines two behaviors can change IDs when only one behavior changes.

In v0.3.1 the [feedback walkthrough](BUILD_PLAN.md#from-feedback-to-a-first-try) checks how Slate gets from a rejected design to a trial. In two scripted Codex trials, Slate grouped independent decisions and presented a plan for approval after one answer. Preserving the original check alongside a smaller milestone kept the intended outcome visible. The assistant can still repeat a question or put confirmation in the same command block as inspection. Run one step at a time and decide when the work is complete.

## v0.4.0

The user chooses the stopping point. In disposable Codex trials, an investigation reproduced linked defects and returned one plan without edits. A direct build continued from a progress plan to a tested result with no procedural reply. A merge review requirement stayed at merge. A verification-only resume initially added a new test file. The revised workflow uses temporary probes for outstanding checks unless a failure requires repair.

The CLI validates optional tracking. Format 1 binds the version into the plan ID, permits an optional contact and keeps measurement fields together. Frozen v0.3.1 examples protect historical identities, approvals, revocations and receipts. Mocked GitHub checks cover release recovery and retry conflicts. The [live handoff test](BUILD_PLAN.md#live-handoff-test) and human usability remain separate checks.

## v0.5.0

A demo can be the entire assignment or one milestone in a larger build. In the [museum comparison](BUILD_PLAN.md#demo-or-working-experience), both versions finished the local flow and kept drafts hidden. In both full builds v0.4.0 waited until the end to announce readiness. In both v0.5.0 runs the assistant verified a first view, announced it and continued through publication and reopening without a reply.

An early version repeated preview commands after a progress question. The revised workflow keeps the early notice short and gives runnable instructions once. A background fix ended with seven passing tests and no rerun request. These were scripted Codex sessions with local test roles. They leave live access and human usability unverified.

The optional feature note now distinguishes the current assignment from the broader goal. Earlier Markdown still works. A fresh session can use surviving evidence to finish an interrupted build, and a stale save requires reconciliation.
