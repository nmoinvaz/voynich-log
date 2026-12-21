"""T412c: is the gallows inside a bench (cth, ckh) the same t/k choice as a plain gallows (t, k)?
Scribe's process tested: (same letter) cth and ckh are t and k drawn through a ch bench; whatever makes the scribe pick t or k at a
given place (the word, the passage, a local habit) also picks the gallows inside the bench, so a bench's t/k agrees with plain
gallows nearby as plain gallows agree with each other (F398: plain k/t loops tie to nearby loops). (distinct) The bench forms are
letters of their own: their t/k shape is unrelated to nearby plain gallows beyond each page's mix.
Units: paragraph lines; a word counts if it holds exactly one gallows unit (t k p f cth ckh cph cfh) and that unit is t, k, cth or
ckh. Pairs: two such words in the same line; plain-plain (PP), bench-plain (BP). Pairs whose words are equal once the gallows is
masked are dropped (whole-word repeats agree trivially). Agreement = same t/k identity. Null: identities permuted within
(page, class), class = plain or bench, 500 permutations. Excess D = O/E - 1; z from the null.
Positive control (power, same letter by construction): on each page, a random set of plain gallows words as large as the page's
bench words is relabeled as benches (pseudo-benches); 50 draws. It must give z >= 3 in >= 80% of draws (pooled A+B, per
transcription); else control-failed.
Negative control: the same pipeline on bench identities shuffled within page must give |z| < 3 in >= 95% of 50 draws. Control draws use 100 permutations each.
Rule, fixed before running, per transcription on A+B pooled: "same letter" if BP z >= 3 and D(BP) >= .5 D(PP); "distinct" if
BP z < 2 (the power control having shown a same-letter tie would be seen); else undecided. Verdict: the same answer in ZL and
IT2a, else undecided. A and B separately and bench-bench pairs are descriptive.
Usage: t412c_bench_gallows.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t328_gap_junction import lines  # noqa: E402

FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
GAL = {"t": ("P", "t"), "k": ("P", "k"), "cth": ("B", "t"), "ckh": ("B", "k")}
ALLG = {"t", "k", "p", "f", "cth", "ckh", "cph", "cfh"}
NPERM, NDRAW, SEED = 500, 50, 4123


def tokens(L, lay):
    """Per line: list of [page, class, identity, masked word] for counted words; lines of the given layouts."""
    out = []
    for lg, pg, ws, gaps, st, en in L:
        if lg not in lay: continue
        row = []
        for w in ws:
            g = [i for i, u in enumerate(w) if u in ALLG]
            if len(g) != 1 or w[g[0]] not in GAL: continue
            c, ident = GAL[w[g[0]]]
            row.append([pg, c, ident, tuple("G" if i == g[0] else u for i, u in enumerate(w))])
        if len(row) >= 2: out.append(row)
    return out


def pairs(rows):
    """Index pairs (line, i, j, kind) with masked words different."""
    out = []
    for li, row in enumerate(rows):
        for i in range(len(row)):
            for j in range(i + 1, len(row)):
                if row[i][3] == row[j][3]: continue
                kind = "".join(sorted(row[i][1] + row[j][1]))
                out.append((li, i, j, kind))
    return out


def agree(rows, P, ident):
    c = collections.Counter()
    for li, i, j, kind in P: c[kind] += ident[(li, i)] == ident[(li, j)]
    return c


def test(rows, rnd, nperm=NPERM):
    P = pairs(rows); n = collections.Counter(p[3] for p in P)
    ident = {(li, i): t[2] for li, row in enumerate(rows) for i, t in enumerate(row)}
    strata = collections.defaultdict(list)
    for li, row in enumerate(rows):
        for i, t in enumerate(row): strata[(t[0], t[1])].append((li, i))
    o = agree(rows, P, ident); nul = collections.defaultdict(list)
    for _ in range(nperm):
        nid = dict(ident)
        for keys in strata.values():
            v = [ident[k] for k in keys]; rnd.shuffle(v)
            for k, x in zip(keys, v): nid[k] = x
        a = agree(rows, P, nid)
        for kind in n: nul[kind].append(a[kind])
    res = {}
    for kind in n:
        e = statistics.mean(nul[kind]); sd = statistics.pstdev(nul[kind]) or 1e-9
        res[kind] = (n[kind], o[kind] / e - 1 if e else 0, (o[kind] - e) / sd)
    return res


def relabel(rows, rnd, mode):
    """pseudo: plain words relabeled as benches (count per page = the page's bench count); shuffle: bench identities shuffled within page."""
    rows = [[t[:] for t in row] for row in rows]
    if mode == "pseudo":
        bench = collections.Counter(t[0] for row in rows for t in row if t[1] == "B"); plain = collections.defaultdict(list)
        for row in rows:
            for t in row:
                if t[1] == "B": t[1] = "X"
                else: plain[t[0]].append(t)
        for pg, k in bench.items():
            for t in rnd.sample(plain[pg], min(k, len(plain[pg]))): t[1] = "B"
        rows = [[t for t in row if t[1] != "X"] for row in rows]; rows = [r for r in rows if len(r) >= 2]
    else:
        by = collections.defaultdict(list)
        for row in rows:
            for t in row:
                if t[1] == "B": by[t[0]].append(t)
        for ts in by.values():
            v = [t[2] for t in ts]; rnd.shuffle(v)
            for t, x in zip(ts, v): t[2] = x
    return rows


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); rnd = random.Random(SEED)
    md = ["## T412c: is the gallows inside a bench the same t/k choice as a plain gallows?\n",
          f"Same-line word pairs, one gallows per word; agreement = same t/k; null permutes identities within (page, class), {NPERM}x; "
          "pairs equal once the gallows is masked dropped. D = O/E - 1.\n",
          "| Text | Pairs PP | D(PP) | z(PP) | Pairs BP | D(BP) | z(BP) | D(BP)/D(PP) | Pairs BB | D(BB) | z(BB) |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    ctl, res, all_ok = [], {}, True
    for k, f in FILES.items():
        L = lines(repo / f)
        for lay in ("AB", "A", "B"):
            rows = tokens(L, lay); r = test(rows, rnd)
            pp, bp, bb = r.get("PP", (0, 0, 0)), r.get("BP", (0, 0, 0)), r.get("BB", (0, 0, 0))
            ratio = bp[1] / pp[1] if pp[1] else float("nan")
            md.append(f"| {k} {lay} | {pp[0]} | {pp[1]:+.3f} | {pp[2]:.1f} | {bp[0]} | {bp[1]:+.3f} | {bp[2]:.1f} | {ratio:.2f} | {bb[0]} | {bb[1]:+.3f} | {bb[2]:.1f} |")
            if lay == "AB":
                ps = [test(relabel(rows, rnd, "pseudo"), rnd, 100) for _ in range(NDRAW)]; sh = [test(relabel(rows, rnd, "shuffle"), rnd, 100) for _ in range(NDRAW)]
                pz = [x["BP"][2] for x in ps]; pr = [x["BP"][1] / x["PP"][1] for x in ps if x["PP"][1]]; sz = [x["BP"][2] for x in sh]
                pos = sum(z >= 3 for z in pz) / NDRAW; neg = sum(abs(z) < 3 for z in sz) / NDRAW; ok = pos >= .8 and neg >= .95; all_ok &= ok
                ctl.append(f"| {k} A+B | {statistics.median(pz):.1f} | {pos:.2f} | {statistics.median(pr):.2f} | {statistics.median(sz):.1f} | {neg:.2f} | {'pass' if ok else 'FAIL'} |")
                res[k] = ("same letter" if bp[2] >= 3 and pp[1] > 0 and bp[1] >= .5 * pp[1] else "distinct" if bp[2] < 2 else "undecided")
            print(k, lay, file=sys.stderr, flush=True)
    md += ["", "### Controls (A+B pooled)", "", "| Text | Pseudo-bench z(BP), median | Share z >= 3 | Pseudo D(BP)/D(PP), median | Shuffled-bench z(BP), median | Share \\|z\\| < 3 | Control |",
           "|---|---:|---:|---:|---:|---:|---|"] + ctl
    v = res["ZL"] if res["ZL"] == res["IT"] else f"undecided (ZL {res['ZL']}, IT2a {res['IT']})"
    md += ["", f"Readings (A+B, by the rule): ZL {res['ZL']}, IT2a {res['IT']}.", f"\nVerdict: {'control-failed' if not all_ok else v}."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
