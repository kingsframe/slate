# Slate

Take a feature idea through a working first version and a revision in Codex. Slate helps you decide how it should behave, shows the checks and waits for your approval before editing code.

## Try a local feature

[Install Slate v0.3.0](PLUGINS.md#codex-cli) or [upgrade from the Codex pilot](PLUGINS.md#switch-versions). Open a Git checkout with Python 3.11+.

> `$slate:slate` I want chapter timestamps to follow a trim from the start of a video. Help me decide what to do with titles inside the cut. Plan before editing.

1. Pick a behavior. For example, keep the cut titles for recovery. Check the proposed examples and approve the plan when ready.
2. Run the demo Slate gives you. Ask how an edge case works or what still needs checking.
3. Start a fresh session in the same checkout and try `$slate:slate Drop those cut titles instead.` Review what changes and approve the revision.

Slate keeps decisions and evidence in [one Git-ignored note](PRIVACY.md#local-feature-note). If Git needs a local exclude, Slate asks first. Without a saved note, keep working in the same chat. This is a supervised workflow. You control approval, commits and release.

## Work from a report

Codex and Claude Code both support the [GitHub workflow](GITHUB.md). A preview stays in chat. Filing and tracking issues require an authenticated GitHub CLI.

- **Codex** — `$slate:slate Month-end exports time out. Just add an index.`
- **Claude Code** — `/slate Month-end exports time out. Just add an index.`

Slate separates the symptom from the suggested fix, proposes a metric and names the first check. [Usage metrics](PRIVACY.md) default to off.

## Alternative project install

From the Slate checkout, target the root of a trusted Git repository.

```sh
python3 scripts/install.py /path/to/project --dry-run
python3 scripts/install.py /path/to/project
```

Add `--target codex` or `--target claude` for one assistant. The installer copies skills and a Python helper, refuses conflicts and never commits. Review the files before sharing. Open a fresh session.

## Commands

With the plugin, use the single Slate entry. With a project install, prefix the skill name with `$` in Codex or `/` in Claude Code.

| Skill | Purpose |
| --- | --- |
| slate-feature | Plan, build or resume a local feature in Codex |
| slate-new | Capture a report |
| slate-triage | Test claims against evidence |
| slate-plan | Draft a measurable change for approval |
| slate-work | Check issue approval and implement one change |
| slate-review | Compare a supplied measurement with the target |
| slate-loop | Find the next action for one issue |
| slate-list | Summarize outstanding work in a repo |

[Verification guide](BUILD_PLAN.md) · [Learning log](LEARNING.md)
