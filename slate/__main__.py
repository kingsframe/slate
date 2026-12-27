"""Run with python3 -m slate from the repository root."""
import argparse
import json
import sqlite3
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import github, note, telemetry
from .core import (MEASUREMENTS, due_at, evaluate, make_plan, plan_body, result_body,
                   timestamp, validate, verify)

PACKAGE = Path(__file__).resolve().parent
EXAMPLES = PACKAGE.parent / "examples"
HAS_CENTAUR = (PACKAGE / "centaur.py").is_file()
HAS_OLLAMA = (PACKAGE / "ollama.py").is_file()


def load(path):
    with open(path, encoding="utf-8") as stream:
        data = json.load(stream)
    if not isinstance(data, dict):
        raise ValueError(f"expected a JSON object in {path}")
    return data


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and load(path) == obj:
        return
    with path.open("x", encoding="utf-8") as stream:
        json.dump(obj, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.write("\n")


def demo():
    plan = make_plan(load(EXAMPLES / "project.json"), load(EXAMPLES / "draft.json"))
    print("OFFLINE DEMO · synthetic issue, scripted proposal, no network\n")
    print(plan_body(plan).split("<details>")[0].rstrip())
    released = {"at": "2026-10-01T00:00:00Z", "pr": 45, "evidence": "demo v1",
                "plan_issue": 43}
    outcome = evaluate(plan, released["at"], load(EXAMPLES / "sample.json"))
    print("\nSimulating delivery and 30 days of observation.\n")
    print(result_body(plan, released, outcome))


def parse():
    parser = argparse.ArgumentParser(prog="python3 -m slate", description="Slate · plan and verify one change")
    subs = parser.add_subparsers(dest="op", required=True)
    note.register(subs)
    telemetry.register(subs)
    subs.add_parser("demo", help="run a synthetic case without credentials")
    p = subs.add_parser("plan", help="draft a plan without writing to GitHub")
    p.add_argument("project")
    p.add_argument("--github", action="store_true", help="read report from project.issue")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--draft", help="use a local JSON proposal")
    p.set_defaults(centaur=False, ollama=None)
    if HAS_OLLAMA:
        group.add_argument("--ollama", metavar="MODEL", help="use an installed local Ollama model")
    if HAS_CENTAUR:
        group.add_argument("--centaur", action="store_true", help="request an agent turn")
    p.add_argument("--out", type=Path, default=Path(".slate/plan.json"))
    p = subs.add_parser("publish", help="create or reuse a GitHub plan issue")
    p.add_argument("plan")
    p = subs.add_parser("check", help="validate the report and published plan revision")
    p.add_argument("issue", help="original OWNER/REPO#NUMBER")
    p.add_argument("--plan-issue", required=True, type=int)
    p.add_argument("--owner", help="expected contact, required for historical approval checks")
    p.add_argument("--plan-id", help="require this exact revision ID")
    p.add_argument("--out", type=Path, help="optional local copy of the verified plan")
    p = subs.add_parser("release", help="check plan and merged PR, then record a deployment")
    p.add_argument("plan")
    p.add_argument("--plan-issue", type=int, required=True)
    p.add_argument("--pr", type=int, required=True)
    p.add_argument("--at", required=True, help="deployment timestamp with timezone")
    p.add_argument("--evidence", required=True, help="deployment URL or reference")
    p.set_defaults(centaur=False)
    if HAS_CENTAUR:
        p.add_argument("--centaur", action="store_true", help="start durable review timer")
    p.add_argument("--out", type=Path, default=Path(".slate/release.json"))
    p.add_argument("--record", action="store_true", help="publish recovery receipt on original issue")
    p = subs.add_parser("restore", help="recover from your GitHub receipt")
    p.add_argument("issue")
    p.add_argument("--comment", type=int, required=True)
    p.add_argument("--out", type=Path, default=Path(".slate/release.json"))
    p = subs.add_parser("observe", help="evaluate a measurement")
    p.add_argument("release")
    p.add_argument("sample")
    p.add_argument("--post", action="store_true", help="post result on original GitHub issue")
    return parser.parse_args()


def main(args):
    if args.op == "note":
        return note.run(args)
    if args.op == "telemetry":
        return telemetry.manage(args)
    try:
        return workflow(args)
    except (KeyError, TypeError, ValueError, OSError, RuntimeError, OverflowError,
            subprocess.SubprocessError):
        if (args.op in {"check", "release", "publish"}
                or (args.op == "plan" and args.github)
                or (args.op == "observe" and args.post)):
            telemetry.record("workflow_failed")
        raise


def workflow(args):
    if args.op == "demo":
        return demo()
    if args.op == "plan":
        project = load(args.project)
        if args.github:
            project = github.capture(project)
        known = MEASUREMENTS.intersection(project)
        if known and known != MEASUREMENTS:
            print("Engineering plan only. Missing measurement fields:",
                  ", ".join(sorted(MEASUREMENTS - known)), file=sys.stderr)
            project = {k: v for k, v in project.items() if k not in MEASUREMENTS}
        validate(project)
        if args.centaur:
            from . import centaur
            run = centaur.start({"op": "plan", "project": project})
            print("Centaur run:", run, file=sys.stderr)
            output = centaur.wait(run)
            plan = make_plan(project, output["draft"])
        elif args.ollama:
            from . import ollama
            plan = make_plan(project, ollama.draft(project, args.ollama))
        else:
            plan = make_plan(project, load(args.draft))
        save(args.out, plan)
        print(plan_body(plan))
        if args.github:
            telemetry.record("plan_created", project["issue"], revision=plan["id"])
    elif args.op == "publish":
        plan = load(args.plan)
        print(github.publish(plan))
        telemetry.record("plan_created", plan["project"]["issue"], revision=plan["id"])
    elif args.op == "check":
        plan, url = github.check_work(args.issue, args.plan_issue, args.owner)
        if args.plan_id is not None and plan["id"] != args.plan_id:
            raise ValueError("unexpected plan revision")
        if args.out:
            save(args.out, plan)
        result = {"id": plan["id"], "draft": plan["draft"]}
        if "format_version" not in plan and url:
            result["approval"] = url
            telemetry.record("plan_approved", args.issue, revision=plan["id"])
        print(json.dumps(result))
    elif args.op == "restore":
        save(args.out, github.restore(args.issue, args.comment))
        print("Restored", args.out)
    elif args.op == "release":
        plan = load(args.plan)
        verify(plan)
        record = github.release(plan, args.plan_issue, args.pr, args.at, args.evidence)
        params = {"op": "review", "plan": plan, "release": record}
        run = None
        if args.centaur and "metric" in plan["project"]:
            from . import centaur
            run = centaur.start(params)
        state = {**params, "run": run}
        save(args.out, state)
        if args.record:
            print("Receipt:", github.record_release(state))
        telemetry.record("release_recorded", plan["project"]["issue"], revision=plan["id"])
        if "metric" in plan["project"]:
            print("Review due:", due_at(plan, args.at).isoformat())
        else:
            print("Release recorded without measurement or review timer.")
        print("Plan ID:", plan["id"])
        if run:
            print("Centaur run:", run)
    else:
        state = load(args.release)
        plan, record = state["plan"], state["release"]
        sample = load(args.sample)
        result = evaluate(plan, record["at"], sample)
        if timestamp(sample["observed_at"]) > datetime.now(timezone.utc):
            raise ValueError("observation cannot be in the future")
        if not args.post or state["run"]:
            github.verify_release(plan, record, state["run"])
        if state["run"]:
            if not HAS_CENTAUR:
                raise ValueError("this record requires the optional Centaur integration")
            from . import centaur
            if centaur.observe(state["run"], sample) != result:
                raise ValueError("Centaur result differs from local evaluation")
        body = result_body(plan, record, result)
        if args.post:
            url = github.post(plan, record, body, run=state["run"])
            print(body, url, sep="\n")
            telemetry.record("outcome_reviewed", plan["project"]["issue"], revision=plan["id"])
        else:
            print(body)


if __name__ == "__main__":
    try:
        main(parse())
    except (KeyError, TypeError, ValueError, AttributeError, OSError, RuntimeError, OverflowError,
            subprocess.SubprocessError, sqlite3.Error) as exc:
        sys.exit(f"slate: {exc}")
