"""T921: do rare words burst across the text more than common words, the reverse of natural text? Plan: results/t921/plan.md.
Usage: t921_burst.py REPO DL OUTDIR STEP [arg]
STEP: reader | dry i | gates i | controls i | merge | det DIR NAME.. | score | beside
Plants and controls never compute S on a manuscript's own token order. score refuses unless plan.sha256 matches plan.md and the gate,
control and determinism files pass. A cells' gates are information only."""
import csv, gzip, hashlib, random, re, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t865_alternation as T
B = T.B

SEED = 921
READINGS = T.READINGS
W, NTOP = 100, 300
COMMON, RARE = (0, 20), (100, 300)
PS = .0025
SHUF, CAL_COPIES, CAL_ITERS, COPIES = 1000, 8, 14, 1000
S_PLANT, XC_PLANT, SPAN = .25, .5, 5
G_SHUF_ABOVE, G_COMMON_NL, G_RARE, G_COMMON_ABOVE = 10, 900, 900, 100
C_NAT, C_HELD = 6, 6
_BT = {}


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


class Txt:
    """Tokens cut to whole windows; ranks by count (ties by first appearance); window counts for the top NTOP types."""
    def __init__(self, ws):
        self.nwin = len(ws) // W; self.n = self.nwin * W; ws = ws[:self.n]
        ids, arr = {}, np.empty(self.n, dtype=np.int64)
        for i, w in enumerate(ws): arr[i] = ids.setdefault(w, len(ids))
        cnt = np.bincount(arr); order = np.argsort(-cnt, kind="stable"); rk = np.empty(len(cnt), dtype=np.int64); rk[order] = np.arange(len(cnt))
        self.rank = np.minimum(rk[arr], NTOP); self.c = cnt[order][:NTOP].astype(float); self.rem = np.append(self.c, self.n - self.c.sum()).astype(np.int64)
        p = self.c / self.n; nw = self.nwin
        self.fexp = (nw / (nw - 1)) * W * p * (1 - p) * (self.n - W) / (self.n - 1) / (self.c / nw)
        self.win = np.arange(self.n) // W

    def counts(self, rank):
        m = rank < NTOP
        return np.bincount(self.win[m] * NTOP + rank[m], minlength=self.nwin * NTOP).reshape(self.nwin, NTOP).astype(float)

    def X(self, M):
        F = M.var(0, ddof=1) / M.mean(0)
        return tuple(float(F[a:b].mean() / self.fexp[a:b].mean() - 1) for a, b in (COMMON, RARE))

    def S(self, M):
        xc, xr = self.X(M); return xr - xc

    def nulls(self, rng, D):
        out = np.empty(D)
        for d in range(D): out[d] = self.S(self.counts(rng.permutation(self.rank)))
        return np.sort(out)

    def p_high(self, S, nul): return (1 + len(nul) - int(np.searchsorted(nul, S, side="left"))) / (1 + len(nul))

    def deal(self, rng, lo, hi, s):
        """Window counts for a shuffled copy; types of ranks lo..hi-1 keep a share s of their tokens in a home span of SPAN windows."""
        nw, plant = self.nwin, np.zeros((self.nwin, NTOP + 1), dtype=np.int64)
        if s > 0:
            for k in range(lo, hi):
                home = rng.binomial(int(self.c[k]), s); start = rng.integers(nw)
                plant[(start + np.arange(SPAN)) % nw, k] += rng.multinomial(home, np.full(SPAN, 1 / SPAN))
        rem, M = self.rem - plant.sum(0), np.zeros((nw, NTOP))
        for j in range(nw):
            pj = plant[j]
            if pj.sum() > W: keep = rng.multivariate_hypergeometric(pj, W); rem += pj - keep; pj = keep
            k = W - int(pj.sum()); x = pj + (rng.multivariate_hypergeometric(rem, k) if k else 0); rem -= x - pj; M[j] = x[:NTOP]
        return M


def bible(dl, lang):
    if lang not in _BT: _BT[lang] = B.bible_tokens(dl, lang)
    return _BT[lang]


def reference(dl, n):
    out = []
    for lang in B.NAT:
        ws, st = bible(dl, lang)
        for i, (a, b) in enumerate(B.stretches(ws, st, n)): out.append((lang, i, a))
    return out


def stretch_S(t): return t.S(t.counts(t.rank))


