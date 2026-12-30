"""Quick checks: known small answers, and that the checker catches broken covers."""
import random

import boards
import exact
import family
import lower
import patterns
import table
from finisher import finish, template
from verify import check, family_boards, parse


def main():
    known, sources = table.published()
    for m, n in [(3, 7), (5, 5), (6, 6), (8, 8), (9, 9), (7, 12)]:
        k = known[m, n][0]
        verdict, board, whole = exact.sweep(m, n, k, 200_000)
        assert verdict == "cover" and boards.count(board) == k and not check(parse(boards.text(board)))[2], (m, n)
        assert exact.sweep(m, n, k - 1, 200_000)[::2] == ("none", True), (m, n)

    rng = random.Random(1)
    for m, n in [(8, 8), (10, 13)]:
        board = finish(("o" * n + "\n") * m, 5, 2)
        rows = parse(boards.text(board))
        assert not check(rows)[2]
        r, c = rng.choice([(r, c) for r in range(m) for c in range(n) if board[r][c]])
        hole = {(r, c)} | {(r + a, c + b) for a in range(-2, 3) for b in range(-2, 3) if abs(a * b) == 2}
        rows = ["".join("." if (i, j) in hole or (abs(i - r) * abs(j - c) == 2) else ch for j, ch in enumerate(line)) for i, line in enumerate(rows)]
        assert (r, c) in check(rows)[2], "checker missed a bare square"

    half = finish(("o" * 9 + "\n") * 8, 5, 2, ties="half")
    assert half == [line[::-1] for line in half[::-1]] and not check(parse(boards.text(half)))[2]

    p = next(q for q in patterns.load() if q.name == "2-8-2")
    rows, cols = family.Axis(6, 8, 7), family.Axis(6, 8, 6)
    f = family.Family.from_board(finish(template(29, 28, p.moved(1, 0), 6), 5, 1, 0, "6,8,7,6,8,6"), rows, cols)
    for m, n in [(21, 20), (29, 28), (45, 36)]:
        assert boards.count(f.board(m, n)) == f.knights(m, n) and not check(parse(boards.text(f.board(m, n))))[2]

    terms = lower.solve(first=6, period=4, reach=4)
    assert all(0 < sum(t) for t in terms.values())
    for (m, n), (k, source) in known.items():
        mine = boards.load(m, n)
        assert not (mine and sources[source]["proved"] and boards.count(mine) < k), f"{m}x{n} beats a proved value"
    for f in family.load().values():
        assert not check(next(family_boards("\n".join([f"rows {f.rows.first} {f.rows.period} {f.rows.last}", f"cols {f.cols.first} {f.cols.period} {f.cols.last}"] + ["".join(".N"[v] for v in line) for line in f.tile]))))[2]
        break
    fams = list(family.load().values())
    for odd, (a, b, c, start) in table.headline().items():
        for m in range(start + (start + odd[0]) % 2, start + 34, 2):
            for n in range(start + (start + odd[1]) % 2, start + 34, 2):
                ways = [k for f in fams for k in (f.knights(m, n), f.knights(n, m)) if k is not None]
                assert min(ways) <= m * n / 8 + a * m + b * n + c, f"stated rule fails at {m}x{n}"
    print("tests passed")


if __name__ == "__main__":
    main()
