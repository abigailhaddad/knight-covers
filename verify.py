"""Checks covers by brute force and shares no code with the search: a square is covered if a knight stands on it or
is one row and two columns away, or two rows and one column.

usage: verify.py            every saved cover, and every family with its middle repeated 1 to 3 times each way
       verify.py file ...   these board files"""
import sys
from pathlib import Path


def parse(text):
    rows = text.split()
    if not rows or len({len(row) for row in rows}) != 1 or set("".join(rows)) - set("N."):
        raise ValueError("not a board of N and .")
    return rows


def check(rows):
    """((rows, columns), knights, bare squares)"""
    knights = {(r, c) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "N"}
    bare = [(r, c) for r in range(len(rows)) for c in range(len(rows[0])) if (r, c) not in knights and not any(
        (r + a, c + b) in knights for a in range(-2, 3) for b in range(-2, 3) if abs(a * b) == 2)]
    return (len(rows), len(rows[0])), len(knights), bare


def stretch(items, first, period, last, copies):
    if len(items) != first + period + last or period < 4:
        raise ValueError("tile size does not match its header")
    return items[:first] + items[first:first + period] * copies + items[first + period:]


def family_boards(text):
    head, side, *tile = text.split("\n")
    rows, cols = [int(v) for v in head.split()[1:]], [int(v) for v in side.split()[1:]]
    tile = parse("\n".join(tile))
    for i in (1, 2, 3):
        for j in (1, 2, 3):
            yield ["".join(stretch(list(line), *cols, j)) for line in stretch(tile, *rows, i)]


if __name__ == "__main__":
    here, bad, boards = Path(__file__).parent, 0, 0
    for name in map(Path, sys.argv[1:] or sorted(here.glob("covers/*.txt"))):
        size, knights, bare = check(parse(name.read_text()))
        wrong_name = not sys.argv[1:] and name.stem != "%dx%d" % size
        boards, bad = boards + 1, bad + bool(bare or wrong_name)
        if bare or wrong_name or sys.argv[1:]:
            print(name, "%dx%d" % size, knights, "knights", f"FAILS, bare squares {bare[:5]}" if bare else "wrong name" if wrong_name else "covers")
    families = 0
    for name in [] if sys.argv[1:] else sorted(here.glob("families/*.txt")):
        families += 1
        for board in family_boards(name.read_text()):
            if check(board)[2]:
                print(name, "FAILS")
                bad += 1
                break
    print(f"{boards} covers and {families} families checked, {bad} bad")
    sys.exit(bool(bad))
