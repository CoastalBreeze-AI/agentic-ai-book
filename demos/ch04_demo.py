"""Chapter 4 demonstrations: Listings 4.1, 4.2.

Generated from the chapter, so it matches the printed code.
Run it from the folder that contains demos/ and lib/:
    python demos/ch04_demo.py
Listing 4.1 needs NumPy.
"""


# ---- Listing 4.1 ----
import numpy as np


def softmax(x):
    exp = np.exp(x - x.max(axis=-1, keepdims=True))
    return exp / exp.sum(axis=-1, keepdims=True)


def attention(Q, K, V):
    d_k = K.shape[-1]
    weights = softmax(Q @ K.T / np.sqrt(d_k))
    return weights @ V, weights


# Invented 2-dimensional embeddings for three tokens.
tokens = ["tool", "failed", "banana"]
X = np.array([[2.0, 0.5], [1.8, 0.7], [-0.5, 2.0]])

output, weights = attention(X, X, X)
print(tokens)
print(np.round(weights, 2))


# ---- Listing 4.2 ----
import math


def probabilities(logits, temperature=1.0):
    scaled = {t: z / temperature for t, z in logits.items()}
    biggest = max(scaled.values())
    exps = {t: math.exp(z - biggest) for t, z in scaled.items()}
    total = sum(exps.values())
    return {t: e / total for t, e in exps.items()}


def top_p_filter(probs, p):
    kept, cumulative = {}, 0.0
    for token, prob in sorted(probs.items(), key=lambda kv: -kv[1]):
        kept[token] = prob
        cumulative += prob
        if cumulative >= p:
            break
    total = sum(kept.values())
    return {t: q / total for t, q in kept.items()}


logits = {"search": 4.0, "read_file": 3.0, "ask_user": 1.5, "delete": 0.5}

for temperature in (0.5, 1.0, 2.0):
    probs = probabilities(logits, temperature)
    print(temperature, {t: round(q, 2) for t, q in probs.items()})

filtered = top_p_filter(probabilities(logits), 0.9)
print("top-p 0.9", {t: round(q, 2) for t, q in filtered.items()})
