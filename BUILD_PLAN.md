# Slate build plan

**Can one developer turn a customer report into a useful next step, then show a teammate whether the fix worked?**

## Working today

- [x] Share seven skills across Codex and Claude Code. Python checks approvals and compares metrics.
- [x] Verify skill discovery in both CLIs from a second repository.
- [x] Test recovery, edited reports, revoked approvals and duplicate posts with simulated GitHub responses.

## Next

- [ ] Package the skills as Codex and Claude Code plugins. Install once per assistant across projects.
- [ ] Route one command to the right skill. For a pasted report, preview an outcome, proposed metric and first check without a GitHub login. Flag missing data.
- [ ] Run a [live handoff](GITHUB.md) in a disposable repo. Start in one assistant, resume in the other without repeating context and verify that work waits for owner approval.
- [ ] Ship one change. Record deployment, compare a later measurement with the target and post one result. Confirm a teammate can explain the owner’s decision from GitHub without installing Slate.

## Pilot with 10 developers

| Milestone | Target | Observed |
| --- | ---: | ---: |
| Install without help | 9/10 | — |
| Find a useful next step within 60 seconds of the first prompt | 8/10 | — |
| Use Slate on a second problem within a week | 5/10 | — |
| Introduce Slate to a teammate | 3/10 | — |
| Change a decision based on the evidence | 2/10 | — |

Record counts as the pilot runs. Note where developers repeat themselves or lose context. Fix the biggest obstacle first.

## Later

Try PostHog if collecting measurements slows reviews. Revisit [Centaur](CENTAUR.md) if people miss follow-ups. Defer portfolio dashboards until teams use results to guide decisions.

## Verify locally

```sh
python3 -m unittest -v
python3 -m slate demo
python3 scripts/check_skills.py
```

The last command queries both installed CLIs without a model call. Select a single CLI with `--target codex` or `--target claude`. On systems without Git symlinks, install into a disposable checkout to test regular files.
