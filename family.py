"""Families: one finite check that covers infinitely many boards.

Cut each side of a board into a first part, a middle of length `period`, and a last part, and give every copy of the
middle the same knights. Whether a square is covered depends only on the 5 rows and 5 columns around it. With a period
of at least 4, five consecutive rows meet at most one join between parts, and every kind of join already occurs with
two copies of the middle. So if the board with 2 copies each way is covered, the board with i and j copies is covered
for all i, j >= 1, and it uses exactly A + B*i + C*j + D*i*j knights."""
import os
from pathlib import Path

HERE = Path(__file__).parent


class Axis:
    def __init__(self, first, period, last):
        if period < 4 or first < 2 or last < 2:
            raise ValueError("parts too short for the argument to hold")
        self.first, self.period, self.last, self.size = first, period, last, first + period + last

    def length(self, copies):
        return self.size + (copies - 1) * self.period

    def copies(self, length):
        """How many copies of the middle give this length, or None."""
        extra = length - self.size
        return extra // self.period + 1 if extra >= 0 and extra % self.period == 0 else None

    def part(self, x, copies):
        """Where position x of the long side sits on the side with one copy."""
        if x < self.first:
            return x
        if x >= self.first + copies * self.period:
            return x - (copies - 1) * self.period
        return self.first + (x - self.first) % self.period

    def repeats(self, x):
        return self.first <= x < self.first + self.period


class Family:
    def __init__(self, tile, rows, cols):
        self.tile, self.rows, self.cols = tile, rows, cols
        self.terms = [0, 0, 0, 0]
        for r, line in enumerate(tile):
            for c, v in enumerate(line):
                self.terms[rows.repeats(r) + 2 * cols.repeats(c)] += v

    @classmethod
    def from_board(cls, board, rows, cols, copies=2):
        """From a board with `copies` copies each way."""
        keep = [[x for x in range(axis.length(copies)) if not axis.first <= x < axis.first + (copies - 1) * axis.period] for axis in (rows, cols)]
        return cls([[board[r][c] for c in keep[1]] for r in keep[0]], rows, cols)

    @classmethod
    def read(cls, path):
        head, side, *tile = path.read_text().split("\n")
        return cls([[int(ch == "N") for ch in line] for line in tile if line], *(Axis(*map(int, h.split()[1:])) for h in (head, side)))

    def write(self, path):
        lines = [f"rows {self.rows.first} {self.rows.period} {self.rows.last}", f"cols {self.cols.first} {self.cols.period} {self.cols.last}"]
        temporary = path.with_suffix(".tmp")
        temporary.write_text("\n".join(lines + ["".join(".N"[v] for v in line) for line in self.tile]) + "\n")
        os.replace(temporary, path)

    def knights(self, m, n):
        """Knights used on an m x n board, or None if the family does not reach it."""
        i, j = self.rows.copies(m), self.cols.copies(n)
        if i is None or j is None:
            return None
        a, b, c, d = self.terms
        return a + b * i + c * j + d * i * j

    def board(self, m, n):
        i, j = self.rows.copies(m), self.cols.copies(n)
        return [[self.tile[self.rows.part(r, i)][self.cols.part(c, j)] for c in range(n)] for r in range(m)]


def load():
    return {p.stem: Family.read(p) for p in sorted((HERE / "families").glob("*.txt"))}
