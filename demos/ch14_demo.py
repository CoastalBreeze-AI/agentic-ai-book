"""Chapter 14 demonstrations: Listings 14.1, 14.2, 14.3.

Generated from the chapter, so it matches the printed code.
Run it from the folder that contains demos/ and lib/:
    python demos/ch14_demo.py
"""
import os
import sys

# Make lib, beside this folder, importable.
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")
sys.path.insert(0, LIB)

from agent import *
from ch14 import *


# ---- Listing 14.1 ----
scenarios = {"right the first time": sequence(GOOD),
             "right on the second try": sequence(BAD, GOOD),
             "never right": sequence(BAD, BAD)}
for name, make_model in scenarios.items():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
        (Path(root) / "calc.py").write_text(CODE)
        (Path(root) / "test_calc.py").write_text(TEST)
        outcome, log = blueprint(root, "Fix add() in calc.py.", make_model)
    print(f"{name:24} {outcome:20} {' > '.join(log)}")


# ---- Listing 14.2 ----
print("Share of positive results that are true:")
for prior in (0.5, 0.1, 0.01):
    print(f"  Prior {prior:>4.0%} of hypotheses true: "
          f"{positive_predictive_value(prior):.0%}")

ledger = Ledger()
ledger.propose("A", "Drug A improves cell survival.")
ledger.propose("B", "Drug B improves cell survival.")
ledger.add_evidence("A", "literature", "supports", by="agent")
ledger.add_evidence("A", "computational", "supports", by="agent")
ledger.add_evidence("B", "computational", "supports", by="agent")
try:
    ledger.add_evidence("B", "experiment", "supports", by="agent")
except PermissionError as error:
    print("Refused:", error)
ledger.add_evidence("A", "experiment", "supports", by="lab technician")
ledger.add_evidence("B", "experiment", "contradicts", by="lab technician")
for key, claim in ledger.claims.items():
    print(f"{claim.text:32} {ledger.level(key)}")


# ---- Listing 14.3 ----
print("LLM alone:", max(usefulness, key=usefulness.get))
print("With feasibility:", choose_skill(usefulness, feasibility))

for command in [{"position": 0.0, "target": 0.5, "speed": 0.2},
                {"position": 0.0, "target": 0.5, "speed": 3.0},
                {"position": 0.5, "target": 1.0, "speed": 0.2},
                {"position": 0.5, "target": 1.5, "speed": 0.2},
                {"position": 0.5, "target": 0.7, "speed": float("nan")}]:
    print(command, "->", safety_filter(command)[1])
print("Plan 0.5 s old:", watchdog(0.5), "| Plan 5 s old:", watchdog(5.0))
