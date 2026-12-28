# Slate Web · 0.6.0-web.1

This prerelease adapts Slate 0.6's feature planning and GitHub discussion workflows to ChatGPT web. Start with one ordinary issue and two people. Each person can review the discussion independently. Only the text they choose to post belongs in GitHub.

Download the named plugin ZIP from the release assets. GitHub’s automatic source archive contains the repository and cannot be imported as a plugin. No local Slate installation is needed.

## Set up one pair

1. Choose a private test repository with Issues enabled and no sensitive material. Check who has access on GitHub. Create a separate invite-only shared ChatGPT Project for each pair. The two services manage membership separately.
2. Each person opens **Plugins → Add ZIP file** on ChatGPT web if available. Choose [slate-web-0.6.0-web.1.zip](https://github.com/kingsframe/slate/releases/download/v0.6.0-web.1/slate-web-0.6.0-web.1.zip). Review the skill and GitHub dependency. Each person connects [GitHub](https://chatgpt.com/plugins/github) with their own account and verifies access to the test repository. Personal imports are copies. [OpenAI's import guide](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt) explains availability and updates.
3. In **Project settings → Instructions**, add the line below after replacing the example with the pair's repository. In a new Project chat, select **Slate Web** from the plugin picker or mention it by name. If GitHub needs to be selected separately, use the **+** menu.

   > Repository for this Project only = owner/repository

**If import or plugin selection is unavailable**, use [Project-instructions.txt](https://github.com/kingsframe/slate/releases/download/v0.6.0-web.1/Project-instructions.txt) instead of the one-line setting. Replace the first line's repository, then paste the complete text into Project instructions. Choose GitHub for live requests. This gives the chat the same workflow without installing the plugin. It cannot enable an unavailable action.

**Privacy.** Project instructions guide the assistant. They do not enforce repository permissions. [Project members can read the shared conversations](https://help.openai.com/en/articles/10169521-projects-in-chatgpt). Think through private feedback in a separate private chat with the issue URL. Everyone with repository access can read a posted issue or comment. Nothing here automatically copies chats, wakes a second agent or retracts copies.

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

## For the maintainer

- This is a separate preview of the in-progress 0.6 workflow. Slate Web adapts discovery, decisions, reuse analysis, testable handoffs, report capture, issue triage, thread review, listing and ordinary feedback. Local checkouts, private local notes, automated builds, formal plan publication, release validation and telemetry stay outside this package.
- [The skill](plugin/skills/slate/SKILL.md) contains the behavior. [The manifest](plugin/.codex-plugin/plugin.json) uses OpenAI's [supported compatibility format](https://developers.openai.com/plugins/build/plugins). [The app reference](plugin/.app.json) matches the installed official GitHub plugin. It is an app identifier, with no token or repository data. All live operations depend on the host's tools. Duplicate checks are best effort. Avoid concurrent submissions.
- Run `python3 -B package.py` and `python3 -B -m unittest -v` in this directory to regenerate and check both deliverables. Python is only for maintainers. The ZIP contains four files, with no executable helper.
- The package passed offline checks and local plugin discovery. Simulations covered planning, unavailable issue commenting, recovery after a timeout and a repository mismatch. Personal web import and authenticated actions inside a shared Project remain unverified. Keep those checks separate from the local results.
