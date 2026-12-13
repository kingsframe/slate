# Slate build plan

**First adoption test** — Can one engineer install Slate, capture a problem and resume in a different assistant without re-explaining the work?

## Now · Native skills

- [x] Share seven workflows across Codex and Claude Code. Keep approval checks and metric calculations in Python.
- [x] Install into a second repo and verify discovery in both CLIs.
- [x] Test recovery, changed reports, revoked approvals and duplicate posting with simulated GitHub responses.
- [ ] Run a live handoff in a disposable GitHub repo. Capture in one assistant, triage and plan in the other, then verify that a fresh session refuses work until the owner approves.
- [ ] Ship one small change. Supply a comparable measurement, post one result and record the owner's decision.

## Next · Follow the evidence

Measure time to first useful report, repeated explanations and incorrect handoffs. Fix the largest source of friction before adding automatic routing, worker delegation or portfolio dashboards.

## Deferred

Centaur and hosted execution stay optional. Keep the [existing adapter](CENTAUR.md) for unattended work if the pilot shows that people miss reviews. Revisit automated telemetry and Clicker after teams use results to change a decision.

## Verify locally

```sh
python3 -m unittest -v
python3 -m slate demo
python3 scripts/check_skills.py
```

The last command queries both installed CLIs without a model call. Select a single CLI with `--target codex` or `--target claude`. On systems without Git symlinks, install into a disposable checkout to test regular files.
