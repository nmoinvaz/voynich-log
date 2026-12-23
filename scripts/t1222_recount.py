"""T1222: independent recount of T576's opening concentration, q share and rank correlations. Plan: results/t1222/plan.md.
Usage: t1222_recount.py TABLES_CSV TEXT_DIR OUTDIR   (TEXT_DIR holds the 70 T576 *.lines.jsonl texts)"""
import csv, json, math, random, statistics, sys
from pathlib import Path

TABLES = ["alpha", "beta1", "beta2", "beta3", "gamma1", "gamma2"]
MULTI = ("cth", "ckh", "cph", "cfh", "ch", "sh")


def priority():
    if sys.platform == "win32":
        import ctypes
        k = ctypes.windll.kernel32
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def first_glyph(s):
    for m in MULTI:
        if s.startswith(m): return m
    return s[0]


def load_tables(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    out = {t: [] for t in TABLES}
    for r in rows:
        role, table, _ = r["code"].split("_")
        if role in ("unigram", "prefix"): out[table].append(r["glyphs"])
    assert all(len(v) == 46 for v in out.values()), {t: len(v) for t, v in out.items()}
    return out


def openings(tab):
    dist = {}
    for t, sp in tab.items():
        c = {}
        for s in sp: c[first_glyph(s)] = c.get(first_glyph(s), 0) + 1
        dist[t] = c
    return dist


def concentration(c, total_glyphs):
    n = sum(c.values())
    h = -sum(v / n * math.log(v / n) for v in c.values())
    return 1 - h / math.log(total_glyphs)


def ranks(x):
    order = sorted(range(len(x)), key=lambda i: x[i]); r = [0.0] * len(x); i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and x[order[j + 1]] == x[order[i]]: j += 1
        for k in range(i, j + 1): r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((p - ma) * (q - mb) for p, q in zip(ra, rb))
    return num / math.sqrt(sum((p - ma) ** 2 for p in ra) * sum((q - mb) ** 2 for q in rb))


def concentration_pass(tables_csv):
    dist = openings(load_tables(tables_csv))
    allg = set().union(*(set(c) for c in dist.values()))
    conc = {t: concentration(dist[t], len(allg)) for t in TABLES}
    qs = {t: dist[t].get("q", 0) for t in TABLES}
    return dist, len(allg), conc, qs



ARMS = ["r_" + t for t in TABLES] + ["noy"]
LAYOUTS, SEEDS = "BA", range(860, 865)


def read_text(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")]


def edge_pairs(lines):
    return [(a[-1], b[0]) for ln in lines for a, b in zip(ln, ln[1:])]


def mi_bits(pairs):
    n = len(pairs); a, b, ab = {}, {}, {}
    for x, y in pairs:
        a[x] = a.get(x, 0) + 1; b[y] = b.get(y, 0) + 1; ab[x, y] = ab.get((x, y), 0) + 1
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())


def edge_excess(lines, reps=20, seed=0):
    p = edge_pairs(lines); rnd = random.Random(seed); ys = [y for _, y in p]; xs = [x for x, _ in p]
    null = sum(mi_bits(list(zip(xs, rnd.sample(ys, len(ys))))) for _ in range(reps)) / reps
    return mi_bits(p), null, mi_bits(p) - null


def own_draws(lines, blocks=10, reps=20):
    """Independent seeds (1000+); one value per block of `reps` shuffles, as the judged value is one such block."""
    p = edge_pairs(lines); xs = [x for x, _ in p]; ys = [y for _, y in p]; m = mi_bits(p); out = []
    for b in range(blocks):
        rnd = random.Random(1000 + b)
        out.append(m - sum(mi_bits(list(zip(xs, rnd.sample(ys, len(ys))))) for _ in range(reps)) / reps)
    return out


def edge_rows(text_dir, mc=True):
    rows = []
    for arm in ARMS:
        for L in LAYOUTS:
            for s in SEEDS:
                name = f"{arm}_{L}_seed{s}"; lines = read_text(Path(text_dir) / (name + ".lines.jsonl"))
                mi, null, ex = edge_excess(lines)
                row = dict(file=name, arm=arm, layout=L, seed=s, words=sum(map(len, lines)), pairs=len(edge_pairs(lines)), mi=mi, null=null, excess=ex)
                if mc:
                    d = own_draws(lines); row["own_mean"] = statistics.fmean(d); row["own_se"] = statistics.stdev(d)
                rows.append(row)
    return rows


def medians(rows):
    return {(a, L): statistics.median(r["excess"] for r in rows if r["arm"] == a and r["layout"] == L) for a in ARMS for L in LAYOUTS}


def analysis(tables_csv, rows):
    dist, ng, conc, qs = concentration_pass(tables_csv)
    med = medians(rows); c = [conc[t] for t in TABLES]; q = [qs[t] / 46 for t in TABLES]
    tied = c[:]; tied[5] = tied[4]; out = {"glyphs": ng, "conc": conc, "qshare": {t: qs[t] / 46 for t in TABLES}, "gap": conc["gamma1"] - conc["gamma2"]}
    for L in LAYOUTS:
        v = [med["r_" + t, L] for t in TABLES]
        out["rho_" + L] = {"conc": spearman(v, c), "q": spearman(v, q), "conc_tied": spearman(v, tied)}
        out["noy_share_" + L] = med["noy", L] / med["r_beta1", L]
    return out, med


def write(outdir, rows, tables_csv):
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    keys = list(rows[0])
    with open(out / "edge.csv", "w", newline=chr(10), encoding="utf-8") as f:
        f.write(",".join(keys) + chr(10))
        for r in rows: f.write(",".join(r[k] if isinstance(r[k], str) else repr(r[k]) for k in keys) + chr(10))
    a, med = analysis(tables_csv, rows)
    a["median"] = {f"{k[0]}|{k[1]}": v for k, v in med.items()}
    with open(out / "summary.json", "w", newline=chr(10), encoding="utf-8") as f: json.dump(a, f, indent=1, sort_keys=True); f.write(chr(10))
    return a

if __name__ == "__main__":
    priority()
    tables_csv, text_dir, outdir = sys.argv[1:4]
    rows = edge_rows(text_dir)
    a = write(outdir, rows, tables_csv)
    for L in LAYOUTS: print(L, {k: round(v, 4) for k, v in a["rho_" + L].items()}, round(a["noy_share_" + L], 4))
    for k, v in sorted(a["median"].items()): print(k, f"{v:+.3f}")
    print("gap", a["gap"])
