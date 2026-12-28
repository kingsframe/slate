# Slate

**Using ChatGPT in your browser?** [Download Slate Web 0.6.0 and set up a Project](web/README.md). The instructions below cover the native plugins.

Describe the result you want and where Slate should stop. Ask for an investigation to get a plan. Ask for a fix to get the tested change. During a larger build, Slate can tell you when a first step works and continue without a reply.

[Install Slate v0.6.0](PLUGINS.md#codex-cli), [try a local checkout](PLUGINS.md#check-a-checkout) or [try the offline demo](PLUGINS.md#try-the-offline-demo) with Python 3.11+.

## Choose where to stop

| Example request | Expected result |
| --- | --- |
| “Preview this report. Month-end exports time out. Just add an index.” | Chat only. See the symptom, suggested fix, unknowns, metric and first check. |
| “What happened on #42?” | What works, the main gap and a concrete next assignment if useful. No changes. |
| “Investigate #42 and #44 together. Leave code alone.” | Reproduction, a combined plan, checks for each supported claim and missing evidence. |
| “Fix both and keep the current interface.” | A progress plan, implementation, repair and evidence. No routine test rerun for you. |
| “Fix #42. Show me first and wait.” | A walkthrough. Say “build that” when ready. |
| “Continue the fix and finish testing.” | Check the latest evidence and finish outstanding work. |
| “Review how Slate handled this session.” | Assess the assistant's decisions against the evidence. Leave the example project and its conversations alone. |

Invoke the plugin with `$slate:slate` in Codex or `/slate` in Claude Code. For the [GitHub workflow](GITHUB.md), Slate can work directly from existing issues. Filing, publishing, posting results, pushing, merging and deploying each need a request. Project review requirements still apply at the step they govern.

## Try a local feature in Codex

Start with what someone should be able to do. For example, try the [pottery class brief](tests/fixtures/pottery/BRIEF.md).

> `$slate:slate` I want students to find their pots at pickup without exposing our class register. Help me decide what the shelf display should show. Summarize and wait.

> `$slate:slate` Plan the pickup display for another session to implement.

> `$slate:slate` Build and test a local pickup display. Tell me when I can try the first version.

Slate checks what the project already offers and asks about choices that change the result. Answer in your own words. “Use the pickup code” settles the choice in all three cases. With a wait, Slate stops after summarizing. With a planning request, you get the walkthrough, reuse decision, first experiment and checks together in chat. With a build, Slate acts on the answer and continues through verification.

### Demo or full build

The same [museum prototype](tests/fixtures/tours/README.md) can support two different assignments.

> `$slate:slate` Build me a local demo of the guide viewing one saved tour.

Slate verifies that the guide sees a published title and that a draft stays private. It gives one demonstration and stops with the editor unchanged.

> `$slate:slate` Build the first working editor-to-guide experience described in the brief. Let me know when there’s something I can try.

The first working view is a progress update. Slate continues through private preview, publishing and reopening the guide. You can ignore the invitation. Say “stop after the preview” to narrow the assignment, or “how is it going?” to get an update while work continues. Slate runs only during an active turn.

### Decisions and feedback

> `$slate:slate` Build a chapter editor that shifts timestamps after a start trim. Keep a chapter at the cut at zero. Save earlier titles separately for recovery.

Expect a short walkthrough before substantial design changes. Slate reuses settled decisions and asks when an open choice affects the experience, access or risk of data loss. Independent work continues.

If the kiosk display is unavailable, Slate keeps the requested flow, fixes what it can and reports exactly what ran. You might see “The guide command showed the new title after reopening. The kiosk window still needs a check on the venue computer.” A passing replay leaves the live check open.

If separate sign-ins are unavailable until tomorrow and you need a demo today, Slate asks which matters more. A shared profile switch can show navigation while leaving access protection unverified. If you already chose separate sign-ins, Slate keeps them and tests storage independently.

Ask “how do I try it?” for one walkthrough from a known starting point. Feedback is optional. If you're confused, Slate explains the state and gives a safe inspection step. A scripted test, a human trial and a measured outcome answer different questions.

An optional [Git-ignored note](PRIVACY.md#local-feature-note) supports resume in the same checkout. Changing Git's local excludes requires separate permission. Without safe storage Slate continues in chat. A fresh session may need you to restate the assignment. [Usage metrics](PRIVACY.md) default to off.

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
| slate-work | Investigate, fix and verify linked issues |
| slate-review | Record a deployment or evaluate a supplied measurement |
| slate-loop | Check status or continue an assignment |
| slate-list | Summarize outstanding work in a repository |

[Verification guide](BUILD_PLAN.md) · [Learning log](LEARNING.md)
