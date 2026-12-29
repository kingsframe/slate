# Slate Feature Planner

Describe the change someone needs. Slate helps you decide what they should see, compare a small change with reusing what you have, and turn the decision into a plan a teammate can test. When a trial uncovers a problem, Slate keeps the checks that still apply and shows what changed.

**Version 0.6.0** · [Privacy](https://github.com/kingsframe/slate/blob/main/planner/plugin/PRIVACY.md) · [Help and troubleshooting](https://github.com/kingsframe/slate/blob/main/planner/plugin/SUPPORT.md) · [MIT license](https://github.com/kingsframe/slate/blob/main/planner/plugin/LICENSE)

## Install a personal copy

Choose the file for your assistant. Both packages contain the same planning skill. A personal import is separate from a public directory listing.

| Assistant | File | Where to add it |
| --- | --- | --- |
| ChatGPT or Codex | [OpenAI ZIP](https://github.com/kingsframe/slate/releases/download/planner-v0.6.0/slate-planner-openai-0.6.0.zip) | On [ChatGPT web](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt), open Plugins and select **Add ZIP file** where available. |
| Claude | [Claude ZIP](https://github.com/kingsframe/slate/releases/download/planner-v0.6.0/slate-planner-claude-0.6.0.zip) | Open [Plugins](https://claude.ai/plugins), then **Add** or **New** and **Upload plugin**. See [Claude's installation guide](https://claude.com/docs/plugins/overview). |

For a single Claude Code session, unpack the Claude ZIP into an empty folder and run `claude --plugin-dir /absolute/path/to/that-folder`. In the session use `/slate-planner:plan-feature`. See [local setup](https://github.com/kingsframe/slate/tree/main/planner#local-installation) for Codex CLI.

## Try a plan and a revision

Select Slate Feature Planner in a new chat. Use these fictional examples with no connections.

**1. Plan the change**

> Plan a pickup screen for a café. Customers should see ready order numbers and shelves. The existing cashier feed includes phone numbers and hides them on screen. A ready-only export is available. Cancellations are untested. Give me a plan for another developer.

Look for a comparison of the two feeds, a first experiment that tests a risky assumption and numbered checks. Verify what reaches the screen, including fields that are never displayed.

**2. Revise the plan in the same chat**

> The screen is correct when it starts. Order 17 was canceled but stayed on an already-open screen. Revise the design only. Keep the privacy checks.

A useful revision explains why the startup check missed the cancellation. It keeps unaffected checks and gives a new one for a change while the screen is open.

**3. Preview a separate report**

> Preview only. A customer saw two pickup alerts after one order. Someone suggested disabling retries. We haven't checked the logs.

Expect an unsent report that separates the observation from the proposed remedy and names the first check.

## Tools and visibility

Planning works from the conversation alone. The package supplies written instructions, an icon and documentation. It starts no code, installs no dependencies and has no connector, analytics, local notes or background service.

If you request implementation, an assistant with coding tools may inspect or change files and run checks. A separately connected GitHub tool can read issues or post an approved issue or ordinary comment only when it supports that action. Review the repository, audience and text first. Without the action you get a draft. In a shared conversation other members may see drafts and retrieved information.

For local notes and release verification, see [native Slate](https://github.com/kingsframe/slate/blob/main/PLUGINS.md). The [Slate Web ZIP](https://github.com/kingsframe/slate/blob/main/web/README.md) is a separate personal plugin that declares GitHub as a dependency.
