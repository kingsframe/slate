# Install Slate once

## Try the offline demo

From the Slate source checkout run `python3 -B -m slate demo`. Expect plan `c65e92dc2f88c788`, simulated delivery and **Target missed**. This uses synthetic inputs without GitHub or model calls. For a disposable Codex marketplace check run `python3 -B scripts/check_skills.py --plugins --target codex`. For Claude Code use `--target claude`.

## Codex CLI

Install Slate v0.4.0 from the release tag. If the Kingsframe marketplace is already registered, follow [Switch versions](#switch-versions) first.

```sh
codex plugin marketplace add kingsframe/slate --ref v0.4.0
codex plugin add slate@kingsframe
codex plugin list --marketplace kingsframe
```

Open a new Codex session in your Git checkout. Select `slate:slate` from the `$` picker.

```text
$slate:slate Help me plan a local feature before editing.
```

Describe the idea in your own words. Use Python 3.11+ for the [local note](PRIVACY.md#local-feature-note). Slate asks before adding an exclude to Git. Ask for a fix to continue through testing, or say “show me first and wait” to review before editing. To continue later, open the same checkout and ask `$slate:slate Resume my local feature.`

If Codex cannot edit Git metadata, you can add the line `/.slate/feature.md` to the file named by `git rev-parse --git-path info/exclude`. Run `git check-ignore -v .slate/feature.md` to confirm the rule before saving.

### Switch versions

To upgrade from v0.3.1 or earlier, replace the Kingsframe marketplace registration and install from the new tag. Codex replaces the cached plugin. Private notes stay in their project checkouts. Keep each plan revision in a separate path. Earlier clients cannot validate [new-format plans](GITHUB.md#earlier-records).

```sh
codex plugin marketplace remove kingsframe
codex plugin marketplace add kingsframe/slate --ref v0.4.0
codex plugin add slate@kingsframe
codex plugin list --marketplace kingsframe
```

Check that Slate is enabled at version `0.4.0` and open a new session in the same checkout. To roll back to [v0.3.1](https://github.com/kingsframe/slate/releases/tag/v0.3.1), repeat the switch using `--ref v0.3.1` and check for `0.3.1`. The [v0.2.0 pilot](https://github.com/kingsframe/slate/commit/bf3bece2b56fe133b3c4186749fb0f7fc9120260) remains available using `--ref codex-pilot`.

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
