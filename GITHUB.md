# Work from GitHub issues

Use `$slate:slate` in Codex or `/slate` in Claude Code. Give the original issue links or numbers and the outcome you want. Slate reads the reports, later comments and relevant source. A report or saved plan supplies evidence. The user assigns the work.

- **Investigate** to reproduce the claims and get one plan covering dependencies, evidence and distinct checks. Code and tests stay untouched.
- **Fix** to receive a brief progress plan, local changes and verification. No plan issue, contact, metric or approval comment is needed. A merge review rule applies at merge. A rule protecting edits applies before those edits. Independent work can continue.
- **Check status** for the verified result, main gap and a concrete next assignment if useful. A standalone status request or bare link stays read-only. “Build that” assigns just the unambiguous recommendation. A progress question during an active build leaves that build assigned.
- **Resume** an assigned change to continue from the first incomplete check. Slate compares the current checkout, issue changes, open objections and prior evidence. Verified milestones stay complete unless relevant evidence changes. If the earlier scope is missing, Slate asks for it before editing.
- **Publish** only when you want a shared record. An explicit request to file, publish or post covers that action only. For combined requests, Slate continues the remaining assigned steps.

A requested demo ends at the demonstration. During a larger fix, “tell me when I can try it” asks for an early update. Slate continues in the same turn through outstanding checks. It handles ordinary technical choices, asks before changing the experience or risking data and keeps live checks open when only a rehearsal is available. A technical fix can end with evidence alone. Ask “how do I try it?” for one walkthrough. Feedback is optional.

## Optional records

The commands below use the source checkout. Replace `python3 -m slate` with `python3 .slate-tools` for project copies or `python3 -IB "/absolute/path/to/installed/slate"` for plugins. Use a private unstaged directory per revision. Existing records are never overwritten. For GitHub reads and writes, use an authenticated GitHub CLI. Keep one writer per plan to avoid concurrent posts.

A local `project.json` needs `issue` in OWNER/REPO#N form and `report` with the exact title, a blank line and the original body. With `--github` Slate captures the current open issue. An optional `owner` is a contact login. Supply the four strings in [draft.json](examples/draft.json) with actual reproduction evidence and testable conditions.

```sh
python3 -m slate plan D/project.json --github --draft D/draft.json --out D/plan.json
```

For measured reporting, supply all five fields together as in [project.json](examples/project.json). Use comparable units, a numeric baseline with a source, a different numeric target and a window of 1–8760 hours. With partial inputs the CLI names missing fields and omits the measurement group. Keep the original inputs. Add the complete group in a fresh revision before tracking that target.

### Publish and check

Only `publish` creates or reuses a numbered plan issue. Replace all placeholders with your actual values.

```sh
python3 -m slate publish D/plan.json
python3 -m slate check 'OWNER/REPO#42' --plan-issue 43 --plan-id PLAN_ID
```

Check returns the verified ID and draft. The optional `--plan-id` pins a specific revision. Slate validates the repository, open original and plan issues, original text, title, rendered snapshot and complete comment counts. Explicit stop, hold, pause, reject and revoke commands prefixed with `/slate` block new-format verification. Review free-form objections and changed premises in both threads before acting. Validation grants no coding authority.

### Release, recover and observe

Verify that the merged PR implements the plan and check actual deployment evidence. A merge time cannot establish when shipping occurred. Replace TIME with a timestamp including timezone. Use `--record` only to post a recovery receipt on the original issue. Use your own receipt's comment ID for recovery.

```sh
python3 -m slate release D/plan.json --plan-issue 43 --pr 45 --at TIME --evidence URL --out D/release.json --record
python3 -m slate restore 'OWNER/REPO#42' --comment 123 --out D/restored.json
python3 -m slate observe D/restored.json D/sample.json
```

Release recording requires publication before merge, then deployment. For reporting, a closed issue can still be checked against its unchanged evidence. A plan without measurements can have a release record but no metric report. Use [sample.json](examples/sample.json) with the recorded plan ID, matching metric, observation time at or after the window and a source. Null is inconclusive. Future observations are rejected.

Even a result preview rechecks GitHub. Add `--post` only to publish the outcome. Repeated identical writes reuse the operator's existing record. Inspect any conflict. A target result alone cannot establish causality.

## Earlier records

New plans carry `format_version` 1 in their deterministic ID. Historical unversioned plans retain their exact body and ID. Use `check` with the independently known `--owner LOGIN` for historical approval verification. A later owner revocation invalidates that approval. Historical release receipts keep their original approval link. Slate no longer supports Centaur. It refuses to restore, observe or publish a release with a Centaur run ID, so review those from a v0.7.0 source checkout. You can investigate the original report for a fresh assignment without adopting an older authorization. Honor any actual stop. Keep separate revision paths when switching clients.
