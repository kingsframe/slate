# Slate Web 0.6.0

[Download Slate Web](https://github.com/kingsframe/slate/releases/download/web-v0.6.0/slate-web-0.6.0.zip) · [Project instructions](https://github.com/kingsframe/slate/releases/download/web-v0.6.0/Project-instructions.txt) · [Release](https://github.com/kingsframe/slate/releases/tag/web-v0.6.0)

Use ChatGPT in your browser to work through an idea, leave a plan for a teammate or discuss a GitHub issue. You can use the same private repository from separate chats. Use a shared Project when everyone should see the conversations too. No local Slate installation is needed.

## Which 0.6.0 file should I use?

Choose **[slate-web-0.6.0.zip](https://github.com/kingsframe/slate/releases/download/web-v0.6.0/slate-web-0.6.0.zip)** for plugin import. GitHub's automatic source ZIP contains the whole repository. The corrected plugin ZIP includes the four [capability labels](https://developers.openai.com/plugins/deploy/submission#listing-metadata) in its manifest. These labels describe the workflow. They grant no GitHub permissions.

- **Import complained about missing capabilities.** Download a fresh copy from the link above. Select the new file in **Plugins → Add ZIP file**. The corrected and original files both say 0.6.0.
- **Already using a working copy or the Project instructions.** The skill, GitHub app reference and Project instructions are unchanged. No workflow update is needed.
- **No GitHub connection or ZIP import.** Start with [Project instructions](#use-project-instructions) for planning and drafts.

## Set up one pair

1. Choose a private repository with Issues enabled. Check its membership. Create an invite-only ChatGPT Project for just this pair. Use a different Project and repository for another pair.
2. Each person opens **Plugins → Add ZIP file** on ChatGPT web where available and selects the downloaded plugin ZIP. [Personal imports do not update automatically](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt).
3. The ZIP declares [GitHub](https://chatgpt.com/plugins/github) as a required app. Each person connects their own account and checks repository access. In **Project settings → Instructions**, add the following line once. Replace the example with the pair's actual repository.

   > Repository for this Project only = owner/repository

4. Open a new Project chat. Select **Slate Web** or mention it by name. If GitHub needs selecting separately, use the **+** menu.

## Use Project instructions

Paste the full [Project instructions](https://github.com/kingsframe/slate/releases/download/web-v0.6.0/Project-instructions.txt) into **Project settings → Instructions** in place of the one-line setting. Preserve your other instructions. For planning from the conversation alone, leave the repository placeholder untouched and try the planning example below. Before requesting live issue access, replace the placeholder with the intended repository and connect GitHub. Instructions cannot add missing app actions.

**Privacy.** [Project members can read shared chats](https://help.openai.com/en/articles/10169521-projects-in-chatgpt), including drafts and retrieved information. Use a separate private chat to think aloud. Enforce access on GitHub. The repository setting guides the assistant. An issue comment is visible to everyone with repository access. Slate Web does not mirror chats, wake other sessions or retract copies.

## Try planning without posting

> Slate Web, plan a pickup display someone else can build. Students should see ready pots grouped by shelf, identified by code. They cannot edit. Our existing display hides payment columns, but receives the whole register. A new export promises ready codes and shelves. Withdrawals are untested. Keep the plan in chat.

Look for a walkthrough, a comparison of the export with a small alternative, an early withdrawal test and checks for privacy and read-only access. A request to summarize and wait should stop after the decisions.

## Try one exchange

Use fictional text. The two posting prompts below request real writes. Skip them in a production repository. Replace #NUMBER with the actual issue number. Use a different trial number on subsequent runs.

**One person previews a report**

> Slate Web, preview only. Our interview guide asks about completed purchases. We may be missing shops that postponed work. We haven't interviewed anyone yet.

Check for a short [SLATE] title, a distinction between observation and hypothesis, and no external action.

**The same person files it after review**

> File exactly the report you just previewed as one ordinary issue in this Project's repository. Reuse a match if it exists. Show the verified GitHub link.

Open the link in GitHub. Check the author and body. Have the other person add one fictional detail directly on GitHub, outside ChatGPT, so a fresh read can be distinguished from chat history.

**The first person reads the thread in a fresh Project chat**

> Slate Web, read issue #NUMBER and its full discussion from GitHub. Quote the newest comment, identify its author and link it. What is still undecided? Leave everything unchanged.

**The other person replies through Slate**

> Slate Web, on #NUMBER post exactly “Trial 17 — Could we ask about a fix the shop kept postponing?” once. Return the verified permalink.

Check the reply in GitHub under the expected account. Ask for another read from the first person's chat. If a write timed out, check GitHub before doing anything else. A draft or unverified URL is insufficient. If a tool is missing, compare with a normal web chat on the same account. [GitHub app availability varies](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt).

## Scope and checks

This release adapts [Slate 0.6.0](https://github.com/kingsframe/slate/releases/tag/v0.6.0) for the browser. It covers feature decisions, revisions, implementation handoffs, previews, catch-up, triage and ordinary GitHub issue discussions. Each action depends on the host's tools. Local Git checkouts, saved local notes, formal plan publication, release verification and telemetry remain outside the web plugin.

The [skill](plugin/skills/slate/SKILL.md) contains the workflow. Its [manifest](plugin/.codex-plugin/plugin.json) uses OpenAI's [supported compatibility format](https://developers.openai.com/plugins/build/plugins). The [GitHub app reference](plugin/.app.json) is an identifier. No credentials or repository data ship with the plugin.

The corrected ZIP has SHA-256 `a403df07d5eb922ca2d59de54e75ad4c54e3759ea8758fdf092a43deb60bb260`. The original `web-v0.6.0` tag records the initial source. Build the corrected ZIP from the updated `web/` directory on `main`.

For maintainers, run `python3 -B package.py` and `python3 -B -m unittest -v` in this directory. The eleven offline tests include manifest validation and archive readback. Local discovery uses a temporary Codex profile. ChatGPT web import and live GitHub actions inside shared Projects still need account-level verification.
