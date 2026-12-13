# First pilot

The supplied build plan inspired this independent implementation. We used no original plugin source. The experiment covers one path through the lifecycle before building a general issue router.

| Decision | Evidence from tests |
| --- | --- |
| Keep the goal separate from the agent draft | A model response that includes a new target fails validation. |
| Bind approval to the owner, issue and plan revision | A question, a different author, a changed plan and a revocation all fail the gate. |
| Keep delivery and impact separate | A merged PR can coexist with an early sample, a missed target or an inconclusive result. |
| Save recovery data in GitHub | In a simulated repo, deleting local release state and restoring it from the receipt preserves the record. Repeating the post creates one result. |

## Still to prove

Run the live Centaur smoke test, then use a disposable GitHub repo. Confirm that a real team changes a decision because of the result.

Defer automatic triage, sub-issue routing, worker delegation, independent deployment verification and direct analytics collection until the first pilot identifies the bottleneck.
