# Slate

Slate helps you turn a feature idea or bug report into a plan you can test. Describe what someone should be able to do and where Slate should stop. In Codex, you can also ask Slate to build the change and show what passed.

## Get started

**Planning in chat without a GitHub connection?** [Slate Feature Planner](planner/plugin/README.md) works from an idea, report or trial. Get the [OpenAI ZIP](https://github.com/kingsframe/slate/releases/download/planner-v0.7.0/slate-planner-openai-0.7.0.zip) or [Claude ZIP](https://github.com/kingsframe/slate/releases/download/planner-v0.7.0/slate-planner-claude-0.7.0.zip). Both are personal imports. The [MIT license](planner/plugin/LICENSE) covers the planner packages and documentation under `planner/` only. [Privacy](planner/plugin/PRIVACY.md) · [Support](planner/plugin/SUPPORT.md)

For the original Slate integrations, choose your host.

| Where you work | What you can do | Install |
| --- | --- | --- |
| Codex | Plan, build, test and revise a feature in your checkout | [Codex CLI](#install-in-codex) |
| ChatGPT web | Plan a feature, draft a report or review an issue with a teammate | [Download Slate Web 0.6.0](https://github.com/kingsframe/slate/releases/download/web-v0.6.0/slate-web-0.6.0.zip) · [Setup guide](web/README.md) |
| Claude Code | Investigate GitHub issues, plan fixes and verify changes | [Claude Code setup](PLUGINS.md#claude-code) |

### Install in Codex

For a first install, add the Kingsframe marketplace and install Slate from the release tag.

```sh
codex plugin marketplace add kingsframe/slate --ref v0.7.0
codex plugin add slate@kingsframe
```

Start a new Codex session in your project and try this prompt.

> `$slate:slate` Plan a pickup display that shows only ready orders. Compare reusing our order feed with a small new view. Leave the files unchanged.

Already using Slate? See [upgrade instructions](PLUGINS.md#switch-versions). The [offline demo](PLUGINS.md#try-the-offline-demo) uses Python 3.11+.

### Install in ChatGPT web

In **Plugins → Add ZIP file**, choose [slate-web-0.6.0.zip](https://github.com/kingsframe/slate/releases/download/web-v0.6.0/slate-web-0.6.0.zip). This package lists GitHub as a required app. Each person connects their own account. If an earlier ZIP failed with a missing `capabilities` field, download the corrected 0.6.0 file and retry.

For planning without a GitHub connection, or if ZIP import is unavailable, [use the Project instructions](web/README.md#use-project-instructions). Live repository actions depend on the tools available to each account.

> Slate Web, a canceled order still appears on the pickup screen until we refresh. Draft a bug report. Separate what we observed from possible causes and leave it in chat.

Everyone in a shared Project can see drafts. Use a private chat for feedback you want to think through first. [Try one exchange with a teammate](web/README.md#try-one-exchange).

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

### Verify the result in v0.7.0

> `$slate:slate` The send button says “delivered.” Check whether the intended reviewer can find the note and read my exact words. Investigate only.

Slate checks the original request against the result a person can see. It tries fresh wording, follows the action to the recipient and checks that an excluded person cannot see the note. If the same failure keeps coming back, Slate checks whether a workaround restored a rule the redesign was meant to remove.

Ask for a build to have Slate repair in-scope failures and retest. A revision keeps existing check IDs and reports which expectation failed or still needs evidence. When human judgment is needed, expect one self-contained trial with setup, roles and a visible result.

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
