"""Run one trip end to end in-process: no server, no API key, no LangSmith.

    TRIP_RANKER=heuristic python scripts/demo_offline.py

Uses the same graph as the Agent Server with an in-memory checkpointer, the
sample Lisbon plan and the offline heuristic ranker (set TRIP_RANKER=claude and
ANTHROPIC_API_KEY to have Claude rank instead). The README's sample run is this
script's output.
"""
import os

os.environ.setdefault("TRIP_RANKER", "heuristic")

from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402
from langgraph.types import Command  # noqa: E402

from trip_replanner.cli import load_plan, render  # noqa: E402
from trip_replanner.graph import build_graph  # noqa: E402

graph = build_graph(InMemorySaver())
cfg = {"configurable": {"thread_id": "demo"}}


def step(label, payload):
    print(f"\n$ {label}")
    graph.invoke(payload, cfg)
    snap = graph.get_state(cfg)
    render({"values": snap.values, "next": snap.next})
    for line in snap.values["log"][-2:]:
        print(f"  » {line}")


step("trip new", load_plan(None))
step("trip approve", Command(resume={"type": "approve"}))
step("trip delay flight 120 --at 07:40 --note \"we're starving\"",
     Command(resume={"type": "event", "event": {"kind": "delay", "item": "flight", "minutes": 120,
                                                 "at": "2026-10-14T07:40+01:00", "note": "we're starving"}}))
step("trip choose B", Command(resume={"type": "choose", "option_id": "B"}))
