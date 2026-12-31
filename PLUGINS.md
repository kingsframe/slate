# Install Slate once

## Slate Feature Planner for OpenAI and Claude

For planning, revisions and report previews without a GitHub dependency, [install Slate Feature Planner](planner/README.md#install-a-personal-copy). Both packages use the same skill. For local CLI installation and testing, see [the planner guide](planner/README.md#local-installation). The remaining sections describe the original integrations.

## ChatGPT web

Use the [Slate Web setup guide](web/README.md) for the browser ZIP, the Project instructions and help with a missing `capabilities` field. No local tools are needed. The commands below cover native installations.

## Try the offline demo

From the Slate source checkout run `python3 -B -m slate demo`. Expect plan `c65e92dc2f88c788`, simulated delivery and **Target missed**. This uses synthetic inputs without GitHub or model calls. For a disposable Codex marketplace check run `python3 -B scripts/check_skills.py --plugins --target codex`. For Claude Code use `--target claude`.

## Codex CLI

Install Slate v0.7.0 from the release tag. If the Kingsframe marketplace is already registered, follow [Switch versions](#switch-versions) first.

```sh
codex plugin marketplace add kingsframe/slate --ref v0.7.0
codex plugin add slate@kingsframe
codex plugin list --marketplace kingsframe
```

Open a new Codex session in your Git checkout. Select `slate:slate` from the `$` picker.

```text
$slate:slate Help me plan a local feature before editing.
```

Describe the result in your own words. “Build a demo” stops at the demonstration. “Build the full flow and tell me when I can try it” keeps going after the first working milestone. Say “show me first and wait” to review before editing. To continue later, open the same checkout and ask `$slate:slate Resume my local feature.` Slate checks the current files against the conversation or a safe [local note](PRIVACY.md#local-feature-note) using Python 3.11+. Without surviving context it may need the scope again.

If Codex cannot edit Git metadata, you can add the line `/.slate/feature.md` to the file named by `git rev-parse --git-path info/exclude`. Run `git check-ignore -v .slate/feature.md` to confirm the rule before saving.

### Switch versions

Upgrade from v0.6.0 or earlier by replacing the Kingsframe marketplace registration and installing from the new tag. Codex replaces the cached plugin. Private notes stay in their project checkouts. Keep each plan revision in a separate path. Clients before v0.4.0 cannot validate [new-format plans](GITHUB.md#earlier-records).

```sh
codex plugin marketplace remove kingsframe
codex plugin marketplace add kingsframe/slate --ref v0.7.0
codex plugin add slate@kingsframe
codex plugin list --marketplace kingsframe
```

Check that Slate is enabled at version `0.7.0` and open a new session in the same checkout. To roll back, repeat the switch with `--ref v0.6.0` and confirm [v0.6.0](https://github.com/kingsframe/slate/releases/tag/v0.6.0) is enabled. Earlier refs include [v0.5.1](https://github.com/kingsframe/slate/releases/tag/v0.5.1), [v0.5.0](https://github.com/kingsframe/slate/releases/tag/v0.5.0), [v0.4.0](https://github.com/kingsframe/slate/releases/tag/v0.4.0), [v0.3.1](https://github.com/kingsframe/slate/releases/tag/v0.3.1) and [codex-pilot](https://github.com/kingsframe/slate/commit/bf3bece2b56fe133b3c4186749fb0f7fc9120260).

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

To try a checkout without changing your normal Codex registration, use a disposable project and profile. Run from the Slate repository root.

```sh
trial=$(mktemp -d)
mkdir "$trial/codex"
git init -q "$trial/project"
cp tests/fixtures/pottery/BRIEF.md "$trial/project/"
python3 -B scripts/install.py "$trial/project" --target codex
CODEX_HOME="$trial/codex" codex -C "$trial/project"
```

The temporary profile may require sign-in. Select `$slate-feature` and ask for a plan for the pickup display in BRIEF.md. For the router and the direct skill, compare [the same answers across assignments](BUILD_PLAN.md#from-an-idea-to-the-assigned-result).

Run `python3 -B scripts/check_skills.py --plugins` from this repository. Add `--target codex` or `--target claude` to check one CLI. This installs into a temporary home, verifies discovery and runs an offline demo. For fresh-session tests, see [blocked verification](BUILD_PLAN.md#blocked-verification-or-a-product-decision) and [demo versus full build](BUILD_PLAN.md#demo-or-working-experience).
