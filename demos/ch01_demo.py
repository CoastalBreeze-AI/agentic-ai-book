"""Chapter 1 demonstrations: Listing 1.1.

Generated from the chapter, so it matches the printed code.
Run it from the folder that contains demos/ and lib/:
    python demos/ch01_demo.py
"""


# ---- Listing 1.1 ----
from collections import deque
from typing import NamedTuple


class Action(NamedTuple):
    name: str
    preconditions: frozenset
    add: frozenset
    delete: frozenset


def plan(initial, goal, actions):
    """Breadth-first search over states. Returns action names, or None."""
    start = frozenset(initial)
    frontier = deque([(start, [])])
    visited = {start}
    while frontier:
        state, steps = frontier.popleft()
        if goal <= state:
            return steps
        for action in actions:
            if action.preconditions <= state:
                next_state = (state - action.delete) | action.add
                if next_state not in visited:
                    visited.add(next_state)
                    frontier.append((next_state, steps + [action.name]))
    return None


def act(name, pre, add, delete):
    return Action(name, frozenset(pre), frozenset(add), frozenset(delete))


actions = [act("open_door", {"door_closed"}, {"door_open"}, {"door_closed"})]
for x, y in [("A", "B"), ("B", "A")]:
    actions.append(act(f"go({x},{y})",
                       {f"robot_in({x})", "door_open"},
                       {f"robot_in({y})"}, {f"robot_in({x})"}))
    actions.append(act(f"push(box,{x},{y})",
                       {f"robot_in({x})", f"box_in({x})", "door_open"},
                       {f"robot_in({y})", f"box_in({y})"},
                       {f"robot_in({x})", f"box_in({x})"}))

initial = {"robot_in(A)", "box_in(B)", "door_closed"}
goal = frozenset({"box_in(A)"})
print(plan(initial, goal, actions))
