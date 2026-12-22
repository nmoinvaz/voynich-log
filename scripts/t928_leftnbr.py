"""T928: are the manuscript's common words as free on their left side as natural function words? Plan: results/t928/plan.md.
Usage: t928_leftnbr.py REPO DL OUTDIR STEP [arg]
STEP: reader | dry i | gates i | controls i | merge | det DIR NAME.. | score | beside
Plants and controls never compute L on a manuscript's own token order. score refuses unless plan.sha256 matches plan.md and the
gate, control and determinism files exist. A cells' gates are information only."""
import csv, hashlib, random, re, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t865_alternation as T
B = T.B

SEED = 928
READINGS = T.READINGS
NTOP = 300
COMMON, RARE = (0, 20), (100, 300)
HOME = (20, 100)
HSIZE = 3
PS = .0025
EXK, SHUF, CAL_COPIES, CAL_ITERS, COPIES = 200, 1000, 8, 14, 1000
L_RARE, L_COMMON = .18, -.06
G_SHUF_BELOW, G_RARE_NL, G_COMMON_BELOW, G_COMMON_NL = 10, 900, 900, 100
C_NAT_BELOW, C_NAT_NL, C_HELD_NL = 6, 48, 30
_BT = {}


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


class Txt:
    """Words as ranks by count (ties by first appearance). dist() gives distinct left and right neighbor types per top-NTOP rank."""
    def __init__(self, ws):
        self.n = len(ws); ids, arr = {}, np.empty(self.n, dtype=np.int64)
        for i, w in enumerate(ws): arr[i] = ids.setdefault(w, len(ids))
        cnt = np.bincount(arr); order = np.argsort(-cnt, kind="stable"); rk = np.empty(len(cnt), dtype=np.int64); rk[order] = np.arange(len(cnt))
        self.r = rk[arr]; self.V = len(cnt); self.c = cnt[order].astype(float); self.ex = None

    def dist(self, r):
        V, out = self.V, np.zeros((2, NTOP)); a, b = r[:-1], r[1:]
        m = b < NTOP; u = np.unique(b[m] * V + a[m]); out[0] = np.bincount(u // V, minlength=NTOP)[:NTOP]
        m = a < NTOP; u = np.unique(a[m] * V + b[m]); out[1] = np.bincount(u // V, minlength=NTOP)[:NTOP]
        return out

    def fit(self, rng, K=EXK):
        self.ex = np.mean([self.dist(rng.permutation(self.r)) for _ in range(K)], axis=0); return self

    def X(self, d, k):
        return tuple(float(d[k, a:b].sum() / self.ex[k, a:b].sum() - 1) for a, b in (COMMON, RARE))

    def L(self, d, k=0):
        xc, xr = self.X(d, k); return xc - xr

    def nulls(self, rng, D):
        out = np.empty(D)
        for i in range(D): out[i] = self.L(self.dist(rng.permutation(self.r)))
        return np.sort(out)

    def p_low(self, L, nul): return (1 + int(np.searchsorted(nul, L, side="right"))) / (1 + len(nul))

    def copy(self, rng, kind, s):
        """Shuffled copy; kind rare/common gives each type of that band a home set of HSIZE neighbors, put to its left with chance s."""
        a = rng.permutation(self.r)
        if kind == "shuffled" or s <= 0: return a
        lo, hi = RARE if kind == "rare" else COMMON; hl, hh = HOME
        w = self.c[hl:hh] / self.c[hl:hh].sum(); home = {k: hl + rng.choice(hh - hl, HSIZE, replace=False, p=w) for k in range(lo, hi)}
        order = np.argsort(a, kind="stable"); st = np.searchsorted(a[order], np.arange(hh + 1)); pos = {t: order[st[t]:st[t + 1]] for t in range(hl, hh)}
        idx = np.nonzero((a >= lo) & (a < hi) & (np.arange(len(a)) > 0))[0]; take = idx[rng.random(len(idx)) < s]
        al = a.tolist()
        for i in take.tolist():
            k = al[i]
            if not (lo <= k < hi): continue
            t = int(home[k][rng.integers(HSIZE)])
            if al[i - 1] == t: continue
            lst = pos[t]
            for _ in range(3):
                j = int(lst[rng.integers(len(lst))])
                if al[j] == t and j != i - 1 and j != i:
                    al[i - 1], al[j] = al[j], al[i - 1]; break
        return np.array(al, dtype=np.int64)


def bible(dl, lang):
    if lang not in _BT: _BT[lang] = B.bible_tokens(dl, lang)
    return _BT[lang]


def cell_tokens(P):
    return {f"{r}-{L}": [w for pg in P[r][0][L] for l in pg for w in l] for r in READINGS for L in ("A", "B")}


def ref_table(dl, n, cache={}):
    if n not in cache:
        rows = []
        for lang in B.NAT:
            ws, st = bible(dl, lang)
            for i, (a, _b) in enumerate(B.stretches(ws, st, n)):
                t = Txt(a).fit(nrng(f"ref:{n}:{lang}:{i}")); rows.append((lang, i, t.L(t.dist(t.r)), t))
        cache[n] = rows
    return cache[n]


def thresholds(rows, skip=None):
    v = np.array([r[2] for r in rows if r[1] % 2 == 0 and r[0] != skip]); return float(v.min()), float(np.quantile(v, .05)), v


def call(L, p, mn, q05):
    return "below natural" if (L < mn and p <= PS) else ("natural-like" if L >= q05 else "undecided")


def calibrate(t, kind, target, label):
    def f(s): return float(np.mean([t.L(t.dist(t.copy(nrng(f"{label}:cal{j}"), kind, s))) for j in range(CAL_COPIES)]))
    a, b = 0., 1.
    for _ in range(CAL_ITERS):
        mid = (a + b) / 2
        if (f(mid) < target) == (kind == "rare"): a = mid
        else: b = mid
    s = (a + b) / 2; return s, f(s)


def gate_rows(name, t, mn, q05, copies, L_):
    t.fit(nrng(f"{name}:ex")); nul = t.nulls(nrng(f"{name}:null"), SHUF)
    sr, vr = calibrate(t, "rare", L_RARE, f"{name}:rare"); sc, vc = calibrate(t, "common", L_COMMON, f"{name}:common"); cnt = {}
    for kind, s in (("shuffled", 0.), ("rare", sr), ("common", sc)):
        rng = nrng(f"{name}:{kind}"); res = []; Ls = []
        for _ in range(copies):
            v = t.L(t.dist(t.copy(rng, kind, s))); Ls.append(v); res.append(call(v, t.p_low(v, nul), mn, q05))
        cnt[kind] = {x: res.count(x) for x in ("below natural", "natural-like", "undecided")}; cnt[kind]["mean"] = float(np.mean(Ls)); cnt[kind]["sd"] = float(np.std(Ls))
    k = copies / 1000
    def row(g, n, bar, ok): return [name, g, n, copies, bar, "pass" if ok else ("FAIL" if L_ == "B" else "info-FAIL")]
    rows = [row("shuffled copy called below natural", cnt["shuffled"]["below natural"], round(G_SHUF_BELOW * k), cnt["shuffled"]["below natural"] <= G_SHUF_BELOW * k),
            row(f"rare-restricted plant (L +{L_RARE}) called natural-like", cnt["rare"]["natural-like"], round(G_RARE_NL * k), cnt["rare"]["natural-like"] >= G_RARE_NL * k),
            row(f"common-restricted plant (L {L_COMMON}) called below natural", cnt["common"]["below natural"], round(G_COMMON_BELOW * k), cnt["common"]["below natural"] >= G_COMMON_BELOW * k),
            row("common-restricted plant called natural-like", cnt["common"]["natural-like"], round(G_COMMON_NL * k), cnt["common"]["natural-like"] <= G_COMMON_NL * k),
            [name, "info: shuffled copy called natural-like", cnt["shuffled"]["natural-like"], copies, "", "info"],
            [name, "info: natural min / q05", f"{mn:.4f}/{q05:.4f}", copies, "", "info"],
            [name, "info: calibrated L rare / common plant", f"{vr:.4f}/{vc:.4f}", copies, f"{L_RARE}/{L_COMMON}", "info"],
            [name, "info: home share s rare / common", f"{sr:.4f}/{sc:.4f}", copies, "", "info"],
            [name, "info: shuffled L mean/sd", f"{cnt['shuffled']['mean']:.4f}/{cnt['shuffled']['sd']:.4f}", copies, "", "info"],
            [name, "info: rare plant L mean/sd", f"{cnt['rare']['mean']:.4f}/{cnt['rare']['sd']:.4f}", copies, "", "info"],
            [name, "info: common plant L mean/sd", f"{cnt['common']['mean']:.4f}/{cnt['common']['sd']:.4f}", copies, "", "info"],
            [name, "info: null L sd, 0.25 pct", f"{float(np.std(nul)):.4f}/{float(np.quantile(nul, .0025)):.4f}", SHUF, "", "info"]]
    print(name, cnt, "s", f"{sr:.3f}/{sc:.3f}", "cal", f"{vr:.3f}/{vc:.3f}", "thr", f"{mn:.3f}/{q05:.3f}", flush=True)
    return rows


def cell_setup(P, dl, idx):
    name = sorted(cell_tokens(P))[int(idx)]; t = Txt(cell_tokens(P)[name]); rows = ref_table(dl, t.n); mn, q05, _ = thresholds(rows); return name, t, rows, mn, q05


def cmd_reader(P, dl, out):
    rows = [["cell", "tokens", "types", "rank20_count", "rank100_count", "rank300_count", "natural_stretches", "natural_min_L", "natural_q05_L", "natural_median_L", "natural_max_L"]]
    for name in sorted(cell_tokens(P)):
        t = Txt(cell_tokens(P)[name]); ref = ref_table(dl, t.n); mn, q05, v = thresholds(ref)
        rows.append([name, t.n, t.V, int(t.c[19]), int(t.c[99]), int(t.c[299]), len(v), f"{mn:.4f}", f"{q05:.4f}", f"{float(np.median(v)):.4f}", f"{float(v.max()):.4f}"])
    with (out / "reader.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(map(str, r)))


def cmd_gates(P, dl, out, arg, copies=COPIES, quiet=False):
    name, t, ref, mn, q05 = cell_setup(P, dl, arg); rows = gate_rows(name, t, mn, q05, copies, name[-1])
    if quiet:
        for r in rows: print(",".join(map(str, r)))
        return
    with (out / f"gates_{name}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def cmd_controls(P, dl, out, arg):
    name, t, ref, mn, q05 = cell_setup(P, dl, arg); rows = []
    for lang, i, L, tx in ref:
        mo, qo, _ = thresholds([r for r in ref if r[0] != lang]) if i % 2 == 0 else (mn, q05, None)
        p = tx.p_low(L, tx.nulls(nrng(f"{name}:{lang}:{i}"), SHUF)) if L < mo else 1.0
        rows.append([name, lang, i, f"{L:.4f}", f"{mo:.4f}", f"{qo:.4f}", f"{p:.4f}", call(L, p, mo, qo)])
    with (out / f"ctl_{name}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def merge_gates(out):
    rows = [r for p in sorted(out.glob("gates_*.csv")) for r in csv.reader(open(p))]
    with (out / "gates.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["cell", "gate", "count", "of", "bar", "result"]); w.writerows(rows)
    print(len(rows), "gate rows,", sum(r[-1] == "FAIL" for r in rows), "B FAIL,", sum(r[-1] == "info-FAIL" for r in rows), "A info-FAIL")
    [print(r) for r in rows if r[-1] in ("FAIL", "info-FAIL")]


def merge_controls(out):
    rows = [r for p in sorted(out.glob("ctl_*.csv")) for r in csv.reader(open(p))]
    with (out / "controls_stretches.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["cell", "lang", "pos", "L", "other_langs_min", "other_langs_q05", "p_low", "call"]); w.writerows(rows)
    ck = []
    for cell in sorted({r[0] for r in rows}):
        rr = [r for r in rows if r[0] == cell]; ref = [r for r in rr if int(r[2]) % 2 == 0]; held = [r for r in rr if int(r[2]) % 2 == 1]
        def res(ok): return "pass" if ok else ("FAIL" if cell.endswith("B") else "info-FAIL")
        nb = sum(r[7] == "below natural" for r in ref); nn = sum(r[7] == "natural-like" for r in ref); hb = sum(r[7] == "below natural" for r in held); hn = sum(r[7] == "natural-like" for r in held)
        ck += [[cell, "reference stretches called below natural (leave one language out)", len(ref), nb, C_NAT_BELOW, res(nb <= C_NAT_BELOW)],
               [cell, "reference stretches called natural-like (leave one language out)", len(ref), nn, C_NAT_NL, res(nn >= C_NAT_NL)],
               [cell, "held-out positions called below natural", len(held), hb, C_NAT_BELOW, res(hb <= C_NAT_BELOW)],
               [cell, "held-out positions called natural-like", len(held), hn, C_HELD_NL, res(hn >= C_HELD_NL)]]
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
    rows, calls = [["cell", "tokens", "L_left", "X_common_left", "X_rare_left", "L_right", "p_low", "p_high", "natural_min", "natural_q05", "call"]], {}
    for i, name in enumerate(sorted(cell_tokens(P))):
        n, t, ref, mn, q05 = cell_setup(P, dl, i); t.fit(nrng(f"score:{name}:ex")); d = t.dist(t.r); xc, xr = t.X(d, 0); L = xc - xr; Lr = t.L(d, 1)
        nul = t.nulls(nrng(f"score:{name}"), SHUF); pl = t.p_low(L, nul); ph = (1 + len(nul) - int(np.searchsorted(nul, L, side="left"))) / (1 + len(nul)); c = call(L, pl, mn, q05); calls[name] = c
        rows.append([name, t.n, f"{L:.4f}", f"{xc:.4f}", f"{xr:.4f}", f"{Lr:.4f}", f"{pl:.4f}", f"{ph:.4f}", f"{mn:.4f}", f"{q05:.4f}", c]); print(",".join(map(str, rows[-1])), flush=True)
    with (out / "scores.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    b = [calls[f"{r}-B"] for r in READINGS]
    v = "supported" if all(x == "below natural" for x in b) else ("refuted" if all(x == "natural-like" for x in b) else "undecided")
    if bad: v = f"control-failed (B reading, descriptive and outside the verdict: {v})"
    print("verdict", v, calls); (out / "verdict.txt").write_text(f"{v}\n{calls}\n")


def cmd_beside(P, dl, repo, out):
    rows = [["part", "text", "tokens", "L_left", "L_right", "p_low", "call_vs_cell_natural_range"]]
    for i, name in enumerate(sorted(cell_tokens(P))):
        if name != "ZL3b-B": continue
        n, t, ref, mn, q05 = cell_setup(P, dl, i)
        texts = [(f"timm-{k:02d}", [w for l in tl if l for w in l]) for k, tl in enumerate(B.timm())] + [("naibbe", [w for l in B.naibbe(repo) if l for w in l])]
        texts.append(("dante", [w for l in (Path(dl) / "verse/dante.txt").read_text(errors="ignore").split("\n")[400:] for w in re.findall(r"[a-zà-ÿ]+", l.lower())]))
        for nm, ws in texts:
            if len(ws) < t.n: continue
            x = Txt(ws[:t.n]).fit(nrng(f"beside:{nm}:ex"), 100); d = x.dist(x.r); L = x.L(d, 0); p = x.p_low(L, x.nulls(nrng(f"beside:{nm}"), SHUF))
            rows.append(["generated" if nm != "dante" else "verse", nm, x.n, f"{L:.4f}", f"{x.L(d, 1):.4f}", f"{p:.4f}", call(L, p, mn, q05)])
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
