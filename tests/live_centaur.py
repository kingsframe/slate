"""Explicit opt-in smoke test. Uses one model turn and creates two Centaur runs."""
from datetime import datetime, timedelta, timezone
import time
import uuid

from slate import centaur
from slate.__main__ import EXAMPLES, load
from slate.core import evaluate, make_plan


def smoke():
    # A unique synthetic issue avoids reusing a previous run from a different build.
    project = load(EXAMPLES / "project.json")
    project["issue"] = f"demo/fund-admin#{uuid.uuid4().int % 100000000 + 1}"
    project["window_hours"] = 1
    run = centaur.start({"op": "plan", "project": project})
    print("Agent run:", run, flush=True)
    plan = centaur.wait(run)
    if plan != make_plan(project, plan["draft"]):
        raise RuntimeError("planning round trip changed approved inputs")
    now = datetime.now(timezone.utc)
    at = (now - timedelta(hours=1) + timedelta(seconds=30)).isoformat()
    run = centaur.start({"op": "review", "plan": plan, "release": {"at": at}})
    print("Review run:", run, flush=True)
    # Allow the review sandbox to reach its event wait before sending the fixture.
    time.sleep(40)
    sample = {**load(EXAMPLES / "sample.json"), "plan_id": plan["id"],
              "observed_at": datetime.now(timezone.utc).isoformat()}
    if centaur.observe(run, sample) != evaluate(plan, at, sample):
        raise RuntimeError("review result differs from the reference calculation")
    print("PASS: Centaur returned a draft and evaluated the synthetic observation.")


if __name__ == "__main__":
    smoke()
