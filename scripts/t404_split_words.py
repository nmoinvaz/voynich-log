"""T404: did the scribe split words across line breaks, as Latin scribes often did (with or without a hyphen)?
For each line break inside a paragraph: the pair (last word of line i, first word of line i+1). The pair is joined if its concatenation
is a type used mid-line (not first or last in its line) at least twice. J = share of joined pairs. Null: each line-final word re-paired
with the first word of a random other non-paragraph-first line of the same page, 1000 draws; excess = J - null mean; z.
Controls: Latin Bible poured into the Voynich's lines (no splits); the same with 10% of in-paragraph line breaks splitting the line's
last word (4+ letters) at a random inner point, its tail starting the next line.
Rule, fixed before running. Controls pass if plain Latin has |z| < 3 and split Latin z >= 5. Voynich (A+B): split words if z >= 3 with
excess >= .005 in both transcriptions; none if z < 2 in both; else undecided; control-failed if a control fails. A and B rows are
exploratory.
Usage: t404_split_words.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

NPERM, RATE, SEED = 1000, .10, 404


def test(L, r):
    L = [(pg, [tuple(w) for w in ws], st, en) for _, pg, ws, _, st, en in L]
    mid = collections.Counter(w for _, ws, _, _ in L for w in ws[1:-1]); vocab = {w for w, c in mid.items() if c >= 2}
    brk = [(i, L[i][1][-1], L[i + 1][1][0]) for i in range(len(L) - 1)
           if L[i][1] and L[i + 1][1] and not L[i][3] and not L[i + 1][2] and L[i][0] == L[i + 1][0]]
    firsts = collections.defaultdict(list)
    for i, (pg, ws, st, en) in enumerate(L):
        if ws and not st: firsts[pg].append((i, ws[0]))
    joined = lambda a, b: a + b in vocab
    J = sum(joined(a, b) for _, a, b in brk) / len(brk); null = []
    for _ in range(NPERM):
        k = 0
        for i, a, _ in brk:
            pool = firsts[L[i][0]]; j, b = r.choice(pool)
            while j == i + 1 and len(pool) > 1: j, b = r.choice(pool)
            k += joined(a, b)
        null.append(k / len(brk))
    m, sd = statistics.mean(null), statistics.pstdev(null) or 1e-9
    return len(brk), J, m, (J - m) / sd


def split(L, r):
    L = [list(x) for x in L]
    for i in range(len(L) - 1):
        lg, pg, ws, gaps, st, en = L[i]; nx = L[i + 1]
        if en or nx[4] or nx[1] != pg or not ws or len(ws[-1]) < 4 or r.random() >= RATE: continue
        w = ws[-1]; k = r.randint(2, len(w) - 2)
        L[i][2] = ws[:-1] + [w[:k]]; L[i + 1][2] = [w[k:]] + list(nx[2]); L[i + 1][3] = [False] + list(nx[3])
    return [tuple(x) for x in L]


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    md = ["## T404: words split across line breaks?\n", "Joined = (last word of a line + first word of the next) is a type used mid-line at least twice. "
          f"Null: the first word re-drawn from another line of the same page, {NPERM} draws.\n",
          "| Text | Line breaks | Joined | Null | Excess | z |", "|---|---:|---:|---:|---:|---:|"]
    res = {}
    ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt")
    lat = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]
    poured = pour(ZL, lat)
    texts = [("Latin in the Voynich's lines", poured), ("Latin, 10% of line ends split", split(poured, random.Random(SEED)))]
    for k, f in (("ZL", "ZL3b-n"), ("IT", "IT2a-n")):
        L = ZL if k == "ZL" else lines(repo / f"voynich_20261028/data/{f}.txt")
        texts += [(f"Voynich {k} A+B", L), (f"Voynich {k} A", [l for l in L if l[0] == "A"]), (f"Voynich {k} B", [l for l in L if l[0] == "B"])]
    for name, L in texts:
        n, J, m, z = test(L, r); res[name] = (J - m, z); print(name, f"{z:.1f}", file=sys.stderr, flush=True)
        md.append(f"| {name} | {n} | {J:.4f} | {m:.4f} | {J - m:+.4f} | {z:.1f} |")
    ok = abs(res["Latin in the Voynich's lines"][1]) < 3 and res["Latin, 10% of line ends split"][1] >= 5
    v = [res["Voynich ZL A+B"], res["Voynich IT A+B"]]
    verdict = ("control-failed" if not ok else "split words" if all(z >= 3 and e >= .005 for e, z in v) else
               "no split words" if all(z < 2 for _, z in v) else "undecided")
    md += ["", f"Controls: {'pass' if ok else 'FAIL'}. Verdict: {verdict}."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
