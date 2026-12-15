"""Chapter 5 demonstrations: Listing 5.5.

Generated from the chapter, so it matches the printed code.
Run it from the folder that contains demos/ and lib/:
    python demos/ch05_demo.py
"""
import os
import sys

# Make lib, beside this folder, importable.
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")
sys.path.insert(0, LIB)

from agent import *


# ---- Listing 5.5 ----
import tempfile


def call(number, name, **args):
    return ModelReply(tool_calls=[ToolCall(f"call_{number}", name, args)])


FIXED = "def add(a, b):\n    return a + b\n"
script = [
    call(1, "list_files"),
    call(2, "read_file", path="../secrets.txt"),
    call(3, "read_file", path="calc.py"),
    call(4, "run_tests"),
    call(5, "write_file", path="calc.py", content=FIXED),
    call(6, "run_tests"),
    ModelReply(text="Fixed add() in calc.py. All tests pass."),
]

with tempfile.TemporaryDirectory() as folder:
    project = Path(folder)
    (project / "calc.py").write_text("def add(a, b):\n    return a - b\n",
                                     encoding="utf-8")
    (project / "test_calc.py").write_text(
        "import unittest\nfrom calc import add\n\n"
        "class TestAdd(unittest.TestCase):\n"
        "    def test_add(self):\n"
        "        self.assertEqual(add(2, 3), 5)\n", encoding="utf-8")
    run = run_agent(ScriptedModel(script), "Fix the failing test.",
                    workspace_tools(project))

for message in run.messages:
    if message["role"] == "tool":
        print(message["content"].partition("\n")[0])
print(run.status, "after", run.steps, "steps:", run.answer)
