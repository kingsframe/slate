# Install Slate once

## Codex CLI

Install Slate v0.3.0 from the release tag. If you already added the Kingsframe marketplace from the pilot branch, follow [Switch versions](#switch-versions) first.

```sh
codex plugin marketplace add kingsframe/slate --ref v0.3.0
codex plugin add slate@kingsframe
codex plugin list --marketplace kingsframe
```

Open a new Codex session in your Git checkout. Select `slate:slate` from the `$` picker.

```text
$slate:slate Help me plan a local feature before editing.
```

Describe the idea in your own words. Use Python 3.11+ for the [local note](PRIVACY.md#local-feature-note). Slate asks before adding an exclude to Git. Approve code changes separately. To continue later, open the same checkout and ask `$slate:slate Resume my local feature.`

If Codex cannot edit Git metadata, you can add the line `/.slate/feature.md` to the file named by `git rev-parse --git-path info/exclude`. Run `git check-ignore -v .slate/feature.md` to confirm the rule before saving.

### Switch versions

To upgrade from the Codex pilot, remove the old marketplace registration and install from the release tag. Codex replaces the cached plugin. Private notes stay in their project checkouts.

```sh
codex plugin marketplace remove kingsframe
codex plugin marketplace add kingsframe/slate --ref v0.3.0
codex plugin add slate@kingsframe
codex plugin list --marketplace kingsframe
```

Check that Slate is enabled at version `0.3.0` and open a new session. To return to the [v0.2.0 pilot](https://github.com/kingsframe/slate/commit/bf3bece2b56fe133b3c4186749fb0f7fc9120260), repeat the switch with `--ref codex-pilot` and check for `0.2.0`.

## Claude Code

```sh
claude plugin install slate --marketplace kingsframe/slate
```

Open a new session. Use `/slate` or the full name `/slate:slate`.

```text
/slate Month-end exports time out. Just add an index.
```

## Shared workflows

Both plugins support seven report and GitHub workflows. A pasted report yields a chat-only preview. With Python 3.11+ and an authenticated GitHub CLI, ask Slate to file it or pass an issue URL to resume. Local feature planning is available in Codex only.

The plugin runs its bundled Python helper from your project root. [Telemetry](PRIVACY.md) defaults to off. For standalone skills see the [project installer](README.md#alternative-project-install).

To uninstall, run `codex plugin remove slate@kingsframe` or `claude plugin uninstall slate@kingsframe`. Local notes stay in their checkouts.

## Check a checkout

Run `python3 scripts/check_skills.py --plugins` from this repository. Add `--target codex` or `--target claude` to check one CLI. This installs into a temporary home, verifies discovery and runs an offline demo.
