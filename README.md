# Knight covers

How few knights can occupy or attack every square of an m x n board? This repo keeps the smallest covers it has found,
rules that cover whole families of boards at once, and the program that looks for better ones.

<!-- rule -->
Rules proved for every board of the kind, however big. Each is the worst case over 16 families in `families/`, and `verify.py` checks those. The last column is the general formula Fisher quotes from Garnick and Nieuwejaar (1995), (m+5)(n+6)/8 - 4 rounded down.

| Board | From size | Knights, at most | Near 100 x 100 | Older formula |
|---|---|---|---|---|
| both sides even | 30 | mn/8 + 1/2·m + 1/2·n - 4 | 100 x 100: 1346 | 1387 |
| m even, n odd | 31 | mn/8 + 5/8·m + 1/2·n - 7.5 | 100 x 101: 1368 | 1400 |
| both sides odd | 31 | mn/8 + 3/8·m + 5/8·n - 3.125 | 101 x 101: 1373 | 1413 |
<!-- /rule -->

## Square boards, and rectangles with a published record

"At least" is a lower bound worked out here. "Published" is the smallest we found in print, not a claim that nobody has
done better: Lee Morgenstern's tables, which cover many rectangles, could not be opened. All other boards are in
[RESULTS.md](RESULTS.md), and the boards themselves are in `covers/`.

<!-- squares -->
| Board | This repo | Published | Compared | At least | Status |
|---|---|---|---|---|---|
| 1 x 1 | 1 | 1 (oeis) | same | 1 | smallest possible, proved here |
| 2 x 2 | 4 | 4 (oeis) | same | 4 | smallest possible, proved here |
| 3 x 3 | 4 | 4 (oeis) | same | 4 | smallest possible, proved here |
| 4 x 4 | 4 | 4 (oeis) | same | 4 | smallest possible, proved here |
| 5 x 5 | 5 | 5 (oeis) | same | 5 | smallest possible, proved here |
| 6 x 6 | 8 | 8 (oeis) | same | 8 | smallest possible, proved here |
| 7 x 7 | 10 | 10 (oeis) | same | 10 | smallest possible, proved here |
| 8 x 8 | 12 | 12 (oeis) | same | 12 | smallest possible, proved here |
| 9 x 9 | 14 | 14 (oeis) | same | 14 | smallest possible, proved here |
| 10 x 10 | 16 | 16 (oeis) | same | 16 | smallest possible, proved here |
| 11 x 11 | 21 | 21 (oeis) | same | 17 | smallest possible, proved by others |
| 12 x 12 | 24 | 24 (oeis) | same | 22 | smallest possible, proved by others |
| 13 x 13 | 28 | 28 (oeis) | same | 26 | smallest possible, proved by others |
| 14 x 14 | 32 | 32 (oeis) | same | 29 | smallest possible, proved by others |
| 15 x 15 | 36 | 36 (oeis) | same | 32 | smallest possible, proved by others |
| 16 x 16 | 40 | 40 (oeis) | same | 34 | smallest possible, proved by others |
| 17 x 17 | 46 | 46 (oeis) | same | 39 | smallest possible, proved by others |
| 18 x 18 | 52 | 52 (oeis) | same | 45 | smallest possible, proved by others |
| 19 x 19 | 57 | 57 (oeis) | same | 50 | smallest possible, proved by others |
| 20 x 20 | 63 | 62 (oeis) | 1 more | 54 | smaller is known |
| 21 x 21 | 68 | 68 (oeis) | same | 58 | smallest possible, proved by others |
| 22 x 22 | 76 | 75 (rubin2007) | 1 more | 62 | not proved |
| 23 x 23 | 83 | 82 (rubin2007) | 1 more | 69 | not proved |
| 24 x 24 | 90 | 88 (rubin2007) | 2 more | 75 | not proved |
| 25 x 25 | 97 | 96 (rubin2007) | 1 more | 81 | not proved |
| 26 x 26 | 103 | 102 (rubin2007) | 1 more | 87 | not proved |
| 27 x 27 | 112 | 111 (rubin2007) | 1 more | 92 | not proved |
| 28 x 28 | 120 | 119 (rubin2007) | 1 more | 96 | not proved |
| 29 x 29 | 128 | 126 (rubin2007) | 2 more | 103 | not proved |
| 30 x 30 | 137 | 136 (rubin2007) | 1 more | 110 | not proved |
| 31 x 31 | 147 | none found |  | 117 | not proved |
| 31 x 32 | 147 | 148 (contest, second hand) | **1 fewer** | 121 | not proved |
| 32 x 32 | 156 | none found |  | 125 | not proved |
| 33 x 33 | 165 | none found |  | 132 | not proved |
| 34 x 34 | 173 | none found |  | 140 | not proved |
| 35 x 35 | 181 | 182 (rubin2007) | **1 fewer** | 148 | not proved |
| 36 x 36 | 193 | none found |  | 156 | not proved |
| 37 x 37 | 205 | none found |  | 164 | not proved |
| 38 x 38 | 213 | none found |  | 173 | not proved |
| 39 x 39 | 225 | none found |  | 182 | not proved |
| 40 x 40 | 233 | 230 (contest, second hand) | 3 more | 191 | not proved |
| 41 x 41 | 247 | none found |  | 201 | not proved |
| 42 x 42 | 257 | none found |  | 210 | not proved |
| 43 x 43 | 270 | none found |  | 220 | not proved |
| 44 x 44 | 281 | none found |  | 229 | not proved |
| 45 x 45 | 291 | 291 (rubin2007) | same | 239 | not proved |
| 46 x 46 | 305 | none found |  | 250 | not proved |
| 47 x 47 | 319 | none found |  | 261 | not proved |
| 48 x 48 | 332 | none found |  | 272 | not proved |
| 49 x 49 | 345 | none found |  | 283 | not proved |
| 50 x 50 | 356 | 350 (contest, second hand) | 6 more | 294 | not proved |
<!-- /squares -->