def cell_tokens(P):
    return {f"{r}-{L}": [w for pg in P[r][0][L] for l in pg for w in l] for r in READINGS for L in ("A", "B")}


def ref_table(dl, n, cache={}):
    if n not in cache:
        rows = []
        for lang, i, a in reference(dl, n): t = Txt(a); rows.append((lang, i, stretch_S(t), t))
        cache[n] = rows
    return cache[n]


def thresholds(rows):
    s57 = np.array([r[2] for r in rows if r[1] % 2 == 0])
    return float(s57.max()), float(np.quantile(s57, .95)), s57


def call(S, p, mx, q95):
    return "above" if (S > mx and p <= PS) else ("natural-like" if S <= q95 else "undecided")


def calibrate(t, lo, hi, kind, target, label):
    def f(s):
        v = []
        for j in range(CAL_COPIES):
            xc, xr = t.X(t.deal(nrng(f"{label}:cal{j}"), lo, hi, s)); v.append(xr - xc if kind == "rare" else xc)
        return float(np.mean(v))
    a, b = 0., 1.
    for _ in range(CAL_ITERS):
        mid = (a + b) / 2
        if f(mid) < target: a = mid
        else: b = mid
    return (a + b) / 2, f((a + b) / 2)


def gate_rows(name, t, mx, q95, copies, L, s_plant=S_PLANT, xc_plant=XC_PLANT):
    nul = t.nulls(nrng(f"{name}:null"), SHUF); rows = []
    sr, vr = calibrate(t, RARE[0], RARE[1], "rare", s_plant, f"{name}:rare"); sc, vc = calibrate(t, COMMON[0], COMMON[1], "common", xc_plant, f"{name}:common")
    cnt = {}
    for kind, lo, hi, s in (("shuffled", 0, 0, 0.), ("rare", RARE[0], RARE[1], sr), ("common", COMMON[0], COMMON[1], sc)):
        rng = nrng(f"{name}:{kind}"); res = []; Ss = []
        for _ in range(copies):
            S = t.S(t.deal(rng, lo, hi, s)); Ss.append(S); res.append(call(S, t.p_high(S, nul), mx, q95))
        cnt[kind] = {x: res.count(x) for x in ("above", "natural-like", "undecided")}; cnt[kind]["meanS"] = float(np.mean(Ss)); cnt[kind]["sdS"] = float(np.std(Ss))
    k = copies / 1000
    def row(g, n, bar, ok, up=True): return [name, g, n, copies, bar, ("pass" if ok else "FAIL") if (L == "B" or not up) else ("pass" if ok else "info-FAIL")]
    rows += [row("shuffled copy called above", cnt["shuffled"]["above"], round(G_SHUF_ABOVE * k), cnt["shuffled"]["above"] <= G_SHUF_ABOVE * k),
             row("common-burst plant called natural-like", cnt["common"]["natural-like"], round(G_COMMON_NL * k), cnt["common"]["natural-like"] >= G_COMMON_NL * k),
             row("rare-burst plant (S +.25) called above", cnt["rare"]["above"], round(G_RARE * k), cnt["rare"]["above"] >= G_RARE * k),
             row("common-burst plant (X_common +.5) called above", cnt["common"]["above"], round(G_COMMON_ABOVE * k), cnt["common"]["above"] <= G_COMMON_ABOVE * k),
             [name, "info: shuffled copy called natural-like", cnt["shuffled"]["natural-like"], copies, "", "info"],
             [name, "info: natural max / q95", f"{mx:.4f}/{q95:.4f}", copies, "", "info"],
             [name, "info: calibrated S / X_common", f"{vr:.4f}/{vc:.4f}", copies, f"{s_plant}/{xc_plant}", "info"],
             [name, "info: shuffled S mean/sd", f"{cnt['shuffled']['meanS']:.4f}/{cnt['shuffled']['sdS']:.4f}", copies, "", "info"],
             [name, "info: rare plant S mean/sd", f"{cnt['rare']['meanS']:.4f}/{cnt['rare']['sdS']:.4f}", copies, "", "info"],
             [name, "info: null S sd, 99th pct", f"{float(np.std(nul)):.4f}/{float(np.quantile(nul, .99)):.4f}", SHUF, "", "info"]]
    print(name, {k_: v for k_, v in cnt.items()}, "cal", f"{vr:.3f}/{vc:.3f}", "thr", f"{mx:.3f}/{q95:.3f}", flush=True)
    return rows


