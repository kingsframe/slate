"""Centaur overlay. Keep GitHub write credentials outside the agent sandbox."""
import json

from slate.core import due_at, evaluate, make_plan, prompt

WORKFLOW_NAME = "slate_cycle"
WORKFLOW_STARTERS = {"admin", "console"}


async def handler(params, ctx):
    if params["op"] == "plan":
        project = params["project"]
        reply = await ctx.agent_turn(prompt(project), max_duration_ms=180000)
        if reply.get("status") != "completed":
            raise RuntimeError("planning agent did not complete")
        return make_plan(project, json.loads(reply["result_text"]))

    if params["op"] != "review":
        raise ValueError("expected plan or review")
    plan, release = params["plan"], params["release"]
    due = due_at(plan, release["at"])
    await ctx.sleep_until("observation-window", due)
    sample = await ctx.wait_for_event("measurement", "slate.observed", ctx.run_id)
    return evaluate(plan, release["at"], sample)
