"""T432: do the zodiac ring labels count their position in strokes?
Scribe's process tested: a scribe numbering the figures round a zodiac ring (the 30 degrees of a sign) in strokes, as a tally,
makes a label's i minims, e strokes or glyph count climb along the ring. S38 (archive) found no fixed list of 30 labels and no
decimal endings; a count that climbs was not tested.
Labels: Lz loci of ZL and IT2a; a ring starts at each @Lz and runs in locus order; rings with >= 8 labels. Text cleaned as in T328
(comments dropped, [a:b] -> a, {x} -> x, separators removed).
For each count (i glyphs, e glyphs, glyphs), the statistic is the mean over rings of |Spearman rho(count, position)|; null: labels
shuffled within ring, 10,000x; p = share of shuffles with a mean >= the real one. The signed mean is shown for direction.
Rule: supported if a count has p < .05/3 and mean |rho| >= .3 in both transcriptions; refuted if every count has p > .2 in both;
else undecided. Control first: in ZL, half the labels (at random) get floor(position/4) extra i's; it must give the i count
p < .05/3 in >= 9 of 10 seeds.
Usage: t432_zodiac_count.py REPO BIBLES WORK DL OUT.md"""
import random, re, statistics, sys
from pathlib import Path

G = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
FILES = {"ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
NNULL, NCTL, MINR, SEED = 10000, 10, 8, 432
COUNTS = {"i glyphs": lambda g: g.count("i"), "e glyphs": lambda g: g.count("e"), "glyphs": len}


def rings(path):
    out, cur = [], None
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)Lz>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"<[^>]*>", "", m[4]); t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t); t = re.sub(r"\{([^}]*)\}", r"\1", t)
        g = G.findall(re.sub(r"[^a-z]", "", t))
        if m[3] == "@" or cur is None or cur[0] != m[1]: cur = (m[1], []); out.append(cur)
        if g: cur[1].append(g)
    return [(p, ls) for p, ls in out if len(ls) >= MINR]


def ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2
        i = j + 1
    return r


def rho(x, y):
    rx, ry = ranks(x), ranks(y); mx, my = statistics.mean(rx), statistics.mean(ry)
    sx = sum((a - mx) ** 2 for a in rx); sy = sum((b - my) ** 2 for b in ry)
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / ((sx * sy) ** .5) if sx and sy else 0.0


def stat(R, f):
    rs = [rho([f(g) for g in ls], list(range(len(ls)))) for _, ls in R]
    return statistics.mean(abs(r) for r in rs), statistics.mean(rs)


def test(R, f, rnd, nnull=NNULL):
    a, s = stat(R, f); hits = 0
    for _ in range(nnull):
        S = [(p, rnd.sample(ls, len(ls))) for p, ls in R]
        hits += stat(S, f)[0] >= a
    return a, s, (1 + hits) / (1 + nnull)


if __name__ == "__main__":
    repo, out = Path(sys.argv[1]), Path(sys.argv[5]); rnd = random.Random(SEED)
    data = {v: rings(repo / "voynich_20261028/data" / f) for v, f in FILES.items()}
    md = ["## T432: do the zodiac ring labels count their position in strokes?\n",
          "| Transcription | Rings | Labels | Labels per ring |", "|---|---:|---:|---|"]
    for v, R in data.items(): md.append(f"| {v} | {len(R)} | {sum(len(ls) for _, ls in R)} | {', '.join(str(len(ls)) for _, ls in R)} |")
    md += ["\n### Control (ZL, half the labels get floor(position/4) extra i's)\n", "| Seed | mean abs rho | p |", "|---:|---:|---:|"]
    hits = 0
    for k in range(NCTL):
        P = [(p, [g + ["i"] * (i // 4) if rnd.random() < .5 else g for i, g in enumerate(ls)]) for p, ls in data["ZL"]]
        a, s, p = test(P, COUNTS["i glyphs"], rnd, 2000); hits += p < .05 / 3; md.append(f"| {k} | {a:.3f} | {p:.4f} |")
    ok = hits >= 9; md.append(f"\nControl flagged in {hits}/{NCTL} seeds: {'passed' if ok else 'FAILED'}.\n")
    md += ["### Voynich\n", "| Transcription | Count | Mean abs rho | Signed mean rho | p |", "|---|---|---:|---:|---:|"]
    res = {}
    for v, R in data.items():
        for name, f in COUNTS.items():
            a, s, p = test(R, f, rnd); res[(v, name)] = (a, p); md.append(f"| {v} | {name} | {a:.3f} | {s:+.3f} | {p:.4f} |")
            print(v, name, a, s, p, file=sys.stderr, flush=True)
    sup = [n for n in COUNTS if all(res[(v, n)][1] < .05 / 3 and res[(v, n)][0] >= .3 for v in FILES)]
    verdict = ("control-failed" if not ok else "supported: " + ", ".join(sup) if sup else
               "refuted" if all(res[k][1] > .2 for k in res) else "undecided")
    md.append(f"\nVerdict: {verdict}\n")
    out.parent.mkdir(parents=True, exist_ok=True); out.write_text("\n".join(md)); print("\n".join(md))
