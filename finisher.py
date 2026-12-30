"""Runs finish.c: a repeating pattern is frozen in the middle and only the squares near the border are searched."""
import subprocess
from pathlib import Path

HERE = Path(__file__).parent


def template(m, n, at, depth):
    """Squares nearer the border than `depth` are free to change; the rest follow at(r, c)."""
    def mark(r, c):
        free = min(r, c, m - 1 - r, n - 1 - c) < depth
        return ("on" if free else ".N")[bool(at(r, c))]
    return "".join("".join(mark(r, c) for c in range(n)) + "\n" for r in range(m))


def finish(text, steps, runs=1, seed=0, ties="none", hot=0.3, cold=0.07, price=0.85):
    """Best board found for a template, or None."""
    done = subprocess.run([str(HERE / "finish"), str(steps), str(runs), str(seed), str(hot), str(cold), str(price), ties],
                          input=text, capture_output=True, text=True, check=True).stdout.split()
    return None if done[0] == "none" else [[int(ch == "N") for ch in line] for line in done[1:]]
