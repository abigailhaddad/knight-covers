"""Reading and writing covers. A cover is a list of rows of 0 and 1; files show knights as N. Boards are kept with
rows <= columns, one best cover each, in covers/."""
import os
from pathlib import Path

from verify import check, parse

HERE = Path(__file__).parent
COVERS = HERE / "covers"


def turn(board):
    return [list(line) for line in zip(*board)]


def count(board):
    return sum(map(sum, board))


def text(board):
    return "".join("".join(".N"[v] for v in line) + "\n" for line in board)


def path(m, n):
    return COVERS / f"{min(m, n)}x{max(m, n)}.txt"


def load(m, n):
    """The saved cover as rows x cols, or None."""
    p = path(m, n)
    if not p.exists():
        return None
    board = [[int(ch == "N") for ch in line] for line in p.read_text().split()]
    return board if len(board) == m else turn(board)


def save(board):
    """Keep the board if the separate checker passes it and it beats the saved one. Returns whether it was kept."""
    if len(board) > len(board[0]):
        board = turn(board)
    m, n = len(board), len(board[0])
    old = load(m, n)
    if old and count(old) <= count(board):
        return False
    size, knights, bare = check(parse(text(board)))
    if bare or size != (m, n) or knights != count(board):
        raise ValueError(f"{m}x{n} board does not cover")
    COVERS.mkdir(exist_ok=True)
    temporary = path(m, n).with_suffix(".tmp")
    temporary.write_text(text(board))
    os.replace(temporary, path(m, n))
    return True
