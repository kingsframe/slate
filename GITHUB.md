# One issue through release

Use an owned sandbox repository with issues enabled. Sign in with GitHub CLI (`gh auth status`). Slate reads the repository named in the project file. Use one operator account for publication and recovery. Run commands from the Slate checkout.

## 1. Draft and inspect

```sh
mkdir -p .slate
cp examples/project.json .slate/project.json
```

Edit `issue` to `OWNER/REPO#NUMBER`, set the review owner's login, and choose a baseline, evidence source, target and review window. With `--github`, Slate replaces the example report with the open issue's title and body. Only the resulting project goes to the planner.

```sh
python3 -m slate plan .slate/project.json --github --centaur
```

For a model-free test, substitute `--draft examples/draft.json` and edit the draft first. Use a fresh `--out` path for revisions. Review the proposal in `.slate/plan.json`.

## 2. Request approval

```sh
python3 -m slate publish .slate/plan.json
```

This creates a linked [PLAN] issue in the same repo. Leave the original issue intact. Verify the problem and attach evidence. The named owner approves on the plan issue with the exact `/slate approve PLAN_ID` line shown there. A later `/slate revoke` cancels approval. For changes, publish a new plan and obtain fresh approval.

## 3. Record delivery

After approval, implement and merge the change through your normal review process. Replace the example issue and PR numbers, deployment time and evidence below.

```sh
python3 -m slate release .slate/plan.json --plan-issue 43 --pr 45 \
  --at 2026-10-01T00:00:00Z --evidence 'https://example.org/deploy/45' \
  --centaur --record
```

Slate checks the plan, approval and merge time. The operator attests that the PR implements this plan and that deployment occurred. Centaur starts a review timer. Omit `--centaur` to check timing locally. Optional `--record` posts a receipt including deployment details and the run ID on the original issue. Keep those details suitable for the audience.

## 4. Evaluate

After the review window, have your analytics job or operator supply a sample in the format of `examples/sample.json`. Match the plan ID and metric exactly. Use comparable periods, an explicit timezone and a source. A null value means inconclusive.

```sh
python3 -m slate observe .slate/release.json .slate/sample.json --post
```

Omit `--post` to withhold the GitHub comment. A Centaur-backed release still sends the observation to Centaur. Each review accepts one final sample. Record the owner's next decision on the original issue.

## Recovery

After losing local files, use the numeric comment ID from your deployment receipt URL.

```sh
python3 -m slate restore 'OWNER/REPO#42' --comment 123
```

This reconstructs `.slate/release.json` from the plan and receipt, and rechecks the approval and PR. Sequential retries reuse matching posts. Use one writer per plan because concurrent GitHub writes can race.
