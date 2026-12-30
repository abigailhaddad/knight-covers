"""Fair test of the strategies: same processor time each, from nothing, on boards with known answers.

usage: compare.py seconds [side ...]      square boards; `reheat` and `neighbour` need saved covers so are left out"""
import json
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import boards
import polish


def trial(args):
    n, name, seconds = args
    rng, best, tries = random.Random(f"{n}{name}"), None, 0
    start = time.time()
    while time.time() - start < seconds:
        board = polish.STRATEGIES[name](n, n, rng, 40)
        tries += 1
        if board:
            best = min(best or 1 << 30, boards.count(board))
    return n, name, best, tries


if __name__ == "__main__":
    seconds, sides = float(sys.argv[1]), [int(v) for v in sys.argv[2:]] or [16, 20, 24, 28, 35, 45]
    known = {int(k): v for source in json.load(open(polish.HERE / "published.json"))["squares"].values() for k, v in source.items()}
    names = ["pattern", "symmetric", "scratch"]
    with ProcessPoolExecutor(3) as pool:
        got = {(n, name): best for n, name, best, _ in pool.map(trial, [(n, name, seconds) for n in sides for name in names])}
    print("board published", *names)
    for n in sides:
        print(f"{n}x{n}", known.get(n), *(got[n, name] for name in names))