def cell_setup(P, dl, idx):
    name = sorted(cell_tokens(P))[int(idx)]; ws = cell_tokens(P)[name]; t = Txt(ws); rows = ref_table(dl, t.n); mx, q95, _ = thresholds(rows); return name, t, rows, mx, q95


def cmd_reader(P, dl, out):
    rows = [["cell", "tokens", "windows", "types_top300_min_count", "rank20_count", "rank100_count", "rank300_count", "natural_stretches", "natural_max_S", "natural_q95_S", "natural_median_S", "natural_positive"]]
    for i, name in enumerate(sorted(cell_tokens(P))):
        t = Txt(cell_tokens(P)[name]); ref = ref_table(dl, t.n); mx, q95, s57 = thresholds(ref)
        rows.append([name, t.n, t.nwin, int(t.c[-1]), int(t.c[19]), int(t.c[99]), int(t.c[299]), len(s57), f"{mx:.4f}", f"{q95:.4f}", f"{float(np.median(s57)):.4f}", int((s57 > 0).sum())])
    with (out / "reader.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(map(str, r)))


def cmd_gates(P, dl, out, arg, copies=COPIES, quiet=False):
    name, t, ref, mx, q95 = cell_setup(P, dl, arg); L = name[-1]; rows = gate_rows(name, t, mx, q95, copies, L)
    if quiet:
        for r in rows: print(",".join(map(str, r)))
        return
    with (out / f"gates_{name}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def cmd_controls(P, dl, out, arg):
    name, t, ref, mx, q95 = cell_setup(P, dl, arg); L = name[-1]; rows = []; nul = t.nulls(nrng(f"{name}:ctlnull"), SHUF)
    for lang, i, S, tx in ref:
        others = [r[2] for r in ref if r[1] % 2 == 0 and r[0] != lang]; thr = max(others); p = tx.p_high(S, tx.nulls(nrng(f"{name}:{lang}:{i}"), SHUF))
        rows.append([name, lang, i, f"{S:.4f}", f"{thr:.4f}", f"{p:.4f}", call(S, p, thr, q95)])
    with (out / f"ctl_{name}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def merge_gates(out):
    rows = [r for p in sorted(out.glob("gates_*.csv")) for r in csv.reader(open(p))]
    with (out / "gates.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["cell", "gate", "count", "of", "bar", "result"]); w.writerows(rows)
    print(len(rows), "gate rows,", sum(r[-1] == "FAIL" for r in rows), "B FAIL,", sum(r[-1] == "info-FAIL" for r in rows), "A info-FAIL")
    [print(r) for r in rows if r[-1] in ("FAIL", "info-FAIL")]


def merge_controls(out):
    rows = [r for p in sorted(out.glob("ctl_*.csv")) for r in csv.reader(open(p))]
    with (out / "controls_stretches.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["cell", "lang", "pos", "S", "other_langs_max", "p_high", "call"]); w.writerows(rows)
    ck = []
    for cell in sorted({r[0] for r in rows}):
        rr = [r for r in rows if r[0] == cell]; ref = [r for r in rr if int(r[2]) % 2 == 0]; held = [r for r in rr if int(r[2]) % 2 == 1]
        na = sum(r[6] == "above" for r in ref); ha = sum(r[6] == "above" for r in held)
        up = "pass" if cell.endswith("B") else "info"
        ck += [[cell, "reference stretches called above (leave one language out)", len(ref), na, C_NAT, up if na <= C_NAT else ("FAIL" if cell.endswith("B") else "info-FAIL")],
               [cell, "held-out positions called above", len(held), ha, C_HELD, up if ha <= C_HELD else ("FAIL" if cell.endswith("B") else "info-FAIL")]]
    with (out / "controls.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["cell", "control", "units", "calls", "bar", "result"]); w.writerows(ck)
    for r in ck: print(",".join(map(str, r)))


def cmd_det(out, args):
    import filecmp
    rows = [["file", "identical"]] + [[nm, filecmp.cmp(out / nm, Path(args[0]) / nm, shallow=False)] for nm in args[1:]]
    with (out / "determinism.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(r)


def cmd_score(P, dl, out):
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest(): sys.exit("plan changed")
    for need in ("gates.csv", "controls.csv", "determinism.csv"):
        if not (out / need).exists(): sys.exit(f"missing {need}")
    bad = [r for r in csv.DictReader(open(out / "gates.csv")) if r["result"] == "FAIL"] + [r for r in csv.DictReader(open(out / "controls.csv")) if r["result"] == "FAIL"] + [r for r in csv.DictReader(open(out / "determinism.csv")) if r["identical"] != "True"]
    failed = bool(bad)
    rows, calls = [["cell", "tokens", "X_common", "X_rare", "S", "p_high", "natural_max", "natural_q95", "call"]], {}
    for i, name in enumerate(sorted(cell_tokens(P))):
        n, t, ref, mx, q95 = cell_setup(P, dl, i); ws = cell_tokens(P)[name][:t.n]; ids = {}
        arr = np.array([ids.setdefault(w, len(ids)) for w in ws]); cnt = np.bincount(arr); order = np.argsort(-cnt, kind="stable"); rk = np.empty(len(cnt), dtype=np.int64); rk[order] = np.arange(len(cnt))
        assert (np.minimum(rk[arr], NTOP) == t.rank).all()
        M = t.counts(t.rank); xc, xr = t.X(M); S = xr - xc; nul = t.nulls(nrng(f"score:{name}"), SHUF); p = t.p_high(S, nul); c = call(S, p, mx, q95); calls[name] = c
        rows.append([name, t.n, f"{xc:.4f}", f"{xr:.4f}", f"{S:.4f}", f"{p:.4f}", f"{mx:.4f}", f"{q95:.4f}", c]); print(",".join(map(str, rows[-1])), flush=True)
    with (out / "scores.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    b = [calls[f"{r}-B"] for r in READINGS]
    v = "supported" if all(x == "above" for x in b) else ("refuted" if all(x == "natural-like" for x in b) else "undecided")
    if failed: v = f"control-failed (B reading, descriptive and outside the verdict: {v})"
    print("verdict", v, calls); (out / "verdict.txt").write_text(f"{v}\n{calls}\n")


def cmd_beside(P, dl, repo, out):
    rows = [["part", "text", "tokens", "X_common", "X_rare", "S", "p_high", "call_vs_cell_natural_range"]]
    for i, name in enumerate(sorted(cell_tokens(P))):
        n, t, ref, mx, q95 = cell_setup(P, dl, i)
        if not name.endswith("B") or not name.startswith("ZL3b"): continue
        texts = [(f"timm-{k:02d}", [w for l in tl if l for w in l]) for k, tl in enumerate(B.timm())] + [("naibbe", [w for l in B.naibbe(repo) if l for w in l])]
        dante = [w for l in (Path(dl) / "verse/dante.txt").read_text(errors="ignore").split("\n")[400:] for w in re.findall(r"[a-zà-ÿ]+", l.lower())]
        texts.append(("dante", dante))
        for nm, ws in texts:
            if len(ws) < t.n: continue
            x = Txt(ws[:t.n]); xc, xr = x.X(x.counts(x.rank)); S = xr - xc; p = x.p_high(S, x.nulls(nrng(f"beside:{nm}"), 300)); rows.append(["generated" if nm != "dante" else "verse", nm, x.n, f"{xc:.4f}", f"{xr:.4f}", f"{S:.4f}", f"{p:.4f}", call(S, p, mx, q95)])
    with (out / "beside.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(map(str, r)))


def main():
    repo, dl, out, step = sys.argv[1:5]; arg = sys.argv[5] if len(sys.argv) > 5 else None; out = Path(out); out.mkdir(parents=True, exist_ok=True)
    if step == "merge":
        if list(out.glob("gates_*.csv")): merge_gates(out)
        if list(out.glob("ctl_*.csv")): merge_controls(out)
        return
    if step == "det": return cmd_det(out, sys.argv[5:])
    P = T.load(repo)
    {"reader": lambda: cmd_reader(P, dl, out), "dry": lambda: cmd_gates(P, dl, out, arg, 200, True), "gates": lambda: cmd_gates(P, dl, out, arg), "controls": lambda: cmd_controls(P, dl, out, arg),
     "score": lambda: cmd_score(P, dl, out), "beside": lambda: cmd_beside(P, dl, repo, out)}[step]()


if __name__ == "__main__": main()
