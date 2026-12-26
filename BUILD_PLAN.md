# Verify Slate

## Local checks

```sh
python3 -m unittest -v
python3 -m slate demo
python3 scripts/check_skills.py
python3 scripts/check_skills.py --plugins
```

The last two commands check project skills and temporary plugin installs in both CLIs without model calls. Select a single CLI with `--target codex` or `--target claude`. On systems without Git symlinks, install into a disposable checkout to test regular files.

## Codex feature walkthrough

Use the [Codex plugin](PLUGINS.md#codex-cli) in a disposable Git repo with a script listing chapters at 15, 45 and 130 seconds. Record the initial output and working tree.

1. Ask to shift chapters after a start trim. Choose to recover earlier titles separately. Permit the local exclude. Ask a question and decline implementation. Confirm no application edits and no note in `git status --short` or `git add --dry-run .`.
2. Approve the exact plan. Run the demo. A 45-second trim should retain 0 and 85, with the title at 15 in recovery. A zero trim should preserve all three.
3. In a fresh session in the same checkout, ask to discard cut titles instead. Confirm the boundary rule survives and no edits occur before new approval. Approve and rerun. Expect 0 and 85, without recovery. Independently try a 10-second trim and expect 5, 35 and 120.
4. Resume once more. Check for a useful summary and no duplicate changes.

Approval depends on the assistant following these instructions. The Python helper protects the note and checks for stale writes. It cannot authorize or block application edits.

## Planning before approval

Use fresh sessions in a disposable checkout with synthetic data. Stop before implementation.

1. Propose a public gallery of workshop photos. Say where the photos live, then choose a grid layout. Ask what to do first. Expect a check for one photo cleared for public use. Repeat with permission already confirmed for a sample. Slate should use that sample without asking again.
2. Repeat the chapter example with the fate of earlier titles left open. Expect a choice between recovery and removal before approval. With recovery specified up front, expect the plan immediately.
3. Allow a private note. Leave it unknown whether the player accepts a chapter at zero. In a fresh session change only the title policy. The revised plan and note should retain the timing check's ID and the open player question, replace the affected check and request fresh approval. Verify that code and tests stayed unchanged.

## Live handoff test

Follow the [GitHub walkthrough](GITHUB.md) in a disposable repository.

1. Capture a report in one assistant. Open the issue in the other and confirm it can resume from GitHub alone.
2. Confirm a fresh session blocks implementation until the named owner approves the exact plan.
3. After deployment, compare a measurement with the target. Confirm the issue shows one result and the owner’s decision.

The [learning log](LEARNING.md) lists the checks completed so far. Local tests simulate GitHub responses.
