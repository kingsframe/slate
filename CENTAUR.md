# Deferred integration · Centaur

The [native skills](README.md) work without this service. These notes preserve the earlier experiment.

## Test the boundary first

Use a local [Centaur checkout](https://github.com/paradigmxyz/centaur) and Python 3.11+. This runs the upstream Python host in fresh processes. The tests simulate control-plane replies, elapsed time and model output.

```sh
git clone https://github.com/paradigmxyz/centaur.git ../centaur
git -C ../centaur checkout 3bf75ac84b483203ace868b8f494639b4472818a
CENTAUR_HOST=../centaur/services/workflow-python/workflow_host.py python3 -m unittest -v
```

## Run a live smoke test

1. Follow the [Centaur quickstart](https://centaur.run/quickstart). The full stack needs Docker and Kubernetes. Use an isolated test deployment with a configured harness. No Slack setup is needed.
2. Push Slate to a repository the cluster can read. Add it to the existing [overlay sources](https://centaur.run/extend/overlay). Preserve other sources. Example values follow.

```yaml
repoCache:
  enabled: true
overlays:
  sources:
    - repo: paradigmxyz/centaur
      ref: 3bf75ac84b483203ace868b8f494639b4472818a
      visibility: public
    - repo: YOUR_ACCOUNT/slate
      ref: main
      visibility: private
```

3. Apply the values through your existing Helm deployment. If workflow allowlisting is enabled, include `slate_cycle`. Wait for repo sync and discovery. The overlay includes both `workflows/slate_cycle.py` and the sibling `slate/` package.
4. Set `CENTAUR_API_URL` to your Centaur origin (HTTPS or loopback) and `CENTAUR_API_TOKEN` in the operator shell per [workflow API documentation](https://centaur.run/extend/workflows). The workflow accepts admin and console starters. Keep the token out of Git, prompts and agent sandboxes.
5. Run `python3 -m tests.live_centaur`. This creates two runs, makes one potentially billable model call and sends a synthetic observation. It never calls GitHub. Expect two run IDs and a PASS line.

## Execution contract

| Operation | Centaur | Slate |
| --- | --- | --- |
| Plan | One turn with the configured harness | Validate a four-field JSON proposal. Reject edits to the owner's goal. |
| Review | Sleep until the window ends and wait for a `slate.observed` event keyed by run ID | Check plan, metric and time. Evaluate deterministically. |

Use a sandbox without write privileges or sensitive integrations for planning. Report text is untrusted. Instructions in a prompt cannot enforce permissions. Start with synthetic issues. Check that the selected provider is appropriate before sending any private data.

This overlay uses the deployment default model. Centaur documents [Codex with OpenRouter and custom Responses providers](https://centaur.run/deploying-in-production). Model availability and license depend on the selected provider.
