# Local notes and optional usage metrics

## Local feature note

Codex can save one plaintext file, `.slate/feature.md`, in your Git checkout. It contains your goal, decisions, checks, results and feedback. The helper checks Git ignores the file before saving and refuses tracked files. With permission it appends `/.slate/feature.md` to Git’s local `info/exclude`. That rule applies to linked worktrees. Each checkout has its own note.

An ignore rule keeps the file out of ordinary Git adds. It does not encrypt it or prevent a forced add, backups or access by other local tools. Codex reads the note into model context on resume. Keep secrets and raw data out. Delete the file to forget the saved plan in that checkout. Uninstalling Slate or resetting telemetry leaves it in place.

Local note commands send no Slate telemetry, even with metrics enabled. Without permission for a needed exclude or when storage is unsafe, work continues in chat. A stale save requires another read and reconciliation. A saved decision cannot authorize new work.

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
