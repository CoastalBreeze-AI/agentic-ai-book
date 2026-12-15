"""Chapter 9 demonstrations: Listings 9.1, 9.2, 9.3, 9.4.

Generated from the chapter, so it matches the printed code.
Run it from the folder that contains demos/ and lib/:
    python demos/ch09_demo.py
"""
import os
import sys

# Make lib, beside this folder, importable.
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")
sys.path.insert(0, LIB)

from agent import *
from ch09 import *


# ---- Listing 9.1 ----
read_report = Tool("read_report", "Read a report.",
                   {"type": "object", "required": ["name"],
                    "properties": {"name": {"type": "string"}}},
                   lambda name: REPORTS[name])
worker_scripts = iter([
    [use(1, "read_report", name="q1"), say("Q1 revenue rose 4%.")],
    [use(1, "read_report", name="q2"), say("Q2 revenue rose 6%.")],
])
delegate = delegate_tool(lambda: ScriptedModel(next(worker_scripts)),
                         {"read_report": read_report}, budget, log=log)
lead = ScriptedModel([
    use(1, "delegate", brief="Read report q1. Give revenue growth in a sentence."),
    use(2, "delegate", brief="Read report q2. Give revenue growth in a sentence."),
    say("Growth improved from 4% to 6%."),
])
run = run_agent(MeteredModel(lead, budget), "Compare revenue growth.",
                {"delegate": delegate})
size = lambda result: len(json.dumps(result.messages))
print(run.status, "|", run.answer)
print("Lead context:", size(run), "| Subagent contexts:", [size(r) for r in log])
print("Budget used:", budget.used, "of", budget.max_tokens)
print("Caveats seen by subagents:", all("Note:" in json.dumps(r.messages) for r in log))
print("Caveats seen by lead:", "Note:" in json.dumps(run.messages))


# ---- Listing 9.2 ----
scripts = {
    "q1": [say("Q1 grew 4%.")],
    "q2": [say("Q2 grew 6%.")],
    "q3": [PermanentModelError("The provider rejected the request.")],
    "compare": [say("Growth rose from 4% to 6%.")],
    "outlook": [say("This is never used.")],
}
plan = [
    Task("q1", "Find Q1 growth."),
    Task("q2", "Find Q2 growth."),
    Task("q3", "Find Q3 growth."),
    Task("compare", "Compare Q1 and Q2.", needs=["q1", "q2"]),
    Task("outlook", "Write an outlook.", needs=["compare", "q3"]),
]
runner = agent_runner(lambda task: ScriptedModel(scripts[task.id]), {},
                      Budget(10_000))
for task_id, result in sorted(run_plan(plan, runner).items()):
    print(f"{task_id}: {result.status} | {result.answer}")


# ---- Listing 9.3 ----
board = Board()
board.write("api_style", "snake_case", "lead", 0)
bob_saw, _ = board.read("api_style")
# Alice writes first.
board.write("api_style", "camelCase", "alice", bob_saw)
bob = ScriptedModel([
    use(1, "write_board", key="api_style", value="kebab-case",
        expected_version=bob_saw),
    use(2, "read_board", key="api_style"),
    use(3, "write_board", key="api_style", value="camelCase, as Alice chose",
        expected_version=2),
    say("Kept Alice's choice."),
])
run = run_agent(bob, "Set the API style.", board.tools("bob"))
for message in run.messages:
    if message["role"] == "tool":
        print(message["content"])
print(board.read("api_style"))
print(board.claim("fix-parser", "alice"), board.claim("fix-parser", "bob"))


# ---- Listing 9.4 ----
print("shared   n=1   n=3   n=5   n=9   n=51")
for shared in [0.0, 0.2, 0.5, 0.9]:
    row = [majority_accuracy(n, 0.7, shared) for n in [1, 3, 5, 9, 51]]
    print(f"{shared:6.1f}  " + "  ".join(f"{x:.3f}" for x in row))
