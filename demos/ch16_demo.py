"""Chapter 16 demonstrations: Listings 16.1, 16.2.

Generated from the chapter, so it matches the printed code.
Run it from the folder that contains demos/ and lib/:
    python demos/ch16_demo.py
"""
import os
import sys

# Make lib, beside this folder, importable.
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")
sys.path.insert(0, LIB)

from ch16 import *


# ---- Listing 16.1 ----
print("Chance a whole run succeeds, with 99% per step:")
for steps in (10, 100, 1000):
    print(f"  {steps:5} steps: alone {chain_success(steps, 0.99):7.1%}, "
          f"with a 90% checker {with_verifier(steps, 0.99, 0.9):7.1%}, "
          f"with a 99.9% checker {with_verifier(steps, 0.99, 0.999):7.1%}")
print("Per-step success needed for a 99% run:")
for steps in (10, 100, 1000):
    print(f"  {steps:5} steps: {needed_step_success(steps, 0.99):.5%}")
print("People called per 1,000-step run, with a 90% checker:",
      round(expected_interventions(1000, 0.99, 0.9), 1))


# ---- Listing 16.2 ----
user = mint(ROOT, "ana-agent-2026")
agent = attenuate(user, "amount <= 50")
subagent = attenuate(agent, "store == books.example")
subagent = attenuate(subagent, "expires <= 1893456000")
print("Buy a book for $30:", verify(ROOT, subagent, {"amount": 30, "store": "books.example", "expires": now}))
print("Buy a book for $90:", verify(ROOT, subagent, {"amount": 90, "store": "books.example", "expires": now}))
print("Another store:", verify(ROOT, subagent, {"amount": 30, "store": "evil.example", "expires": now}))
print("Too late:", verify(ROOT, subagent, {"amount": 30, "store": "books.example", "expires": 1900000000}))
stripped = {**subagent, "caveats": subagent["caveats"][:1]}
print("Caveats removed:", verify(ROOT, stripped, {"amount": 30, "store": "evil.example", "expires": now}))
forged = attenuate(mint(b"guessed key", "ana-agent-2026"), "amount <= 5000")
print("Forged token:", verify(ROOT, forged, {"amount": 90, "store": "books.example", "expires": now}))
