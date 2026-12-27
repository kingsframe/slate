# Slate

Ask for an investigation to get an implementation plan. Ask for a fix to get the change, tests and a runnable trial. Slate follows the same workflow for individual developers and teams.

[Install Slate v0.4.0](PLUGINS.md#codex-cli) or [upgrade an existing installation](PLUGINS.md#switch-versions). You can also [try the offline demo](PLUGINS.md#try-the-offline-demo) with Python 3.11+.

## Choose where to stop

| Example request | Expected result |
| --- | --- |
| “Preview this report. Month-end exports time out. Just add an index.” | Chat only. See the symptom, suggested fix, unknowns, metric and first check. |
| “What happened on #42?” | Evidence and a recommendation, read-only. |
| “Investigate #42 and #44 together. Leave code alone.” | Reproduction, a combined plan, checks for each supported claim and missing evidence. |
| “Fix both, keep the current interface and show me how to try it.” | A progress plan followed by implementation, repair, verification and one trial. |
| “Fix #42. Show me first and wait.” | A walkthrough. Say “build that” when ready. |
| “Continue the fix and finish testing.” | Check the latest evidence and finish outstanding work. |

Invoke the plugin with `$slate:slate` in Codex or `/slate` in Claude Code. For the [GitHub workflow](GITHUB.md), Slate can work directly from existing issues. Filing, publishing, posting results, pushing, merging and deploying each need a request. Project review requirements still apply at the step they govern.

## Try a local feature in Codex

> `$slate:slate` Build a chapter editor that shifts timestamps after a start trim. Keep a chapter at the cut at zero. Save earlier titles separately for recovery.

Expect a short walkthrough before substantial design changes. Slate continues through testing. It asks when the answer changes the experience, risks data loss, affects who can see real material or substitutes a simulation for a live interaction. Independent work continues. Use “plan only” for a design discussion.

Tell Slate what worked, what differed or what is unclear. It can explain the current state, show a safe inspection step and carry unchanged checks into the next revision. A scripted test, a human trial and a measured outcome answer different questions.

An optional [Git-ignored note](PRIVACY.md#local-feature-note) supports resume in the same checkout. Changing Git's local excludes requires separate permission. Without safe storage Slate continues in chat. [Usage metrics](PRIVACY.md) default to off.

## Alternative project install

From the Slate checkout, target the root of a trusted Git repository.

```sh
python3 scripts/install.py /path/to/project --dry-run
python3 scripts/install.py /path/to/project
```

Add `--target codex` or `--target claude` for one assistant. The installer copies skills and a Python helper, refuses conflicts and never commits. Review the files before sharing. Open a fresh session.

## Commands

With a project install, prefix the skill name with `$` in Codex or `/` in Claude Code.

| Skill | Purpose |
| --- | --- |
| slate-feature | Plan, build, revise or resume locally in Codex |
| slate-new | Preview, file or link a report |
| slate-triage | Verify claims and plan supported fixes |
| slate-plan | Design a change and optionally publish the plan |
| slate-work | Investigate, fix, test and demonstrate linked issues |
| slate-review | Record a deployment or evaluate a supplied measurement |
| slate-loop | Check status or continue an assignment |
| slate-list | Summarize outstanding work in a repository |

[Verification guide](BUILD_PLAN.md) · [Learning log](LEARNING.md)
