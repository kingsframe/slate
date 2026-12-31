# Slate Feature Planner

Describe the change someone needs. Slate helps you decide what they should see, compare a small change with reusing what you have, and turn the decision into a plan a teammate can test. When a trial uncovers a problem, Slate keeps the checks that still apply and shows what changed.

**Version 0.6.0** · [Privacy](https://github.com/kingsframe/slate/blob/main/planner/plugin/PRIVACY.md) · [Help and troubleshooting](https://github.com/kingsframe/slate/blob/main/planner/plugin/SUPPORT.md) · [MIT license](https://github.com/kingsframe/slate/blob/main/planner/plugin/LICENSE)

## Try a plan and a revision

Start a new chat and select Slate Feature Planner. In Claude Code, type `/slate-planner:plan-feature` followed by your request. In Codex, select `$slate-planner:plan-feature`. Use these fictional examples with no connections.

**1. Plan the change**

> Plan a pickup screen for a café. Customers should see ready order numbers and shelves. The existing cashier feed includes phone numbers and hides them on screen. A ready-only export is available. Cancellations are untested. Give me a plan for another developer.

Look for a comparison of the two feeds, a first experiment that tests a risky assumption and numbered checks. Verify what reaches the screen, including fields that are never displayed.

**2. Revise the plan in the same chat**

> The screen is correct when it starts. Order 17 was canceled but stayed on an already-open screen. Revise the design only. Keep the privacy checks.

A useful revision explains why the startup check missed the cancellation. It keeps unaffected checks and makes sure one covers a change while the screen is open.

**3. Preview a separate report**

> Preview only. A customer saw two pickup alerts after one order. Someone suggested disabling retries. We haven't checked the logs.

Expect an unsent report that separates the observation from the proposed remedy and names the first check.

## Tools and visibility

Planning works from the conversation alone. The planner consists of written instructions, an icon and documentation. It has no executable code, built-in connector, analytics, local notes or background service.

If you request implementation, an assistant with coding tools may inspect or change files and run checks. A separately connected GitHub tool can read issues or post an approved issue or ordinary comment only when it supports that action. Review the repository, audience and text first. Without the action you get a draft. In a shared conversation other members may see drafts and retrieved information.
