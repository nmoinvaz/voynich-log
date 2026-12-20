"""T123 hymn vs antiphon lyrics at barlines; T124 line-final word length; T125 caesura dip;
T126 repeated line openings. Usage: t123_126.py REPO BIBLES WORK DL"""
import csv, math, random, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from t106_verse import dante, hymns, verse_pages  # noqa: E402

def aligned(dl, genres):
    csv.field_size_limit(10**8); out = {g: [] for g in genres}
    for r in csv.DictReader(open(dl / "cantus/csv/chant.csv", encoding="utf-8")):
        g = r["genre_id"]
        if g not in out or not r["volpiano"] or not r["full_text_manuscript"]: continue
        t = re.sub(r"\{[^}]*\}|[~#|]", " ", r["full_text_manuscript"].lower())
        tw = re.findall(r"[a-z]+", t.replace("-", "")); vw = mx.parse(r["volpiano"])
        if len(tw) >= 8 and len(tw) == len(vw): out[g].append([(b, tuple(w)) for w, (b, _) in zip(tw, vw)])
    return out

def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())

def length_info(lns):
    j = Counter()
    for l in lns:
        if len(l) >= 3:
            for i, w in enumerate(l): j[i == len(l) - 1, min(len(w), 12)] += 1
    a, b = Counter(), Counter()
    for (p, n), c in j.items(): a[p] += c; b[n] += c
    return (H(a) + H(b) - H(j)) / H(b)

def caesura(lns, bins=5):
    by = {k: [] for k in range(bins)}; allp = []
    for l in lns:
        if len(l) < 4: continue
        for j in range(len(l) - 1):
            k = min(bins - 1, int((j + 0.5) / (len(l) - 1) * bins)); p = (l[j][-1], l[j + 1][0]); by[k].append(p); allp.append(p)
    base = mx.pair_excess(allp)
    return [(mx.pair_excess(by[k]) / base, len(by[k])) for k in range(bins)]

def opening(pl, reps=200):
    def rate(p):
        hit = tot = 0
        for ls in p:
            for a, b in zip(ls, ls[1:]): tot += 1; hit += a[0] == b[0]
        return hit / tot
    real = rate(pl); rnd = random.Random(5); sh = [rate([rnd.sample(ls, len(ls)) for ls in pl]) for _ in range(reps)]
    m = sum(sh) / reps
    return real, m, real / m, (1 + sum(s >= real for s in sh)) / (reps + 1)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); dl = Path(sys.argv[4]); repo = Path(sys.argv[1])
    print("## T123: chant lyrics, coupling kept across barlines by genre\n\n| Genre | Chants | Barline pairs | Kept |\n|---|---:|---:|---:|")
    for g, pg in aligned(dl, ("genre_h", "genre_a", "genre_r")).items():
        k, n = mx.retention(pg, {"bar"}); print(f"| {g} | {len(pg):,} | {n:,} | {'n/a' if k is None else f'{k:.0%}'} |")
    rows = [l.rstrip("\n").split("\t") for l in open(repo / "research/2026-11-18-opcheor-paralleles/latin/vers.tsv", encoding="utf-8")][1:]
    macer = [[tuple(w) for w in re.findall(r"[a-z]+", r[-1].lower().replace("j", "i").replace("v", "u"))] for r in rows]
    macer = [v for v in macer if v]; dn = dante(dl)
    V = {L: mx.lines(mx.voynich_text(L)) for L in "AB"}
    sets = {"Voynich A": V["A"], "Voynich B": V["B"], "Macer verse": macer, "Dante verse": dn,
            "Macer, 8-word cuts": mx.lines(mx.cut_text([w for v in macer for w in v])),
            "Latin, 8-word cuts": mx.lines(mx.lang_text("Latin"))}
    print("\n## T124: share of word-length entropy explained by last-vs-middle position\n\n| Text | Lines | Length info |\n|---|---:|---:|")
    for n, l in sets.items(): print(f"| {n} | {len(l):,} | {length_info(l):.2%} |")
    print("\n## T125: coupling at each gap by relative line position, over the line mean\n\n| Text | Bin 1 | Bin 2 | Bin 3 | Bin 4 | Bin 5 |\n|---|---:|---:|---:|---:|---:|")
    for n in ("Voynich A", "Voynich B", "Macer verse", "Dante verse"):
        print(f"| {n} | " + " | ".join(f"{r:.0%} ({k:,})" for r, k in caesura(sets[n])) + " |")
    print("\n## T126: adjacent lines with the same first word\n\n| Text | Real | Shuffled | Ratio | p |\n|---|---:|---:|---:|---:|")
    hy = hymns(dl)
    pls = {"Latin hymns (control)": [hy[i:i + 30] for i in range(0, len(hy), 30)],
           "Dante": [dn[i:i + 30] for i in range(0, len(dn), 30)]}
    for L in "AB": pls[f"Voynich {L}"] = [ls for ls in (mx.lines([p]) for p in mx.voynich_text(L)) if len(ls) >= 4]
    for n, pl in pls.items():
        r, m, q, p = opening(pl); print(f"| {n} | {r:.1%} | {m:.1%} | {q:.2f} | {p:.3f} |")
