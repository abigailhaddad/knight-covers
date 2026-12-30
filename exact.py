"""Exact answers for small boards. beam.c sweeps the board and throws nothing away as long as it stays under `width`
partial covers, so "none exhausted" for one knight fewer proves the cover is as small as possible. The packing that
prunes the sweep is rounded down to whole numbers and beam.c rechecks it, so rounding errors cannot fake a proof.

usage: exact.py minutes [width]       tries unproved boards, smallest first; writes exact.json"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import boards
from packing import packing

HERE = Path(__file__).parent
FILE = HERE / "exact.json"


def sweep(m, n, limit, width, seed=0, noise=0, boost=100, tilt=0.0):
    """('cover', board, whole) or ('none', None, whole); whole = nothing was dropped, so the answer is a proof."""
    weights = "\n".join(" ".join(map(str, line)) for line in packing(m, n, seed, tilt))
    out = subprocess.run([str(HERE / "beam")] + [str(v) for v in (m, n, limit, width, seed, noise, boost, 1)],
                         input=weights, capture_output=True, text=True, check=True).stdout.split()
    if out[0] == "none":
        return "none", None, out[1] == "exhausted"
    return "cover", [[int(ch == "N") for ch in line] for line in out[3:]], out[2] == "exhausted"


def prove(m, n, width):
    """Smallest cover if the sweep can settle it, else None. Saves any cover it meets."""
    board = boards.load(m, n) or [[1] * n for _ in range(m)]
    while True:
        verdict, better, whole = sweep(m, n, boards.count(board) - 1, width)
        if verdict == "none":
            boards.save(board)
            return boards.count(board) if whole else None
        board = better


def main():
    end, width = time.time() + 60 * float(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 300_000
    known = json.loads(FILE.read_text()) if FILE.exists() else {}
    before = len(known)
    for m, n in sorted(((m, n) for m in range(1, 21) for n in range(m, 61)), key=lambda b: (b[0] * b[0] * b[1], b)):
        name = f"{m}x{n}"
        if known.get(name, {}).get("knights") is not None or known.get(name, {}).get("tried", 0) >= width:
            continue
        if time.time() > end:
            break
        k = prove(m, n, width)
        known[name] = {"knights": k} if k is not None else {"tried": width}
        temporary = FILE.with_suffix(".tmp")
        temporary.write_text(json.dumps(known, indent=0, sort_keys=True) + "\n")
        os.replace(temporary, FILE)
    print(f"{sum('knights' in v for v in known.values())} boards proved, {len(known) - before} new tries")


if __name__ == "__main__":
    main()
