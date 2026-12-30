"""The facts the search is built on, each computed exactly.

cells    for every repeating cell of up to N squares, the fewest knights that cover the endless board
edges    the cheapest straight border, changing only the outer 6 rows and repeating every 16, for the domino pattern 2-8-2, in knights above 1 per 8 squares, per unit length
walls    the cheapest diagonal border, 7 squares wide and repeating every 8, between that pattern and its transpose, per row

usage: structure.py cells N | edges | walls"""
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

from ortools.sat.python import cp_model

import patterns
from packing import JUMPS

NEAR = [(0, 0)] + JUMPS


def minimise(model, x, seconds, workers=1):
    model.Minimize(sum(x))
    s = cp_model.CpSolver()
    s.parameters.num_workers, s.parameters.max_time_in_seconds = workers, seconds
    status = s.Solve(model)
    return s.ObjectiveValue(), s.BestObjectiveBound(), status == cp_model.OPTIMAL


def cell(shape):
    rows, cols, shift = shape
    model = cp_model.CpModel()
    x = [model.NewBoolVar("") for _ in range(rows * cols)]
    for r in range(rows):
        for c in range(cols):
            model.AddBoolOr([x[k] for k in sorted({(r + a) % rows * cols + (c + b - shift * ((r + a) // rows)) % cols for a, b in NEAR})])
    model.Add(x[0] == 1)
    return shape, minimise(model, x, 60)


def cells(most):
    shapes = [(d, size // d, s) for size in range(1, most + 1) for d in range(1, size + 1) if size % d == 0 for s in range(size // d)]
    low, every = defaultdict(lambda: 1 << 30), True
    with ProcessPoolExecutor(3) as pool:
        for (rows, cols, _), (knights, _, sure) in pool.map(cell, shapes, chunksize=8):
            low[rows * cols] = min(low[rows * cols], knights)
            every &= sure
    for size, k in sorted(low.items()):
        print(f"{size} squares, {k:g} knights, {size / k:.3f} squares each")
    print("sparsest:", max(size / k for size, k in low.items()), "squares per knight", "(all proved)" if every else "(some not proved)")


def overshoot(count, area, step):
    """Average, over one period of where the count could stop, of knights beyond `area` at 1 per 8."""
    total = 0
    for stop in range(8):
        total += count - area / 8
        count, area = count + step(stop), area + 8
    return total / 8


def edge(job, depth=6, seconds=60):   # the pattern file stores the dominoes upright
    sideways, phase = job
    p = next(q for q in patterns.load() if q.name == "2-8-2")
    at = (lambda r, c: p.at(c, r + phase)) if sideways else (lambda r, c: p.at(r + phase, c))
    model = cp_model.CpModel()
    x = {(r, c): model.NewBoolVar("") for r in range(depth) for c in range(16)}
    look = lambda r, c: 0 if r < 0 else x[r, c % 16] if r < depth else int(at(r, c))
    for r in range(depth + 2):
        for c in range(16):
            model.Add(sum(look(r + a, c + b) for a, b in NEAR) >= 1)
    knights, _, sure = minimise(model, list(x.values()), seconds, 3)
    return job, overshoot(knights / 2, 8 * depth, lambda k: sum(at(depth + k, c) for c in range(8))) / 8, sure


def wall(job, band=3, seconds=10):
    """Dominoes along the rows above the diagonal, along the columns below it; turn = -1 mirrors a side."""
    s1, turn1, s2, turn2 = job
    domino = lambda r, c, s, turn: int((r - 1) % 2 == 0 and (c - turn * (r - 1) - s) % 8 in (0, 1))
    top, low = lambda r, c: domino(r, c, s1, turn1), lambda r, c: domino(c, r, s2, turn2)
    model = cp_model.CpModel()
    x = {(r, k): model.NewBoolVar("") for r in range(8) for k in range(-band, band + 1)}
    look = lambda r, c: top(r, c) if c - r > band else low(r, c) if c - r < -band else x[r % 8, c - r]
    for r in range(8):
        for k in range(-band - 3, band + 4):
            model.Add(sum(look(r + a, r + k + b) for a, b in NEAR) >= 1)
    knights, _, sure = minimise(model, list(x.values()), seconds)
    beyond = lambda f, side: overshoot(0, 0, lambda k: sum(f(r, r + side * (band + 1 + k)) for r in range(8)))
    return job, (knights - (2 * band + 1) + beyond(top, 1) + beyond(low, -1)) / 8, sure


def main():
    what = sys.argv[1]
    if what == "cells":
        cells(int(sys.argv[2]))
    elif what == "edges":
        for job in [(s, t) for s in (0, 1) for t in range(8 if s else 2)]:
            (sideways, phase), cost, sure = edge(job)
            print("along the dominoes" if sideways else "across the dominoes", "phase", phase, cost, "exact" if sure else "best found", flush=True)
    else:
        low = {}
        jobs = [(a, t, b, u) for t in (1, -1) for u in (1, -1) for a in range(8) for b in range(8)]
        with ProcessPoolExecutor(3) as pool:
            for (a, t, b, u), cost, sure in pool.map(wall, jobs, chunksize=4):
                low[t, u] = min(low.get((t, u), (9, None)), (cost, sure))
        for turns, (cost, sure) in low.items():
            print("turns", turns, "cost per row", cost, "exact" if sure else "best found")


if __name__ == "__main__":
    main()
