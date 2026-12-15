"""Chapter 15 demonstrations: Listings 15.1, 15.2, 15.3.

Generated from the chapter, so it matches the printed code.
Run it from the folder that contains demos/ and lib/:
    python demos/ch15_demo.py
"""
import os
import sys

# Make lib, beside this folder, importable.
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")
sys.path.insert(0, LIB)

from ch15 import *


# ---- Listing 15.1 ----
log = AuditLog()
log.append("refund-agent v3", "customer 4417", "refund $40", "policy: under $100")
log.append("refund-agent v3", "customer 4417", "refund $900", "reviewer: j.ortiz")
log.append("refund-agent v3", "customer 8120", "refund $25", "policy: under $100")
print("Intact, first break:", log.first_break())
log.records[1]["body"]["authorized_by"] = "policy: under $100"
print("After tampering, first break:", log.first_break())


# ---- Listing 15.2 ----
result = paired_audit(stand_in_screener)
print(f"Selection rates: A {result['rate_a']:.2f}, B {result['rate_b']:.2f}")
print(f"Impact ratio: {result['ratio']:.2f} "
      f"({'below' if result['ratio'] < 0.8 else 'above'} the four-fifths threshold)")
print(f"Changed decisions: {result['flips_toward_a']} favored A, "
      f"{result['flips_toward_b']} favored B")


# ---- Listing 15.3 ----
backups = Store("backups", erasable=False)
memory.add("ana", "Prefers morning meetings.")
traces.add("ana", "read_file notes/ana.txt")
traces.add("ben", "read_file notes/ben.txt")
cache.add("ana", "Summary of Ana's request.")
backups.add("ana", "Nightly snapshot containing Ana's memory.")
stores = [memory, traces, cache, backups]
print("Access request:", export(stores, "ana"))
print("Erasure:", erase_person(stores, "ana"))
print("Left about Ana:", export(stores, "ana"))
print("Ben untouched:", export(stores, "ben"))
