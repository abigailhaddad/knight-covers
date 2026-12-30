"""Improve single boards the families leave loose. Each strategy starts from structure and only then searches.

usage: polish.py minutes seed [processes] [ROWSxCOLS ...]"""
import json
import random
import sys
import time
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

import boards
import patterns
from exact import sweep
from finisher import finish, template

HERE = Path(__file__).parent
SMALLEST, LARGEST = 10, 50


def loose(board):
    return "".join("".join("on"[v] for v in line) + "\n" for line in board)


def pattern(m, n, rng, steps):
    """Freeze a repeating pattern in the middle and search the rim."""
    p = rng.choice(patterns.load())
    at = p.moved(rng.randrange(p.down), rng.randrange(p.across))
    if rng.random() < 0.5:
        inner = at
        at = lambda r, c: inner(c, r)
    depth = min(rng.randint(5, 9), min(m, n) // 2)
    short = finish(template(m, n, at, depth), steps / 8, 1, rng.randrange(1 << 30))
    return finish(loose_rim(short, depth), steps * 7 / 8, 1, rng.randrange(1 << 30), hot=0.2) if short else None


def loose_rim(board, depth):
    m, n = len(board), len(board[0])
    return "".join("".join(("on" if min(r, c, m - 1 - r, n - 1 - c) < depth else ".N")[board[r][c]] for c in range(n)) + "\n" for r in range(m))


def reheat(m, n, rng, steps):
    """Warm the saved cover and cool it again."""
    board = boards.load(m, n)
    return finish(loose(board), steps, 1, rng.randrange(1 << 30), hot=rng.choice((0.16, 0.2, 0.25))) if board else None


def neighbour(m, n, rng, steps):
    """Take a cover one row or column off in size, drop or repeat a line, and repair."""
    sideways = rng.random() < 0.5
    if sideways:
        m, n = n, m
    size = m + rng.choice((-1, 1))
    board = boards.load(size, n)
    if not board:
        return None
    at = rng.randrange(size)
    board = board[:at] + board[at + 1:] if size > m else board[:at] + [board[at]] + board[at:]
    out = finish(loose(board), steps, 1, rng.randrange(1 << 30), hot=rng.choice((0.16, 0.2, 0.25)))
    return boards.turn(out) if out and sideways else out


def symmetric(m, n, rng, steps):
    """Covers that a half turn, or a quarter turn, leaves alone (Fisher)."""
    ties = "quarter" if m == n and rng.random() < 0.5 else "half"
    return finish(("o" * n + "\n") * m, steps, 1, rng.randrange(1 << 30), ties, hot=0.4)


def scratch(m, n, rng, steps):
    """Plain annealing of the whole board, for comparison."""
    return finish(("o" * n + "\n") * m, steps, 1, rng.randrange(1 << 30), hot=0.4, cold=0.1, price=0.6)


def swept(m, n, rng, steps):
    """Rubin's bounded sweep, ranked by a randomly tilted Fisher packing."""
    m, n = min(m, n), max(m, n)
    old = boards.load(m, n)
    limit = boards.count(old) - 1 if old else m * n
    return sweep(m, n, limit, max(1000, int(steps * 2e6 / (m * n))), rng.randrange(1 << 30), 100, rng.choice((60, 75, 90)), 0.2)[1]


STRATEGIES = {f.__name__: f for f in (pattern, reheat, neighbour, symmetric, scratch, swept)}
WEIGHTS = {"pattern": 4, "reheat": 2, "neighbour": 3, "symmetric": 1, "scratch": 1, "swept": 2}


def attempt(m, n, name, seed, steps):
    return m, n, name, STRATEGIES[name](m, n, random.Random(seed), steps)


def slack(m, n):
    """Knights above what the best pattern with its cheapest edges would need: big means room to improve (Rubin's
    advice to look where the density dips, with the edge cost taken off)."""
    board = boards.load(m, n)
    return (boards.count(board) if board else m * n) - m * n / 8 - 7 * (m + n) / 16


def main():
    minutes, seed = float(sys.argv[1]), int(sys.argv[2])
    processes = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    exact = json.loads((HERE / "exact.json").read_text()) if (HERE / "exact.json").exists() else {}
    todo = [tuple(sorted(map(int, a.split("x")))) for a in sys.argv[4:]] or [
        (m, n) for m in range(SMALLEST, LARGEST + 1) for n in range(m, LARGEST + 1) if "knights" not in exact.get(f"{m}x{n}", {})]
    rng, end, wins = random.Random(seed), time.time() + 60 * minutes, Counter()
    with ProcessPoolExecutor(processes) as pool:
        running = set()
        while running or time.time() < end:
            while len(running) < 2 * processes and time.time() < end:
                m, n = max(rng.sample(todo, min(4, len(todo))), key=lambda b: slack(*b))
                name = rng.choices(list(WEIGHTS), list(WEIGHTS.values()))[0]
                running.add(pool.submit(attempt, m, n, name, rng.randrange(1 << 30), rng.choice((20, 60, 150))))
            done, running = wait(running, return_when=FIRST_COMPLETED)
            for job in done:
                m, n, name, board = job.result()
                if board and boards.save(board):
                    wins[name] += 1
                    print(f"{m}x{n} {boards.count(board)} {name}", flush=True)
    print("improvements by strategy:", dict(wins))


if __name__ == "__main__":
    main()
