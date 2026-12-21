"""T401: does the Voynich write some letters in a special shape at the word's end, as Greek writes sigma σ/ς, Hebrew its five final
letters and Latin hands long ſ / round s? A positional form and its ordinary form never share a position but follow the same symbols.
Per symbol pair (symbols with >= 0.5% of tokens; words of 2+): position profile over start/middle/end; complementarity C = 1 - sum of
the smaller shares; context similarity S = the larger of the cosine of their preceding-symbol distributions and of their
following-symbol distributions, word boundaries left out. Score = C x S.
Rule, fixed before running. Positive controls: Greek σ/ς ranks first among Greek pairs; at least 4 of Hebrew's 5 final pairs
(כך מם נן פף צץ) rank in its top 6. False-alarm bar = the highest score of any other pair in Greek, Hebrew, Latin, Italian and German.
Voynich: a pair is a positional-form candidate in a layout if it scores above the bar in both ZL and IT2a. "Positional forms found"
if any pair is a candidate in A or B (listed); "none beyond natural pairs" otherwise; control-failed if a positive control fails.
Usage: t401_final_forms.py REPO BIBLES WORK DL OUT.md"""
import collections, math, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402

FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
LANGS, NW = ("Greek", "Hebrew", "Latin", "Italian", "German"), 40000
TRUE = {"Greek": [("σ", "ς")], "Hebrew": [("כ", "ך"), ("מ", "ם"), ("נ", "ן"), ("פ", "ף"), ("צ", "ץ")]}


def cos(a, b):
    k = set(a) & set(b); num = sum(a[x] * b[x] for x in k)
    return num / (math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values())) or 1)


def scores(words):
    tot = collections.Counter(g for w in words for g in w); n = sum(tot.values()); syms = [g for g, c in tot.items() if c / n >= .005]
    pos = {g: collections.Counter() for g in syms}; L = {g: collections.Counter() for g in syms}; R = {g: collections.Counter() for g in syms}
    for w in words:
        if len(w) < 2: continue
        for i, g in enumerate(w):
            if g not in pos: continue
            pos[g]["S" if i == 0 else "E" if i == len(w) - 1 else "M"] += 1
            if i > 0: L[g][w[i - 1]] += 1
            if i < len(w) - 1: R[g][w[i + 1]] += 1
    out = {}
    for a in syms:
        for b in syms:
            if a >= b: continue
            ta, tb = sum(pos[a].values()) or 1, sum(pos[b].values()) or 1
            C = 1 - sum(min(pos[a][p] / ta, pos[b][p] / tb) for p in "SME"); S = max(cos(L[a], L[b]), cos(R[a], R[b]))
            out[(a, b)] = (C * S, C, S)
    return out


def norm(w):
    return tuple(c for c in unicodedata.normalize("NFD", w.lower()) if unicodedata.category(c).startswith("L"))


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5])
    md = ["## T401: special word-end shapes (like σ/ς) in the Voynich?\n", "Score = complementarity of positions x similarity of neighbors.\n"]
    bar, ok = 0., True
    md += ["| Language | Top pairs (score) | True final pairs: ranks |", "|---|---|---|"]
    for lg in LANGS:
        ws = [x for x in (norm(w) for w in bible_u(bib, lg)[:NW]) if x]; sc = scores(ws)
        rank = sorted(sc, key=lambda k: -sc[k][0]); tp = {tuple(sorted(p)) for p in TRUE.get(lg, [])}
        ranks = [rank.index(p) + 1 for p in tp if p in sc]
        others = [sc[k][0] for k in rank if k not in tp]; bar = max(bar, others[0] if others else 0)
        if lg == "Greek": ok &= ranks == [1]
        if lg == "Hebrew": ok &= sum(r <= 6 for r in ranks) >= 4
        md.append(f"| {lg} | " + ", ".join(f"{a}/{b} {sc[(a, b)][0]:.2f}" for a, b in rank[:6]) + f" | {', '.join(map(str, sorted(ranks))) or '-'} |")
    md.append(f"\nPositive controls: {'pass' if ok else 'FAIL'}. False-alarm bar (best non-final pair in five languages): {bar:.3f}.\n")
    vs = {}
    md += ["| Voynich | Top pairs (score; C, S) |", "|---|---|"]
    for k, f in FILES.items():
        L = lines(repo / f)
        for lg in "AB":
            ws = [tuple(w) for l in L if l[0] == lg for w in l[2]]; sc = scores(ws); vs[(k, lg)] = sc
            top = sorted(sc, key=lambda x: -sc[x][0])[:8]
            md.append(f"| {k} {lg} | " + ", ".join(f"{a}/{b} {sc[(a, b)][0]:.2f} ({sc[(a, b)][1]:.2f}, {sc[(a, b)][2]:.2f})" for a, b in top) + " |")
    cands = {lg: sorted(p for p in vs[("ZL", lg)] if p in vs[("IT", lg)] and vs[("ZL", lg)][p][0] > bar and vs[("IT", lg)][p][0] > bar) for lg in "AB"}
    verdict = "control-failed" if not ok else "positional forms found" if any(cands.values()) else "none beyond natural pairs"
    md.append(f"\nCandidates above the bar in both transcriptions: A {', '.join('/'.join(p) for p in cands['A']) or 'none'}; "
              f"B {', '.join('/'.join(p) for p in cands['B']) or 'none'}.\n\nVerdict: {verdict}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
