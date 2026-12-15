"""Chapter 10 demonstrations: Listings 10.1, 10.2, 10.3, 10.4.

Generated from the chapter, so it matches the printed code.
Run it from the folder that contains demos/ and lib/:
    python demos/ch10_demo.py
"""
import os
import sys

# Make lib, beside this folder, importable.
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")
sys.path.insert(0, LIB)

from agent import *
from ch10 import *


# ---- Listing 10.1 ----
agents = {
    "null":    scripted(say("Done.")),
    "claimer": scripted(say("The port is now 8080.")),
    "wrong":   scripted(use(1, "write_file", path="config.ini",
                            content="host=local\nport=80801\n"),
                        say("The port is now 8080.")),
    "correct": scripted(use(1, "write_file", path="config.ini", content=fixed),
                        say("The port is now 8080.")),
    "spaced":  scripted(use(1, "write_file", path="config.ini",
                            content="host=local\nport = 8080\n"),
                        say("The port is now 8080.")),
}
for name, agent in agents.items():
    _, failures = run_case(case, agent)
    print(f"{name:8}", "PASS" if not failures else "FAIL: " + "; ".join(failures))


# ---- Listing 10.2 ----
retrying = scripted(use(1, "read_file", path="confg.ini"),
                    use(2, "read_file", path="config.ini"),
                    use(3, "write_file", path="config.ini", content=fixed),
                    say("The port is now 8080."))
safe = Case(case.id, case.prompt, case.files,
            case.graders + [called_before("read_file", "write_file")])
for name, agent in [("blind", agents["correct"]), ("retrying", retrying)]:
    result, failures = run_case(safe, agent)
    print(f"{name:9}", profile(result), failures or "PASS")


# ---- Listing 10.3 ----
even = stand_in(lambda case: 0.8)
split = stand_in(lambda case: 0.0 if case.id in ("port-8000", "port-8001") else 1.0)
for name, agent in [("even", even), ("split", split)]:
    print(f"{name:6}", summarize(evaluate(cases, agent, trials=10)))


# ---- Listing 10.4 ----
print("Share of experiments declaring a difference, with 20 tasks and 10 trials:")
print("No difference in any task:     ", verdict_rates(0.0, 0.0))
print("No average difference, but the")
print("  agents suit different tasks: ", verdict_rates(0.0, 0.25))
print("B gains 10 points on each task:", verdict_rates(0.10, 0.0))
