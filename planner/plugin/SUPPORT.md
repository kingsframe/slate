# Slate Feature Planner support

For help with either edition, [open a GitHub issue for Kingsframe](https://github.com/kingsframe/slate/issues/new) or [search existing reports](https://github.com/kingsframe/slate/issues). Include the package name, version, assistant, a fictional example, what you expected and what you saw. Say whether you were in a shared conversation. A GitHub account is needed to open an issue.

**GitHub issues are public.** Leave out personal details, access tokens, private repository names, screenshots of sensitive material and real conversation transcripts. For sensitive privacy or security concerns, request a private contact route with a neutral title and no details. Wait for a maintainer to arrange private follow-up before sharing details. For an exposed credential, revoke it with its issuer promptly.

## Common problems

| What you see | What to check |
| --- | --- |
| The importer cannot find a plugin | Use the [named ZIP for your assistant](https://github.com/kingsframe/slate/releases/tag/planner-v0.6.0). GitHub's automatic source archive contains several plugins. Leave the named ZIP intact for web import. |
| There is no upload option | Check the active workspace and whether its administrator allows personal imports. Use the [local instructions](https://github.com/kingsframe/slate/tree/main/planner#local-installation) if your environment supports them. |
| You see Slate or Slate Web | Choose **Slate Feature Planner**. Start a new chat after installation. In Codex select `$slate-planner:plan-feature`. In Claude Code use `/slate-planner:plan-feature`. |
| You expected a GitHub post and received a draft | Check which actions the current host offers, your account's repository access and any workspace restrictions. An issue reader alone cannot publish. Check GitHub for an existing post before requesting another attempt. |
| A new chat lost the plan | Paste the last plan with its check IDs, give the new evidence and ask for a revision. This edition has no private note store. |
| A teammate can see a draft | Review who has access to your chat or project. Move private work to a private conversation before discussing details. |

For host account or upload problems, contact [OpenAI](https://help.openai.com/) or [Anthropic](https://support.claude.com/). See our [privacy policy](https://github.com/kingsframe/slate/blob/main/planner/plugin/PRIVACY.md) for retention and removal.
