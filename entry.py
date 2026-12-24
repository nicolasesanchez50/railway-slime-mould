"""Railway design entry — a tuned slime-mould (Physarum tube-flow) network.

Reads  city.json    {"people": [[x,y,pop],...], "peaks": [[x,y],...]}
Writes network.json {"nodes": [[x,y],...], "links": [[a,b],...], "peaks": [node_i,...]}

Method: Tero et al. (Science 327:439, 2010) tube-flow model. Food sources are the
population peaks plus the densest remaining cells; a conductance field is diffused
between them over fixed steps, busy tubes thicken and quiet ones die, leaving a
loop-rich, direct, population-threading rail network. Deterministic (fixed seed).
Only numpy + scipy (the kit's pinned deps). One recipe, no stored networks, no place
names, no internet — runs the same on any city.
"""
import json
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
from scipy.spatial import Delaunay, cKDTree

# --- tuned recipe parameters (one value for every city) ---
FOOD = 200        # food sources: peaks + this many of the densest cells
SPACING = 1.4     # km min separation between added food sources
FLOW = 3.0        # injected flow per source
MU = 1.8          # tube-thickening exponent
STEPS = 240       # diffusion steps (fixed -> deterministic, step-counted not timed)
DT = 0.5          # conductance update rate
D_THRESH = 1e-3   # keep tubes with conductance above this
SEED = 1          # fixed rng seed -> same answer every run
HALF = 30.0       # km box half-width
MAXLEN = 2.5      # km, drop candidate edges longer than this


def food(people, peaks):
    """Peaks plus the densest cells still at least SPACING km from any food source."""
    X, F = np.array(people, float), np.array(peaks, float)
    for x in X[np.argsort(-X[:, 2], kind="stable")]:
        if len(F) >= FOOD:
            break
        if SPACING <= 0 or np.hypot(*(F - x[:2]).T).min() > SPACING:
            F = np.vstack([F, x[:2]])
    return F


def grow(P):
    k, rng = len(P), np.random.default_rng(SEED)
    # candidate node cloud: peaks + a jittered hex grid of points near them
    pts = [(x, y) for r, y in enumerate(np.arange(-HALF, HALF + 1, 3 ** .5 / 2))
           for x in np.arange(-HALF + (r % 2) / 2, HALF + 1, 1.0)]
    pts = np.clip(np.array(pts) + rng.uniform(-.25, .25, (len(pts), 2)), -HALF, HALF)
    X = np.vstack([P, pts[cKDTree(P).query(pts)[0] > .5]])
    n = len(X)
    e = np.array(sorted({(min(a, b), max(a, b))
                         for t in Delaunay(X).simplices
                         for a, b in ((t[0], t[1]), (t[1], t[2]), (t[0], t[2]))}))
    L = np.hypot(*(X[e[:, 0]] - X[e[:, 1]]).T)
    e, L = e[L < MAXLEN], L[L < MAXLEN]
    D, (i, j), g = 1 + .01 * rng.standard_normal(len(e)), e.T, n - 1
    B = np.zeros((g, k))
    B[:k] = -FLOW / (k - 1)
    B[np.arange(k), np.arange(k)] = FLOW
    leak = coo_matrix((np.full(g, 1e-12), (range(g), range(g))), shape=(g, g))
    for _ in range(STEPS):
        w = D / L
        A = coo_matrix((np.r_[-w, -w, w, w], (np.r_[i, j, i, j], np.r_[j, i, i, j])),
                       shape=(n, n)).tocsr()[:g, :g]
        p = np.zeros((n, k))
        p[:g] = splu((A + leak).tocsc()).solve(B)
        q = np.abs(w[:, None] * (p[i] - p[j])) ** MU
        D = D + DT * ((q / (1 + q)).mean(axis=1) - D)
    return X, e[D > D_THRESH]


if __name__ == "__main__":
    city = json.load(open(sys.argv[1]))
    X, e = grow(food(city["people"], city["peaks"]))
    json.dump({"nodes": X.tolist(), "links": [list(map(int, p)) for p in e],
               "peaks": list(range(len(city["peaks"])))},
              open(sys.argv[2], "w"))
