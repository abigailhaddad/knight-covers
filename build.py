"""Grow families: pick a repeating pattern, a pair of board remainders and a shift, freeze the pattern in the middle,
search only corners and edges (tied so the middle repeats), and keep the result if it beats everything known on some
board up to LARGEST. Then write out the boards the families improve.

usage: build.py minutes seed [processes] [pattern name ...]"""
import random
import sys
import time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

import boards
import family
import patterns
from finisher import finish, template

HERE = Path(__file__).parent
LARGEST = 60     # boards up to this side are written out and compared
FAR = range(113, 121)   # one big side per remainder mod 8, so the families that win on big boards are kept too
DEPTHS = (6, 7, 8)
STEPS = (6, 40)  # million moves: a look at every candidate, then a longer run for the near misses


def standing():
    """Fewest knights known for each board, from saved covers and from families, as {(rows, cols): knights}."""
    table = {}
    for p in boards.COVERS.glob("*.txt"):
        rows = p.read_text().split()
        table[len(rows), len(rows[0])] = p.read_text().count("N")
    for f in family.load().values():
        credit(table, f)
    return table


def reached(f):
    near = [(m, n) for m in range(f.rows.size, LARGEST + 1, f.rows.period) for n in range(f.cols.size, LARGEST + 1, f.cols.period)]
    for m, n in near + ([(m, n) for m in FAR for n in FAR] if f.rows.period == f.cols.period == 8 else []):
        k = f.knights(m, n)
        if k is not None:
            yield (m, n), k


def credit(table, f):
    """Record what a family gives; returns the boards it improves."""
    better = []
    for (m, n), k in reached(f):
        key = min(m, n), max(m, n)
        if k < table.get(key, 1 << 30):
            table[key] = k
            better.append(key)
    return better


def shortfall(table, f):
    """How far the family is from the record on its best board; negative means an improvement."""
    return min((k - table.get((min(b), max(b)), 1 << 30) for b, k in reached(f)), default=1 << 30)


def candidate(rng, choices):
    p = rng.choice(choices)
    depth = rng.choice(DEPTHS)
    down, across = p.down * -(-4 // p.down), p.across * -(-4 // p.across)
    rows, cols = family.Axis(depth, down, depth + rng.randrange(down)), family.Axis(depth, across, depth + rng.randrange(across))
    copies = rng.choice((2, 3)) if max(down, across) <= 10 else 2    # more copies: cheaper edges count for more than corners
    return p.name, depth, (rows.first, down, rows.last), (cols.first, across, cols.last), rng.randrange(p.down), rng.randrange(p.across), copies


def attempt(job, steps, runs, seed):
    name, depth, rows, cols, down, across, copies = job
    p = next(q for q in patterns.load() if q.name == name)
    rows, cols = family.Axis(*rows), family.Axis(*cols)
    text = template(rows.length(copies), cols.length(copies), p.moved(down, across), depth)
    ties = ",".join(map(str, (rows.first, rows.period, rows.last, cols.first, cols.period, cols.last)))
    board = finish(text, steps, runs, seed, ties)
    return job, steps, family.Family.from_board(board, rows, cols, copies) if board else None


def main():
    minutes, seed = float(sys.argv[1]), int(sys.argv[2])
    processes = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    names = set(sys.argv[4:])
    choices = [p for p in patterns.load() if (not names or p.name in names) and p.down <= 32 and p.across <= 32
               and p.down + 2 * max(DEPTHS) < LARGEST and p.across + 2 * max(DEPTHS) < LARGEST]
    rng, table, end = random.Random(seed), standing(), time.time() + 60 * minutes
    (HERE / "families").mkdir(exist_ok=True)
    tried = kept = 0
    with ProcessPoolExecutor(processes) as pool:
        running = set()
        while running or time.time() < end:
            while len(running) < 2 * processes and time.time() < end:
                running.add(pool.submit(attempt, candidate(rng, choices), STEPS[0], 1, rng.randrange(1 << 30)))
            done, running = wait(running, return_when=FIRST_COMPLETED)
            for result in done:
                job, steps, f = result.result()
                tried += steps == STEPS[0]
                if not f:
                    continue
                if steps == STEPS[0] and shortfall(table, f) <= 1 and time.time() < end:
                    running.add(pool.submit(attempt, job, STEPS[1], 2, rng.randrange(1 << 30)))
                better = credit(table, f)
                if better:
                    kept += 1
                    name, depth, rows, cols, down, across, copies = job
                    f.write(HERE / "families" / f"{name}_{f.rows.size}x{f.cols.size}_d{depth}_{down}-{across}_{sum(f.terms)}.txt")
    print(f"{tried} candidates, {kept} families kept")
    publish()


def publish():
    """Write out every board a family improves, then drop families that are no longer best anywhere."""
    families, table, use = family.load(), {}, {}
    for name, f in families.items():
        for (m, n), k in reached(f):
            key = min(m, n), max(m, n)
            if k < table.get(key, 1 << 30):
                table[key], use[key] = k, (name, m, n)
    new = [key for key, (name, m, n) in use.items() if key[1] <= LARGEST and boards.save(families[name].board(m, n))]
    needed = {name for name, _, _ in use.values()}
    for name in families:
        if name not in needed:
            (HERE / "families" / f"{name}.txt").unlink()
    print(f"{len(new)} boards improved, {len(needed)} families in use")


if __name__ == "__main__":
    main()
