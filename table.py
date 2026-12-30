"""Rebuild the tables in README.md and RESULTS.md from covers/, families/, exact.json, lower.json and published.json.
No number in them is typed by hand."""
import json
import re
from fractions import Fraction
from pathlib import Path

import boards
import build
import family
import lower
from packing import SCALE, packing
from verify import check, parse

HERE = Path(__file__).parent
SQUARES = 50


def read(name):
    p = HERE / name
    return json.loads(p.read_text()) if p.exists() else {}


def published():
    """{(m, n): (knights, source key)}, smallest first when sources differ."""
    data, out = read("published.json"), {}
    def add(m, n, k, source):
        old = out.get((m, n))
        if not old or k < old[0] or (k == old[0] and data["sources"][source]["proved"]):
            out[m, n] = k, source
    for source, values in data["squares"].items():
        for n, k in values.items():
            add(int(n), int(n), k, source)
    for source, values in data["rectangles"].items():
        for name, k in values.items():
            add(*map(int, name.split("x")), k, source)
    for source, values in data["triangle"].items():
        cells = [(k, n) for n in range(1, 60) for k in range(1, n + 1)]
        for (m, n), k in zip(cells, values):
            add(m, n, k, source)
    return out, data["sources"]


def ours():
    out = {}
    for p in boards.COVERS.glob("*.txt"):
        size, knights, bare = check(parse(p.read_text()))
        if bare or p.stem != "%dx%d" % size:
            raise ValueError(f"{p.name} is not a cover")
        out[size] = knights
    return out


def headline():
    """{(m odd, n odd): (a, b, c, start)}: for sides of that parity, all at least `start`, the 8 by 8 families prove
    mn/8 + a*m + b*n + c. The constant is the worst case over the 16 pairs of remainders mod 8."""
    choice = {}
    for f in family.load().values():
        if f.rows.period != 8 or f.cols.period != 8 or f.terms[3] != 8:
            continue
        A, B, C, _ = f.terms
        for r, c, down, across in ((f.rows.size - 8, f.cols.size - 8, B, C), (f.cols.size - 8, f.rows.size - 8, C, B)):
            a, b = Fraction(down - c, 8), Fraction(across - r, 8)
            choice.setdefault((r % 8, c % 8), []).append((a, b, A - a * r - b * c - Fraction(r * c, 8), r + 8, c + 8))
    out = {}
    for odd in ((0, 0), (0, 1), (1, 1)):
        groups = [choice.get((r, c), []) for r in range(odd[0], 8, 2) for c in range(odd[1], 8, 2)]
        fits = []
        for a in {x[0] for g in groups for x in g}:
            for b in {x[1] for g in groups for x in g}:
                over = lambda x: x[2] + (x[0] - a) * x[3] + (x[1] - b) * x[4]
                picks = [min((x for x in g if x[0] <= a and x[1] <= b), key=over, default=None) for g in groups]
                if None not in picks:
                    fits.append((a, b, max(map(over, picks)), max(max(x[3:]) for x in picks)))
        if fits:
            out[odd] = min(fits, key=lambda x: (100 * (x[0] + x[1]) + x[2], x[0]))   # judged at 100 x 100
    return out


def replace(text, name, block):
    return re.sub(rf"(<!-- {name} -->\n).*?(<!-- /{name} -->)", lambda m: m[1] + block + m[2], text, flags=re.S)


def main():
    have, (known, sources), exact, terms = ours(), published(), read("exact.json"), read("lower.json")
    proved = {tuple(map(int, k.split("x"))): v["knights"] for k, v in exact.items() if "knights" in v}
    for b, k in proved.items():
        if have.get(b, k) != k:
            raise ValueError(f"{b}: saved cover has {have[b]}, proof says {k}")

    def floor(m, n):
        family_bound = lower.bound(terms, m, n) if terms else None
        return proved.get((m, n)) or family_bound or -(-sum(map(sum, packing(m, n))) // SCALE)

    def status(b):
        if b in proved:
            return "smallest possible, proved here"
        if b in known and sources[known[b][1]]["proved"]:
            return "smallest possible, proved by others" if have.get(b) == known[b][0] else "smaller is known"
        return "not proved"

    def compared(b):
        if b not in known:
            return "none found"
        k, source = known[b]
        note = "" if sources[source]["read"] else ", second hand"
        return f"{k} ({source}{note})"

    def verdict(b):
        if b not in known or b not in have:
            return ""
        gap = have[b] - known[b][0]
        return "same" if gap == 0 else f"**{-gap} fewer**" if gap < 0 else f"{gap} more"

    lines = ["| Board | This repo | Published | Compared | At least | Status |", "|---|---|---|---|---|---|"]
    for b in sorted({(n, n) for n in range(1, SQUARES + 1)} | {b for b in known if b[0] >= 14}):
        lines.append(f"| {b[0]} x {b[1]} | {have.get(b, '')} | {compared(b)} | {verdict(b)} | {floor(*b) or ''} | {status(b)} |")
    top = headline()
    names = {(0, 0): "both sides even", (0, 1): "m even, n odd", (1, 1): "both sides odd"}
    rule = ""
    if top:
        rule = ("Rules proved for every board of the kind, however big. Each is the worst case over 16 families in `families/`, and "
                "`verify.py` checks those. The last column is the general formula Fisher quotes from Garnick and Nieuwejaar (1995), "
                "(m+5)(n+6)/8 - 4 rounded down.\n\n| Board | From size | Knights, at most | Near 100 x 100 | Older formula |\n|---|---|---|---|---|\n")
        for odd, (a, b, c, start) in top.items():
            m, n = 100 + odd[0], 100 + odd[1]
            rule += (f"| {names[odd]} | {start} | mn/8 + {a}·m + {b}·n {'+-'[c < 0]} {float(abs(c)):g} | {m} x {n}: "
                     f"{int(Fraction(m * n, 8) + a * m + b * n + c)} | {min((m + 5) * (n + 6), (m + 6) * (n + 5)) // 8 - 4} |\n")
    cites = "".join(f"- **{key}**: [{s['cite']}]({s['url']}){'' if s['read'] else '. Second hand: taken from search-engine extracts, not read on the page'}\n" for key, s in sources.items())
    readme = HERE / "README.md"
    text = readme.read_text()
    for name, block in (("squares", "\n".join(lines) + "\n"), ("rule", rule), ("sources", cites)):
        text = replace(text, name, block)
    readme.write_text(text)

    last = max(n for _, n in have)
    grid = ["# All boards", "", "Knights in the smallest cover saved here, rows down and columns across. `=` proved smallest here. Built by table.py.", "",
            "| | " + " | ".join(map(str, range(1, last + 1))) + " |", "|---" * (last + 1) + "|"]
    for m in range(1, last + 1):
        grid.append(f"| **{m}** | " + " | ".join("" if n < m or (m, n) not in have else f"{have[m, n]}{'=' if (m, n) in proved else ''}" for n in range(1, last + 1)) + " |")
    grid += ["", "# Families", "", "Rows and columns are first part + repeating part + last part. i and j count the copies of the repeating parts, 1 or more.", "",
             "| File | Rows | Columns | Knights |", "|---|---|---|---|"]
    for name, f in family.load().items():
        A, B, C, D = f.terms
        grid.append(f"| {name} | {f.rows.first}+{f.rows.period}i+{f.rows.last} | {f.cols.first}+{f.cols.period}j+{f.cols.last} | {A} + {B}i + {C}j + {D}ij |")
    (HERE / "RESULTS.md").write_text("\n".join(grid) + "\n")


if __name__ == "__main__":
    main()
