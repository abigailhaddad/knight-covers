"""Repeating covers of the endless board, from patterns.txt: "rows cols shift squares" is a cell of rows x cols that
repeats every `cols` sideways and, `rows` down, moves `shift` across. Found by solving every cell of up to 34 squares."""
import itertools
import math
from pathlib import Path

HERE = Path(__file__).parent


class Pattern:
    def __init__(self, line):
        rows, cols, shift, bits = line.split()
        self.rows, self.cols, self.shift, self.bits = int(rows), int(cols), int(shift), bits
        self.name = f"{rows}-{cols}-{shift}"
        self.density = bits.count("1") / len(bits)
        self.down = self.rows * self.cols // math.gcd(self.cols, self.shift)
        self.across = next(p for p in range(1, self.cols + 1) if self.cols % p == 0 and all(
            self.at(r, c) == self.at(r, c + p) for r in range(self.rows) for c in range(self.cols)))
        self.down = next(p for p in range(1, self.down + 1) if self.down % p == 0 and all(
            self.at(r, c) == self.at(r + p, c) for r in range(self.down) for c in range(self.cols)))
        near = [(0, 0)] + [(a, b) for a, b in itertools.product(range(-2, 3), repeat=2) if abs(a * b) == 2]
        if not all(any(self.at(r + a, c + b) for a, b in near) for r in range(self.rows) for c in range(self.cols)):
            raise ValueError(f"pattern {self.name} does not cover")

    def at(self, r, c):
        return self.bits[r % self.rows * self.cols + (c - self.shift * (r // self.rows)) % self.cols] == "1"

    def moved(self, down, across):
        return lambda r, c: self.at(r + down, c + across)


def load():
    return [Pattern(line) for line in (HERE / "patterns.txt").read_text().splitlines() if line.strip()]
