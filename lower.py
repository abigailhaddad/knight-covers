"""A lower bound for every board at once. Give each square a weight so that no knight, wherever it stands, covers more
than 1 in total (Fisher's fractional knight packing); then every cover needs at least the total weight. Using the
corner, edge and middle scheme of family.py for the weights makes one finite check good for all larger boards.

usage: lower.py     writes lower.json: weights in units of 1/SCALE, rounded down and rechecked in whole numbers"""
import json
import math
from pathlib import Path

from ortools.linear_solver import pywraplp

from family import Axis
from packing import SCALE, covered

HERE = Path(__file__).parent
FIRST, PERIOD = 10, 8


def solve(first=FIRST, period=PERIOD, reach=6):
    """One weight tile per remainder pair would be sharper; one tile with all lengths of the last part is enough here."""
    out = {}
    for a in range(period):
        for b in range(a, period):
            rows, cols = Axis(first, period, first + a), Axis(first, period, first + b)
            lp = pywraplp.Solver.CreateSolver("GLOP")
            y = [[lp.NumVar(0, 1, "") for _ in range(cols.size)] for _ in range(rows.size)]
            m, n = rows.length(2), cols.length(2)
            groups = {tuple(sorted((rows.part(r, 2), cols.part(c, 2)) for r, c in covered(p, q, m, n))) for p in range(m) for q in range(n)}
            for g in sorted(groups):
                lp.Add(sum(y[r][c] for r, c in g) <= 1)
            lp.Maximize(sum((reach if rows.repeats(r) else 1) * (reach if cols.repeats(c) else 1) * y[r][c]
                            for r in range(rows.size) for c in range(cols.size)))
            if lp.Solve() != pywraplp.Solver.OPTIMAL:
                raise RuntimeError("no packing")
            weights = [[max(0, math.floor(v.solution_value() * SCALE) - 1) for v in line] for line in y]
            if any(sum(weights[r][c] for r, c in g) > SCALE for g in groups):
                raise ValueError("not a packing")
            terms = [0, 0, 0, 0]
            for r, line in enumerate(weights):
                for c, v in enumerate(line):
                    terms[rows.repeats(r) + 2 * cols.repeats(c)] += v
            out[f"{a}{b}"] = terms
    return out


def bound(terms, m, n):
    """Knights every m x n cover needs, or None for boards too small for the scheme."""
    m, n = sorted((m, n))
    small = 2 * FIRST + PERIOD
    if m < small:
        return None
    (i, a), (j, b) = divmod(m - small, PERIOD), divmod(n - small, PERIOD)
    if a > b:
        a, b, i, j = b, a, j, i
    A, B, C, D = terms[f"{a}{b}"]
    i, j = i + 1, j + 1
    return -(-(A + B * i + C * j + D * i * j) // SCALE)


if __name__ == "__main__":
    (HERE / "lower.json").write_text(json.dumps(solve(), indent=0) + "\n")
