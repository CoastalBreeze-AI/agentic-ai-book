"""Chapter 11 demonstrations: Listings 11.1, 11.2, 11.3, 11.4, 11.5.

Generated from the chapter, so it matches the printed code.
Run it from the folder that contains demos/ and lib/:
    python demos/ch11_demo.py
"""
import os
import sys

# Make lib, beside this folder, importable.
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")
sys.path.insert(0, LIB)

from agent import *
from ch11 import *


# ---- Listing 11.1 ----
lookup = Tool("lookup", "Finds an order.", {"type": "object", "properties": {
    "order": {"type": "string"}}, "required": ["order"]},
    lambda order: f"Order {order}: shipped.")


carrier = Tool("track", "Tracks a parcel.", {"type": "object", "properties": {}}, broken)
script = [use(1, "lookup", order="A7"), use(2, "track"),
          say("Order A7 shipped, but tracking is unavailable.")]
traced_run(ScriptedModel(script), "Where is order A7?",
           {"lookup": lookup, "track": carrier}, tracer)
print_tree(tracer)


# ---- Listing 11.2 ----
for label, args in [
        ("Restart from scratch, crash before answering", (False, "before answering")),
        ("Journal, crash before answering", (True, "before answering")),
        ("Journal, crash just after paying", (True, "after paying")),
        ("Journal and key, crash just after paying", (True, "after paying", True))]:
    status, charges = trial(*args)
    print(f"{label:46} {status}, {charges} charge(s)")


# ---- Listing 11.3 ----
bucket = TokenBucket(rate=10, capacity=5, clock=clock)
limited = LimitedModel(ScriptedModel([say("ok")] * 20), bucket, sleep=clock.sleep)
for _ in range(20):
    limited.complete("", [], [])
print(f"20 calls at 10 per second, after a burst of 5: {clock.now:.1f} seconds")

down = ScriptedModel([TransientModelError("503")])
backup = FallbackModel(down, ScriptedModel([say("From the backup.")]))
print(backup.complete("", [], []).text)


# ---- Listing 11.4 ----
plain = run_cost()
print(f"20-step run: ${plain:.3f} plain, ${cached:.3f} cached "
      f"({1 - cached / plain:.0%} less)")

strong = cached
cheap = strong / 5
print("Design              Success  Per run  Per success  Per task, $1 failure")
options = [("Strong model alone", strong, 0.90)]
for escalated, success in [(0.1, 0.70), (0.3, 0.85), (0.5, 0.90), (0.9, 0.90)]:
    options.append((f"Cascade, {escalated:.0%} up", cascade(cheap, strong, escalated),
                    success))
for name, cost, success in options:
    print(f"{name:20}{success:6.0%}   ${cost:.3f}   ${per_success(cost, success):.3f}"
          f"       ${per_task(cost, success, 1.00):.3f}")


# ---- Listing 11.5 ----
script = [use(1, "write_file", path="drafts/a.txt", content="x"),
          use(2, "write_file", path="notes.txt", content="y"),
          use(3, "write_file", path="site/index.html", content="z"),
          use(4, "run_tests"),
          say("Finished. The site update and the tests weren't allowed.")]
gate = ApprovalGate(policy, reviewer)
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
    result = run_agent(ScriptedModel(script), "Update the site.",
                       workspace_tools(root), approve=gate)
    print("Files written:", sorted(p.relative_to(root).as_posix()
                                   for p in Path(root).rglob("*") if p.is_file()))
for entry in gate.log:
    print(f"{entry['tool']:11} {entry['level']:5} allowed={entry['allowed']}")
print("Approval rate:", gate.approval_rate())
