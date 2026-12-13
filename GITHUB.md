# Pilot one change

Use a sandbox repo you own. Run `gh auth status` there. Choose one operator account for posting and recovery. With the [plugin](PLUGINS.md), start with `$slate:slate` in Codex or `/slate` in Claude Code and describe the step. A project install exposes the individual skills below.

1. **Capture.** Ask `slate-new` to preview the report. Request filing when ready, or provide an existing issue URL.
2. **Investigate.** Ask `slate-triage` to test the claims. Record evidence on the issue so the next session can use it.
3. **Plan.** Give `slate-plan` the issue, review owner, metric, baseline and source, target and review period. Inspect its draft before asking it to publish the linked [PLAN] issue.
4. **Approve.** The named owner comments `/slate approve PLAN_ID` on the plan issue using the displayed ID. This is a GitHub comment. A later `/slate revoke` cancels it. Publish a fresh plan if the proposal changes.
5. **Resume.** In another session, ask `slate-loop` for the next step. Give `slate-work` the original issue, plan number and expected owner to implement the approved change. Review the diff and tests. A person handles merge and deployment.
6. **Review.** Provide `slate-review` the plan, PR, actual deployment time and evidence. Request a receipt on the original issue for recovery. Invoke it again after the window with a comparable observation and source. Ask to post the final result once, then record the next decision.

## Manual checks

Replace these example values. Substitute `python3 -IB "/absolute/path/to/installed/slate"` for `python3 .slate-tools` with the plugin, or `python3 -m slate` in the source checkout.

```sh
python3 .slate-tools check 'OWNER/REPO#42' --plan-issue 43 --owner LOGIN
python3 .slate-tools restore 'OWNER/REPO#42' --comment 123 --out .slate/42-v1/release.json
```

The first command verifies the report, plan and owner approval. The second uses your receipt's comment ID to recover a lost release file. Keep one writer per plan to avoid concurrent GitHub writes. A null measurement is inconclusive. The operator verifies deployment and attribution.
