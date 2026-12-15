"""Chapter 3 demonstrations: Listing 3.1.

Generated from the chapter, so it matches the printed code.
Run it from the folder that contains demos/ and lib/:
    python demos/ch03_demo.py
"""


# ---- Listing 3.1 ----
GAMMA = 0.95

# state -> action -> list of (probability, next_state, reward)
MDP = {
    "draft": {
        "deploy": [(0.60, "done", 10), (0.40, "broken", -20)],
        "test": [(1.00, "tested", -1)],
    },
    "tested": {
        "deploy": [(0.95, "done", 10), (0.05, "broken", -20)],
    },
    "done": {},
    "broken": {},
}


def q_value(V, outcomes):
    return sum(p * (r + GAMMA * V[s]) for p, s, r in outcomes)


def value_iteration(mdp, tolerance=1e-6):
    V = {s: 0.0 for s in mdp}
    while True:
        delta = 0.0
        for s, actions in mdp.items():
            if actions:
                best = max(q_value(V, o) for o in actions.values())
                delta = max(delta, abs(best - V[s]))
                V[s] = best
        if delta < tolerance:
            return V


def greedy_policy(mdp, V):
    return {s: max(acts, key=lambda a: q_value(V, acts[a]))
            for s, acts in mdp.items() if acts}


V = value_iteration(MDP)
print({s: round(v, 2) for s, v in V.items()})
print(greedy_policy(MDP, V))
