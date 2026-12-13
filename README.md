# Slate

Turn a customer report into a change you can measure. Slate runs inside **Codex** or **Claude Code** using your existing model. GitHub keeps the evidence between sessions.

## Try Slate

[Install the plugin](PLUGINS.md) once in your assistant, then paste a report. The first response stays in chat and needs no GitHub login.

**Codex** — `$slate:slate Month-end exports time out. Just add an index.`

**Claude Code** — `/slate Month-end exports time out. Just add an index.`

Slate separates the symptom from the suggested fix, proposes a metric and names the first check. [Usage metrics](PRIVACY.md) are off by default.

## Alternative project install

From the Slate checkout, target the root of a trusted Git repository. Use Python 3.11+ and an authenticated GitHub CLI for the full workflow.

```sh
python3 scripts/install.py /path/to/project --dry-run
python3 scripts/install.py /path/to/project
```

Add `--target codex` or `--target claude` for just one assistant. Start a new session in that project. The installer copies skills and a Python helper into the repo. It refuses conflicts and never commits changes. Review the files before sharing. Keep working data in the ignored `.slate/` folder.

## Commands

With the plugin, describe the action or give an issue URL to resume. With a project install, prefix the skill name with `$` in Codex or `/` in Claude Code.

| Skill | Purpose |
| --- | --- |
| slate-new | Capture the report |
| slate-triage | Test claims against evidence |
| slate-plan | Draft a measurable change for approval |
| slate-work | Check approval and implement one change |
| slate-review | Compare a supplied measurement with the target |
| slate-loop | Find the next action for one project |
| slate-list | Summarize outstanding work in a repo |

The assistant runs when invoked. People approve plans and own release decisions. No separate model server or background service is required.

[Verification guide](BUILD_PLAN.md) · [GitHub walkthrough](GITHUB.md) · [Learning log](LEARNING.md)
