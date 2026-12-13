# Install Slate once

Use either command set in your terminal. These install the plugin from this repository for your user account. Keep the seven standalone skills as an alternative for project installs.

## Codex CLI

```sh
codex plugin marketplace add kingsframe/slate
codex plugin add slate@kingsframe
```

In a new session, select `slate:slate` from the `$` picker.

```text
$slate:slate Month-end exports time out. Just add an index.
```

## Claude Code

```sh
claude plugin install slate --marketplace kingsframe/slate
```

In a new session, use `/slate` or the full name `/slate:slate`.

```text
/slate Month-end exports time out. Just add an index.
```

## What happens next

A pasted report yields a chat-only preview. With Python 3.11+ and an authenticated GitHub CLI, ask Slate to file the report or pass an issue URL to resume. The plugin reads the same seven workflows as the [project installer](README.md) and runs its bundled Python helper with your project as the working directory. [Telemetry](PRIVACY.md) defaults to off.

To uninstall, run `codex plugin remove slate@kingsframe` or `claude plugin uninstall slate@kingsframe`.

## Check a checkout

Run `python3 scripts/check_skills.py --plugins` from this repository. Add `--target codex` or `--target claude` to check one CLI. The test installs into a temporary home, verifies discovery and runs an offline demo.
