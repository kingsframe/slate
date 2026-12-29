# Slate privacy

## Slate Feature Planner

The [planner privacy policy](planner/plugin/PRIVACY.md) covers both the OpenAI and Claude ZIPs. Planning uses the host conversation. These packages contain no telemetry, backend or private note store. [Get help](planner/plugin/SUPPORT.md).

## Slate Web

The separate [Slate Web personal plugin](web/README.md) declares GitHub as a required app. The assistant may retrieve issue content and comments and may send the text of requested posts using the connected account where the host permits. Project members may see drafts. GitHub readers may see posts and the account that made them. Removing the plugin leaves chat history and existing posts under the host and repository's retention controls. Slate Web has no bundled analytics, local note store or Kingsframe backend.

## Native Slate

The following sections describe the Python helper bundled with the native plugins and project installations.

## Local feature note

Codex can save one plaintext file, `.slate/feature.md`, in your Git checkout. A plan requested in chat stays in chat, even if someone else will build it. Asking for a document permits that document alone.

For permitted progress, describe who acts, where they start, who receives the action and what changes. Record the constraint behind a choice, check IDs, evidence, open questions and feedback. Keep the assignment, next authorized action and any explicit stop separate from recommendations. One outcome is active. Earlier revisions and features can remain below it. Older notes work without migration.

The helper refuses tracked files and requires Git to ignore the note before saving it. Only with separate permission can it append `/.slate/feature.md` to Git’s local `info/exclude`. That rule applies to linked worktrees. Each checkout has its own note. The helper writes replacements with private file permissions and rejects a stale version. Slate rereads and reconciles intervening changes before saving.

An ignore rule keeps the file out of ordinary Git adds. It does not encrypt it or prevent a forced add, backups or access by other local tools. Codex reads the note into model context on resume. Keep secrets and raw data out. Delete the file to forget the saved plan in that checkout. Uninstalling Slate or resetting telemetry leaves it in place.

Local note commands send no Slate telemetry, even with metrics enabled. If you decline storage or the note is unsafe or unavailable, work continues in chat. A fresh session may need the assignment again. A status request leaves the note alone. On explicit continuation, Slate checks the current state against surviving evidence. A milestone marked ready to try can still have unfinished work. A saved decision cannot authorize new work. Slate starts no background worker and sends no automatic cross-session messages.

When comparing components, Slate starts with local evidence. Public searches use generic terms. Keep private inputs, project code, notes and account details out of queries. An offline comparison stays local. A research request alone gives no permission to install a service, upload data or change an account.

## Issue plans and reporting

Ordinary investigation and engineering do not require tracker writes or a stored plan. Explicit plan publication includes the original report, proposed change, checks and any supplied contact or complete measurement group. A requested receipt includes deployment evidence and any timer ID. Check the audience and omit secrets. A request to build from an existing issue alone permits no additional publication. The helper stores no conversation history.

## Usage metrics

**Off by default.** A preview stays in chat. Slate collects no usage events until you opt in. Your choice applies to all Slate projects and both assistants under this OS account.

## Controls

Run these from a trusted Slate checkout. For a plugin install, replace `python3 -m slate` with `python3 -IB "/absolute/path/to/installed/slate"`. Ask Slate for its installed path. For a project copy use `python3 .slate-tools`.

| Command | Effect |
| --- | --- |
| `python3 -m slate telemetry status` | Show the mode and delivery counts |
| `python3 -m slate telemetry local` | Keep new events on this machine only |
| `python3 -m slate telemetry inspect` | Print saved events as JSON lines |
| `python3 -m slate telemetry off` | Stop collection and retain local history |
| `python3 -m slate telemetry reset` | Turn off and erase local history and identifiers |

Set `DO_NOT_TRACK=1` or `SLATE_NO_TELEMETRY=1` to suspend collection. A nonempty `CI` also suspends it. Close concurrent runs before resetting. Local events remain in `~/.local/state/slate/telemetry.sqlite3` until reset, including after plugin removal.

## Optional PostHog forwarding

Only use a project you trust. Supply its **project token** through the `SLATE_POSTHOG_PROJECT_TOKEN` environment variable in the shell running Slate. Never paste tokens into chat. To explicitly enable forwarding, run `python3 -m slate telemetry posthog --region us` or choose `eu`.

This sends the setup event and new events to that region of PostHog Cloud over HTTPS. Slate stores a token fingerprint. Missing or changed tokens suspend forwarding. A mode or project change creates new identifiers. Past events stay local. Failed sends are counted locally and never retried. PostHog receives connection metadata such as IP addresses. Slate disables GeoIP enrichment and person profiles. Project admins control access, retention and deletion of received data. Local reset cannot delete remote copies.

## Event contents

Events carry time, Slate version, assistant, trigger (user, agent or unknown), a random installation ID and, when applicable, a problem ID derived from the issue reference with a local secret. These IDs allow repeat use to be linked. The capture timer measures seconds from starting a filing request to recording the issue.

- `setup_completed` records telemetry setup. It cannot count installations that never opt in.
- `problem_captured`, `triage_completed`, `implementation_started` and `decision_recorded` rely on the assistant following the workflow.
- `plan_created`, `release_recorded` and `outcome_reviewed` reflect completed CLI operations. Review counts only after posting. Only explicit verification of a historical owner approval can record `plan_approved`. Ordinary plan validation never emits it.
- `workflow_failed` counts unsuccessful workflow commands, including blocked historical checks, without error text.
- `feedback` accepts a fixed question and a yes/no answer. Use `python3 -m slate telemetry feedback --help` for options.

Slate excludes prompts, code, issue contents, repository names, logins and business measurements from telemetry. GitHub actions and model requests have their own data flows.
