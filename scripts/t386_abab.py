"""T386 test 9 follow-up (exploratory): two-word dittography. A copyist who glances back re-copies the last two words: "a b a b" inside
a line, or the last two words of a line again at the start of the next. Counts against nulls: words shuffled within each line (in-line
pattern); line starts permuted among the page's lines that follow a line of the same paragraph (line-break pattern). NPERM draws.
Controls: Latin Bible poured into the Voynich's lines, plain and with one "a b a b" planted in 1% of lines and one line-start repeat of
the line above's last two words in 1% of line breaks.
Usage: t386_abab.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t386_common import bible_words, load, pour  # noqa: E402

NPERM, RATE, SEED = 1000, .01, 3862


def inline(lines):
    return sum(1 for ws in lines for k in range(len(ws) - 3) if ws[k] == ws[k + 2] and ws[k + 1] == ws[k + 3] and ws[k] != ws[k + 1])


def breaks(L):
    """(page, upper last two, lower first two) for consecutive lines of one paragraph."""
    return [(b[1], tuple(a[2][-2:]), tuple(b[2][:2])) for a, b in zip(L, L[1:])
            if a[1] == b[1] and not b[4] and not a[5] and len(a[2]) >= 2 and len(b[2]) >= 2]


def test(L, r):
    ws = [list(l[2]) for l in L]; o1 = inline(ws); n1 = []
    for _ in range(NPERM): n1.append(inline([r.sample(w, len(w)) for w in ws]))
    B = breaks(L); o2 = sum(u == d for _, u, d in B); by = collections.defaultdict(list)
    for i, (pg, _, _) in enumerate(B): by[pg].append(i)
    n2 = []
    for _ in range(NPERM):
        k = 0
        for idx in by.values():
            lows = [B[i][2] for i in idx]; r.shuffle(lows); k += sum(B[i][1] == d for i, d in zip(idx, lows))
        n2.append(k)
    zf = lambda o, n: (o - statistics.mean(n)) / (statistics.pstdev(n) or 1e-9)
    return o1, statistics.mean(n1), zf(o1, n1), o2, statistics.mean(n2), zf(o2, n2), len(B)


def plant(L, r):
    out = []
    for i, l in enumerate(L):
        ws = list(l[2])
        if len(ws) >= 4 and r.random() < RATE: k = r.randrange(len(ws) - 3); ws[k + 2], ws[k + 3] = ws[k], ws[k + 1]
        if out and out[-1][1] == l[1] and not l[4] and not out[-1][5] and len(ws) >= 2 and len(out[-1][2]) >= 2 and r.random() < RATE: ws[:2] = out[-1][2][-2:]
        out.append((l[0], l[1], ws, l[3], l[4], l[5]))
    return out


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[5], Path(sys.argv[6]); r = random.Random(SEED)
    L, sec = load(repo, src); lat = pour(L, bible_words(bib, "Latin"))
    rows = [("Latin Bible in the Voynich's lines", test(lat, r)), (f"Same, {RATE:.0%} planted of each kind", test(plant(lat, r), r)),
            (f"Voynich ({src})", test(L, r))]
    for lg in "AB": rows.append((f"Voynich {lg}", test([l for l in L if l[0] == lg], r)))
    md = [f"## T386 test 9 follow-up: two-word dittography ({src}; exploratory)\n",
          f"Null: words shuffled within each line (in-line), line starts permuted within page (line break); {NPERM} draws.\n",
          "| Text | a b a b in a line: observed | expected | z | Line start = last two words above: observed | expected | z | Line breaks |",
          "|---|---:|---:|---:|---:|---:|---:|---:|"]
    md += [f"| {n} | {a} | {b:.1f} | {c:.1f} | {d} | {e:.2f} | {f:.1f} | {g} |" for n, (a, b, c, d, e, f, g) in rows]
    md += ["", "- Exploratory: no decision rule.\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
