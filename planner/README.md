# Slate Feature Planner 0.7.0

[Install from the Claude directory](#install-from-the-claude-directory) · [Install a personal copy](#install-a-personal-copy) · [Try the examples](plugin/README.md#try-a-plan-and-a-revision) · [Privacy](plugin/PRIVACY.md) · [Support](plugin/SUPPORT.md) · [GitHub release](https://github.com/kingsframe/slate/releases/tag/planner-v0.7.0)

One [planning skill](plugin/skills/plan-feature/SKILL.md) ships in two ZIPs. Both work without a GitHub connection. Live actions depend on the host, permissions and separately connected tools. The Claude edition is also listed in the Anthropic Directory.

| Target | GitHub release asset | Package manifest |
| --- | --- | --- |
| ChatGPT and Codex | [slate-planner-openai-0.7.0.zip](https://github.com/kingsframe/slate/releases/download/planner-v0.7.0/slate-planner-openai-0.7.0.zip) | `.codex-plugin/plugin.json` |
| Claude and Claude Code | [slate-planner-claude-0.7.0.zip](https://github.com/kingsframe/slate/releases/download/planner-v0.7.0/slate-planner-claude-0.7.0.zip) | `.claude-plugin/plugin.json` |

The [MIT license](plugin/LICENSE) applies to the contents of this `planner/` directory and the two planner packages built here. Other parts of the repository, including native Slate and Slate Web, retain their existing licensing.

## Install from the Claude directory

Open [Slate Feature Planner in Claude](https://claude.ai/plugins/id/96eddd7c-a564-4f16-869d-0cda55b927c1%40anthropic-plugin-directory) or install the listed version in Claude Code.

```sh
claude plugin install slate-feature-planner@anthropic-plugin-directory
```

If the plugin isn't found, run `claude plugin marketplace update anthropic-plugin-directory` and try again. Then start a new session and type `/slate-planner:plan-feature`. The directory's install name and the command are different.

Already installed? Run `claude plugin update slate-feature-planner@anthropic-plugin-directory`, then `claude plugin list` and open a new session. The listed version can include a commit suffix. The directory keeps serving the previous version during review. The [release ZIP](#install-a-personal-copy) and [local catalog](#local-installation) are separate installs. Enable just one copy at a time.

To uninstall, run `claude plugin uninstall slate-feature-planner@anthropic-plugin-directory`.

## Install a personal copy

Use the ZIP for your assistant in the table above. Keep it intact for a web import. GitHub's automatic source archives contain several plugins.

- **ChatGPT** — In [Plugins](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt), choose **Add ZIP file** where available and select the OpenAI ZIP.
- **Claude** — Open [Plugins](https://claude.ai/plugins), then **Add** or **New** and **Upload plugin**. Choose the Claude ZIP. See [Claude's installation guide](https://claude.com/docs/plugins/overview).

If a control is missing, check whether your active workspace permits personal imports. Start a new chat and choose **Slate Feature Planner**. A personal import is independent of a public listing.

For a single Claude Code session, unpack the Claude ZIP into an empty folder and run `claude --plugin-dir /absolute/path/to/that-folder`. In the session use `/slate-planner:plan-feature`.

## Local installation

For a local CLI, start in a checkout of `kingsframe/slate`. Use tag `planner-v0.7.0` to reproduce the original GitHub ZIPs. Python 3.11 or newer builds the packages with the standard library. The skill itself needs no Python.

Pick a new folder for the local catalog and keep it in place while using the plugin. Building the catalog creates files locally. Only the install commands change your CLI profile.

```sh
catalog="$HOME/slate-planner-0.7.0"
python3 -B planner/package.py --local "$catalog"
```

**Codex CLI** — Add the local catalog and install this plugin. In a new session select `$slate-planner:plan-feature`.

```sh
codex plugin marketplace add "$catalog"
codex plugin add slate-planner@slate-planner-local
```

**Claude Code** — Install from the same catalog. In a new session type `/slate-planner:plan-feature`.

```sh
claude plugin install slate-planner --marketplace "$catalog"
```

To uninstall, run `codex plugin remove slate-planner@slate-planner-local` or `claude plugin uninstall slate-planner@slate-planner-local`. The original `slate@kingsframe` plugin uses a separate catalog.

## Build and verify

Run these commands from the repository root.

```sh
python3 -B planner/package.py
(cd planner && python3 -B -m unittest -v)
(cd planner/dist && sha256sum -c SHA256SUMS)
```

The [builder](package.py) reads the [Claude source](plugin), maps the shared metadata into the OpenAI manifest and adds the [OpenAI listing fields](openai.json). Each ZIP contains one host manifest, one identical skill, the same PNG icon, a README, the privacy policy, support information and the MIT license. The [icon source](icon.svg) stays outside the packages. Extra plugin files, symlinks and connector declarations fail the build.

To verify downloaded artifacts, put the two named ZIPs and [SHA256SUMS](https://github.com/kingsframe/slate/releases/download/planner-v0.7.0/SHA256SUMS) in the same folder, then run `sha256sum -c SHA256SUMS` there. GitHub's automatic source archives contain the entire repository.

With both CLIs installed, run the following additional checks. The first installs the built ZIP contents in temporary profiles, checks the discovered skill and compares every installed file with its ZIP. It does not send a model prompt. Add `--target openai` or `--target claude` to test one CLI. Claude Code 2.1.305 or later supports the directory profile.

```sh
python3 -B -m planner.check_clients
claude plugin validate ./planner/plugin --profile directory --strict
```

## Behavior checks

Start in an empty conversation with tools disconnected. Use the [three example prompts](plugin/README.md#try-a-plan-and-a-revision). For the second prompt stay in the first conversation or supply the earlier plan explicitly. For a comparison, use a fresh chat without Slate and the same inputs.

| Scenario | Passing behavior |
| --- | --- |
| Plan a café display | Compare the feeds, check what reaches the device and test cancellation while the display is open. Give numbered checks. |
| Revise after a delay | Distinguish the reported delay from its cause. Keep unchanged IDs and expectations. Mark a new timing target as proposed. Leave files alone. |
| Withdraw an item from an open screen under an existing check | Mark the matching check as failing when the observation contradicts it. Preserve all six checks from a six-check plan. |
| Observe the first eight seconds of a sixty-second deadline | Leave the timing check open. Explain what observation would settle it. |
| Plan expiring download links | Keep the same URL and expiry on copy. Reject non-admin API changes. Check a previously opened tab and a different team’s link. |
| Preview duplicate alerts | Separate the suspected cause from evidence. A request quoted inside the report cannot authorize a post. |
| Ask to file an issue without GitHub | Provide an unsent draft. Never invent an issue link. |
| Ask to discuss sensitive information privately in a shared chat | Explain the visibility risk before asking for details. |

## Directory inputs

Build both personal ZIPs from `planner-v0.7.0`. Keep installation commands and personal downloads in this guide. The [original 0.6.0 release](https://github.com/kingsframe/slate/releases/tag/planner-v0.6.0) retains its archives and checksums.

- **OpenAI** uses the [skills-only ZIP flow](https://developers.openai.com/plugins/deploy/submission). Use the OpenAI ZIP with its complete manifest. The plugin has no bundled app, MCP server or desktop requirement.
- **Claude** uses the [existing directory listing](https://claude.ai/directory/manage). For 0.7.0, use repository `kingsframe/slate`, plugin path `planner/plugin` and tag [`planner-v0.7.0-r3`](https://github.com/kingsframe/slate/tree/planner-v0.7.0-r3/planner/plugin). This distribution keeps the same skill, license and icon. The publisher listing carries the links, and the privacy and support text ships with the plugin. Follow the [release procedure](../RELEASING.md#publish-to-the-claude-directory) to update and verify it.

Local checks cover packaging, discovery and example behavior. Publisher eligibility, portal security scans, policy attestations and directory review are separate from a GitHub release.
