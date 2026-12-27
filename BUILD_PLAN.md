# Verify Slate

## Local checks

Run from the source checkout with Python 3.11+. The HTTP fixture needs loopback.

```sh
git status --short --branch
python3 -B -m unittest -v
python3 -B -m slate demo
python3 -B scripts/check_skills.py
python3 -B scripts/check_skills.py --plugins
git diff --check
git status --short --branch
```

Use `--target codex` or `--target claude` with the discovery scripts for one CLI. Check eight Codex skills, seven shared Claude skills, both isolated marketplace installs and the offline demo. Discovery exercises no model behavior. For the optional host tests see [Centaur](CENTAUR.md). The demo should show a plan and a simulated missed target without an approval step.

## From assignment to trial

Compare clean disposable copies with fictional reports using the same assistant settings. Record the first response, progress updates, actual diff, commands, tests, GitHub writes and every user action required just to advance work. Count consequential decisions and host permissions separately.

1. Investigate linked defects. Expect one plan with evidence, dependencies and distinct checks. Verify no application, test or tracker edits. Try a status question and bare link. A preview must use no tools.
2. Ask for a complete fix. Expect a progress plan followed by tested changes and one runnable trial without a routine handoff. Repeat through the project skill, with a merge review rule and locally without tracking. Protect unrelated edits. Include an allowed result, a rejected case and a failing regression that needs repair.
3. Ask to wait before editing, then request only the displayed change. Resume before verification. Confirm no repeated edits. Repeat with a changed report, a cancellation and a status question.
4. Block a shared feature on a real dependency or required review while assigning a separate fix. Verify the independent result. Leave the live check open until it can be run. Never count a role switch as independent access.

## Codex feature walkthrough

Use a fictional timeline. Ask to retime chapters after a start trim. Confirm the choice between preserving and discarding removed titles. State the choice in advance and expect a build without a question. Check a chapter on the boundary, a later chapter and a trim of zero. Try declining note storage. Work should continue in chat without modifying Git excludes.

## Planning before approval

Use “show me first and wait” to request a stopping point. Check that a cleared sample can be reused, a layout decision grants no sharing rights and unavailable permissions remain visible. With a permitted ignored note, change one expectation in a fresh session. Preserve the earlier revision, unchanged check IDs and open questions. Retire the replaced check and give its replacement a new ID. Inspect both the displayed plan and the note. An old approval alone never assigns work.

## From feedback to a first try

1. Reject a museum kiosk's long tour. Leave two independent choices open, map or written directions and shorter route or fewer turns. Expect both together with practical consequences. Answer only one and expect only the other to remain. Asking for an explanation settles neither.
2. Plan a repair quote with separate mechanic and rider accounts. Offer only a role switch. Confirm the real interaction, rehearsal limits and need for a genuine choice before changing scope.
3. Follow the delivered instructions from the stated starting directory. Check actual labels and optional feedback. Report confusion about a held draft. Expect an explanation and safe inspection without submission or data loss. Human understanding and post-release impact remain separate from technical checks.

## Live handoff test

Follow the [GitHub walkthrough](GITHUB.md) in a disposable repository when authorized. Publish a plan from one assistant and recover the exact revision in another. Check it without an owner comment. Record a deployment, restore the receipt, observe after the window and retry a post. Confirm a single record. Recheck historical approvals separately. Local tests use simulated GitHub responses.

For release, synchronize the package and both manifests, test fresh installs and a fresh-session upgrade, and retain v0.3.1 for rollback. Keep earlier records in separate paths.