Sources:

<!-- sources -->
- **oeis**: [OEIS A006075, terms 1 to 21](https://oeis.org/A006075)
- **rect**: [OEIS A098604, terms as listed (from Morgenstern's table)](https://oeis.org/A098604)
- **rubin2007**: [F. Rubin, An improved method for finding knight covers, Ars Combinatoria 82 (2007), Table 1](https://combinatorialpress.com/ars-articles/volume-082-ars-articles/an-improved-method-for-finding-knight-covers/)
- **contest**: [F. Rubin, Contest Center web pages](https://www.contestcen.com/knight.htm). Second hand: taken from search-engine extracts, not read on the page
<!-- /sources -->

## How it works

1. **Start from repeating patterns.** The sparsest repeating covers known use one knight per 8 squares, such as Monier's
   rows of side-by-side pairs. `patterns.txt` lists those and some slightly denser ones. The border is what costs extra.
2. **Work out the border.** Next to the pairs pattern, a straight edge costs 3/16 or 1/4 of a knight per square of
   length, depending on direction and alignment (`structure.py edges`, for borders 6 deep that repeat every 16).
   A diagonal seam between the pattern and its mirror image across that diagonal can cost nothing (`structure.py walls`).
3. **Solve all sizes at once.** `build.py` freezes a pattern in the middle, searches only corners and edges, and makes the
   middle strip of every edge repeat. If the board with two copies of the middle each way is covered, so is every larger
   one, because a square depends only on the 5 rows and 5 columns around it. Each file in `families/` is one such rule.
4. **Finish single boards.** `polish.py` starts from a frozen pattern, a neighbouring size or a symmetric board and anneals
   the loose part.
5. **Prove what can be proved.** `exact.py` sweeps the board keeping every partial cover that could still win, pruned by a
   fractional packing. `lower.py` turns one packing into a lower bound for all larger boards.

`verify.py` shares no code with the search and tests every square of every saved cover.

## Run it

    uv venv myenv && . myenv/bin/activate && uv pip install -r requirements.txt
    make check
    python build.py 10 1        # minutes, random seed
    python polish.py 10 1
    python exact.py 10
    python compare.py 60        # same time for each strategy, against published values
    python table.py             # rebuild the tables

GitHub Actions does the same once a week, saves only smaller covers, and rebuilds the tables.

## What we took from the papers

- D. C. Fisher, [On the n x n knight cover problem](https://combinatorialpress.com/ars-articles/volume-069-ars-articles/on-the-n-times-n-knight-cover-problem/),
  2003: fractional packings as bounds, symmetric covers, and the two repeating patterns.
- F. Rubin, [Improved knight coverings](https://combinatorialpress.com/ars-articles/volume-069-ars-articles/improved-knight-coverings/),
  2003, and [An improved method](https://combinatorialpress.com/ars-articles/volume-082-ars-articles/an-improved-method-for-finding-knight-covers/),
  2007: the bounded sweep, forcing a pattern in the middle, and looking where the density dips.
- E. O. Hare and S. T. Hedetniemi, 1987 (read about in Fisher): sweeping a narrow board one column at a time.
