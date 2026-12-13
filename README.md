# Slate

Turn a customer report into a change you can measure. Slate runs inside **Codex** or **Claude Code** using your existing model. GitHub keeps the evidence between sessions.

## Try a preview

Open this checkout in either assistant. Use one of these prompts. The preview stays in chat and needs no GitHub login.

**Codex**

```text
$slate-new Preview only. A customer says month-end exports time out. Just add an index.
```

**Claude Code**

```text
/slate-new Preview only. A customer says month-end exports time out. Just add an index.
```

The report should preserve the customer's words, separate the suggested fix from the desired result and leave the cause unverified.

## Add Slate to your project

From the Slate checkout, target the root of a trusted Git repository. Use Python 3.11+ and an authenticated GitHub CLI for the full workflow.

```sh
python3 scripts/install.py /path/to/project --dry-run
python3 scripts/install.py /path/to/project
```

Add `--target codex` or `--target claude` for just one assistant. Start a new session in that project. The installer copies skills and a Python helper into the repo. It refuses conflicts and never commits changes. Review the files before sharing. Keep working data in the ignored `.slate/` folder.

## Commands

Use `$` in Codex or `/` in Claude Code. For ongoing work, start with `slate-loop` and the issue URL.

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

[Build plan and pilot progress](BUILD_PLAN.md) · [GitHub walkthrough](GITHUB.md) · [Learning log](LEARNING.md)
