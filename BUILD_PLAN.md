# Verify Slate

## Local checks

```sh
python3 -m unittest -v
python3 -m slate demo
python3 scripts/check_skills.py
python3 scripts/check_skills.py --plugins
```

The last two commands check project skills and temporary plugin installs in both CLIs without model calls. Select a single CLI with `--target codex` or `--target claude`. On systems without Git symlinks, install into a disposable checkout to test regular files.

## Live handoff test

Follow the [GitHub walkthrough](GITHUB.md) in a disposable repository.

1. Capture a report in one assistant. Open the issue in the other and confirm it can resume from GitHub alone.
2. Confirm a fresh session blocks implementation until the named owner approves the exact plan.
3. After deployment, compare a measurement with the target. Confirm the issue shows one result and the owner’s decision.

The [learning log](LEARNING.md) lists the checks completed so far. Local tests simulate GitHub responses.
