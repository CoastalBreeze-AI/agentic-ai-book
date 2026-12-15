"""Chapter 7 demonstrations: Listings 7.1, 7.2, 7.3.

Generated from the chapter, so it matches the printed code.
Run it from the folder that contains demos/ and lib/:
    python demos/ch07_demo.py
"""
import os
import sys

# Make lib, beside this folder, importable.
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")
sys.path.insert(0, LIB)

from agent import *
from ch07 import *


# ---- Listing 7.1 ----
history = [{"role": "user", "content": "Fix the failing test."}]
for number in range(1, 7):
    history.append({"role": "assistant", "content": "",
                    "tool_calls": [{"id": f"c{number}", "name": "read_file",
                                    "args": {"path": f"f{number}.py"}}]})
    history.append({"role": "tool", "tool_call_id": f"c{number}",
                    "content": "x" * 2000, "is_error": False})

cleared = compact(history, budget=2000, clearable={"read_file"})
summarized = compact(history, budget=800, clearable={"read_file"},
                     summarize=lambda old: f"Read {len(old) // 2} files.")
print("Original:", estimate_tokens(history), "tokens,", len(history), "messages")
print("Cleared:", estimate_tokens(cleared), "tokens,", len(cleared), "messages")
print("Summarized:", estimate_tokens(summarized), "tokens,",
      len(summarized), "messages")
print(summarized[0]["content"])


# ---- Listing 7.2 ----
for name, rank in [("BM25", rank_bm25), ("Vector", rank_vector),
                   ("Hybrid", rank_hybrid)]:
    one, three = (recall_at_k(rank, LABELED, DOCS, c) for c in (1, 3))
    print(f"{name}: recall@1 = {one:.2f}, recall@3 = {three:.2f}")


# ---- Listing 7.3 ----
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "memory.json"
    now = [1_000_000.0]
    clock = lambda: now[0]

    store = MemoryStore(path, clock=clock)
    store.remember("Deploys happen on Fridays.", importance=8)
    store.remember("The team prefers short commit messages.")

    now[0] += 10 * DAY
    store.remember("Deploys now happen on Tuesdays.", importance=8, replaces=1)
    store.remember("Deploys need two approvals.", importance=10)

    now[0] += 5 * DAY
    # A later session.
    reopened = MemoryStore(path, clock=clock)
    print(reopened.recall("When do deploys happen?"))
    print(reopened.recall("commit message style"))
    print(reopened.recall("the office wifi password"))
