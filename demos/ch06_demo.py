"""Chapter 6 demonstrations: Listings 6.1, 6.2, 6.3, 6.4, 6.5.

Generated from the chapter, so it matches the printed code.
Run it from the folder that contains demos/ and lib/:
    python demos/ch06_demo.py
"""
import os
import sys

# Make lib, beside this folder, importable.
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")
sys.path.insert(0, LIB)

from agent import *
from ch06 import *


# ---- Listing 6.1 ----
for attempt in (["go_a_b", "push_b_a"],
                ["open_door", "go_a_b"],
                ["open_door", "go_a_b", "push_b_a"]):
    print(attempt, "->", validate(START, GOAL, attempt, ROOMS)[1])


# ---- Listing 6.2 ----
print(decompose(["bring_box"], frozenset(START), ROOMS, METHODS))


# ---- Listing 6.3 ----
proposals = iter([["go_a_b", "push_b_a"],
                  ["open_door", "push_b_a"],
                  ["open_door", "go_a_b", "push_b_a"]])

result = plan_with_checks(
    propose=lambda feedback: next(proposals),
    check=lambda plan: validate(START, GOAL, plan, ROOMS))
print("Accepted:", result)


# ---- Listing 6.4 ----
for stale_cost in (1, 50):
    print(f"Cost of a stale action = {stale_cost}")
    for q in (0.01, 0.1, 0.3):
        cells = []
        for policy in ("always", "on_failure", "never"):
            rate, cost = simulate(policy, q, stale_cost)
            cells.append(f"{policy}: {rate:.0%}, {cost:.0f} per success")
        print(f"  q={q}: " + " | ".join(cells))


# ---- Listing 6.5 ----
tracker = PlanTracker()
script = [
    planned(1, ("Reproduce the bug", "in_progress"), ("Fix it", "pending")),
    planned(2, ("Reproduce the bug", "done"), ("Fix it", "in_progress")),
    ModelReply(text="I fixed the bug."),
]
run = run_agent(ScriptedModel(script), "Fix the bug.",
                {"update_plan": tracker.tool()})
print(run.status, "| claimed:", run.answer)
print("Unfinished steps:", tracker.unfinished())
