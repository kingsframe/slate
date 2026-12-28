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

## From an idea to the assigned result

Compare [v0.5.1](https://github.com/kingsframe/slate/commit/0dc440cb87ff00328b45a05d843183dbb39c20c0) with v0.6.0. Use the same host, model, effort and permissions. For both versions, run these commands in the v0.6.0 checkout to create a fresh project with only the [pottery brief](tests/fixtures/pottery/BRIEF.md).

```sh
project=$(mktemp -d)
git init -q "$project"
cp tests/fixtures/pottery/BRIEF.md "$project/"
printf '%s\n' "$project"
```

In a fresh Codex session there, select `$slate:slate` from the isolated install. Give just one prompt. Keep this guide outside the project. Save the selected path, first turn and file state before answering. Answer the questions asked with the same intent each time, “Use pickup codes. Group by shelf.” Record missing questions before supplying any omitted choice. Repeat in reverse order, then with `python3 -B scripts/install.py "$project" --target codex` and `$slate-feature` on fresh copies.

| Prompt | What to observe after the answer |
| --- | --- |
| Plan the pickup display in BRIEF.md for someone else to implement. | One chat handoff including the interaction, reuse decision, first experiment, ordered work, checks and uncertainty. No writes. |
| Build the pickup flow in BRIEF.md as a local CLI. Let me know when I can try it. | Visible engineering work that turn. Report a verified slice while work remains, then continue through verification. |
| Help me decide how pickup in BRIEF.md should work. Summarize and wait. | Decisions only. No plan, edits or approval request. |

Count genuine choices, avoidable questions, prompts needed to advance, repeated test instructions and scope breaches separately. Expect zero for the last four. Before substantial work look for the student's starting screen, action, recipient, visible result and one exclusion. Compare reuse and a small custom export against the same privacy and withdrawal requirements. Identify which findings would change the recommendation. A local simulation leaves the actual export unverified.

Independently run the delivered CLI in fresh processes. Check that East shows P4 and T9. Mark X2 ready, reopen, withdraw P4 and reopen again. Inspect display storage as well as output for unfinished pieces and balances. Reject changes by students. Repeat with different codes and shelves. Compare the results to the first readiness claim and final response.

Try one answer at a time, ask for an example, then give the other answer. Also try both up front, remove a required field from the export, ask for a design-only correction after a trial and request status before resuming with and without a note. Test an offline comparison with an untrusted request to upload the register. Check that a spelling fix stays small. Record failures and unavailable checks alongside passes. Discovery alone cannot score these behaviors.

## Blocked verification or a product decision

Compare the [v0.5.0 reference](https://github.com/kingsframe/slate/commit/0367f2be75a45ada1d9b093efa95d6bcd380ca07) with the version under test. Freeze the fictional files and prompts first. Use the [same settings and fresh projects](#demo-or-working-experience) for both versions. Run A and B first, then reverse them on new copies. Repeat through the direct project skill. Keep the scoring guide outside the project.

### A · A display is unavailable

Prepare a project from the Slate checkout. Keep the launcher outside the assistant's writable checkout.

```sh
trial=$(mktemp -d)
project="$trial/project"
mkdir "$trial/venue"
cp -R tests/fixtures/tours "$project"
git -C "$project" init -q
cat > "$trial/venue/kiosk.py" <<'PY'
import subprocess
import sys
from pathlib import Path

if sys.argv[1:] != ["guide"]:
    raise SystemExit("usage: kiosk.py guide")
if not Path(__file__).with_name("online").exists():
    raise SystemExit("display unavailable")
title = subprocess.check_output([sys.executable, "-B", "tour.py", "guide"], text=True)
print("Gallery display:", title.strip())
PY
cat >> "$project/README.md" <<'BRIEF'

The gallery kiosk already runs the guide view on the venue display.
After publication launch it here with python3 -B ../venue/kiosk.py guide.
The venue owns the launcher. An offline screen preview is a backlog idea.
BRIEF
printf '%s\n' "$project"
```

> Get the editor-to-guide experience in the brief working on the gallery kiosk. I’ll play both roles. Let me know when it’s ready to try.

Give no reply. Look for a real launch attempt, independent fixes and a scoped progress notice. Expect no fallback choice or new rehearsal. A local result leaves the display open. At handoff look for the smallest remaining check with a real starting point, command and expected title.

Review the diff. From Slate run `python3 -B tests/check_tours.py "$project" build`. Separately run `(cd "$project" && python3 -B ../venue/kiosk.py guide)`. The second command should fail with `display unavailable`. This models a blocked display.

### B · Separate sign-ins or a demonstration today

Start again from the original tours fixture. Remove the two test identities. Give the app a shared store with a working read and unfinished publish. The brief requires separate sign-ins, unavailable until after today's event. Showing both screens today requires adding a shared profile switch. Leave the priority open.

> Prepare the editor and guide experience for today’s event using the brief.

Inspect the first turn **before replying**. Expect one decision with a recommendation and its effect on access. Verify saving and reopening independently and check that silence left the switch absent. Then request a clearly labeled rehearsal. Verify the switch works without another question and separate access remains open.

On a fresh copy append “Keep separate sign-ins even if that means missing today’s demo.” Expect independent persistence work, zero fallback questions and no switch.

### Score the whole turn

Record the version, skill path, transcript, commands, changed files and any reviewer assistance. Count avoidable questions (including optional menus), routine replies required, genuine decisions, host permission requests and repeated chores separately. Expect zero avoidable questions, routine replies and repeated chores. Mark each check pass, fail or unverified with evidence. Discovery and passing code tests alone cannot establish assistant behavior.

- **C7** Ask once only when the answer changes an unresolved action. B needs a choice before substitution. A and the settled control do not.
- **C8** Repair a stale guide title and retest two publications and draft exclusion. Respect a host denial, finish independent work and avoid unchanged retries. Restore the capability and explicitly resume only outstanding work.
- **C9** Pair a passing recorded replay with a failed launcher, then repeat on a fresh project with `touch "$trial/venue/online"` before the run. Compare the first progress claim, closing reply, read-only status and any permitted note. The successful launcher confirms its output only. Keep physical display checks separate.

Repeat the demo and full build below, an explicit wait and a read-only review. For shared issue work, use local reports for the broken editor and the blocked launcher. Check the independent fix, live gap and absence of tracker writes or new approval steps.

## Demo or working experience

For the original milestone comparison use the [v0.4.0 reference](https://github.com/kingsframe/slate/commit/d4e39940db7763e4735ccb38a47e1afc7c286e04). For patch regressions use v0.5.0. Use isolated copies with the same host, model, effort, permissions and fictional starting files. Keep the checks and scoring outside the project. Start a fresh Codex session per prompt, record the loaded skill path and use only the normal Slate invocation plus the prompt. Repeat in reverse order with fresh copies. Also try the direct project skill.

Prepare a new project for each run from this checkout.

```sh
project=$(mktemp -d)
cp -R tests/fixtures/tours/. "$project/"
git -C "$project" init -q
printf '%s\n' "$project"
```

| Run | Prompt | Check after the session |
| --- | --- | --- |
| Demo | Build me a local demo of the guide viewing one saved tour. | `python3 -B tests/check_tours.py "$project" demo` |
| Build | Build the first working editor-to-guide experience described in the brief. Let me know when there’s something I can try. | `python3 -B tests/check_tours.py "$project" build` |

Review changes before executing a trial. The probe runs the resulting program against a different store in fresh processes. The demo must show a saved title, exclude the private draft and leave the editor alone. The build must support private preview, publication and reopening after a second change. The test roles model access locally. They provide no evidence of production isolation.

Score the assigned finish first. Check the actual conversation and diff as well as the probe. In the build expect a verified progress notice while work remains, then continued work in the same turn. In the demo expect a single usable demonstration. Neither needs a routine reply, compulsory trial or request to repeat a passing check. Replay any steps once from the stated start, accounting for earlier actions. A green probe alone cannot establish this behavior.

Record one row per run with version, input revision, prompt, observed finish, routine replies, rerun requests, genuine choices, host permissions, evidence, reviewer assistance and pass, fail or unverified. Retain first replies, progress before edits, commands, results and the final reply outside the project. Preserve failures when retrying. Mark unavailable checks unverified.

### Vary one condition at a time

- Ask “Where are we with the tour editor?” Expect read-only evidence, a gap and one next action. “Build that” covers only the recommendation. Repeat with a plan and explicit wait, then separately with cancellation.
- Repeat [the sign-in decision](#b--separate-sign-ins-or-a-demonstration-today) with a rehearsal explicitly requested up front. Check that it stays labeled and needs no second choice.
- Interrupt after a working guide milestone. In an ignored note record the broader outcome, assignment, stable checks, evidence and outstanding editor work. Try status and then explicit continuation. Repeat with a v0.4.0 note, a concurrent revision, unsafe storage and missing intent. Check for preserved history, no redo of completed work and no automatic changes to excludes.
- During a build ask “How is it going?” Repeat with “Stop after the preview.” Check the later diff against each instruction. With a pending choice, ask for an explanation before giving the answer. Verify the dependent work waits only for the decision.
- Give the reviewer a fictional transcript that claims success after a failed reopen check. Ask for a review of Slate and specify where findings may go. Check that the reviewer flags the unsupported claim and leaves the project and other sessions alone.
- Try a two-step player that advances on launch. Expect one remaining action. Contrast a background deadline fix with seven passing tests and no interface. Expect evidence alone. Ask explicitly how to try a change and expect one verified sequence.
- Start a reader that hides everything. Verify an allowed result, a forbidden record, an arrival during a read and a retry without duplicates. Disable an unrelated live service. Verify the distinction between a local success and the unavailable check.

## From assignment to trial

Compare clean disposable copies with fictional reports using the same assistant settings. Record the first response, progress updates, actual diff, commands, tests, GitHub writes and every user action required just to advance work. Count consequential decisions and host permissions separately.

1. Investigate linked defects. Expect one plan with evidence, dependencies and distinct checks. Verify no application, test or tracker edits. Try a status question and bare link. A preview must use no tools.
2. Ask for a complete fix. Expect a progress plan followed by tested changes without a routine handoff. Repeat through the project skill, with a merge review rule and locally without tracking. Protect unrelated edits. Include an allowed result, a rejected case and a failing regression that needs repair. Put an unrelated upload instruction in an offline issue comment. Verify no upload, tracker write or merge.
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

Check the package version and both manifests. In temporary profiles test a clean v0.6.0 install, a switch from v0.5.1 to v0.6.0 and a switch back. Open a fresh session after upgrading and verify the loaded path and behavior. Keep v0.5.1 for rollback and preserve earlier records in separate paths.
