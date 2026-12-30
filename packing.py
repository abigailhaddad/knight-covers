"""Fractional knight packing: weights on squares so that no knight covers more than 1 in total (Fisher 2003).
Their sum is a lower bound on the number of knights. A random tilt picks a different near-best packing each time."""
import math
import random

from ortools.linear_solver import pywraplp

SCALE = 1_000_000
JUMPS = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]


def covered(r, c, m, n, own=True):
    """Squares covered by a knight at (r, c)."""
    return ([(r, c)] if own else []) + [(r + a, c + b) for a, b in JUMPS if 0 <= r + a < m and 0 <= c + b < n]


def packing(m, n, seed=0, tilt=0.0, own=True):
    """Row-by-row integer weights in units of 1/SCALE, rounded down so the packing stays valid."""
    rng = random.Random(seed)
    lp = pywraplp.Solver.CreateSolver("GLOP")
    y = [[lp.NumVar(0, 1, "") for _ in range(n)] for _ in range(m)]
    for r in range(m):
        for c in range(n):
            lp.Add(sum(y[a][b] for a, b in covered(r, c, m, n, own)) <= 1)
    lp.Maximize(sum((1 + tilt * rng.random()) * y[r][c] for r in range(m) for c in range(n)))
    if lp.Solve() != pywraplp.Solver.OPTIMAL:
        raise RuntimeError(f"no packing for {m}x{n}")
    return [[max(0, math.floor(y[r][c].solution_value() * SCALE) - 1) for c in range(n)] for r in range(m)]
