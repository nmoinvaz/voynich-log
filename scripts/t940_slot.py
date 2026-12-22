"""T940: does a slot-class null account for the Voynich's low non-adjacent glyph repeat share? Plan: results/t940/plan.md.
Usage: t940_slot.py REPO DL OUTDIR STEP [arg]
STEP: reader | natref | dry i | gates i | controls i | merge | det DIR NAME.. | score | beside
Plants and controls never compute D on a manuscript's own spellings. score refuses unless plan.sha256 matches plan.md and the
gate, control and determinism files exist. A cells' gates are information only."""
import csv, hashlib, random, re, sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t865_alternation as T
B = T.B

SEED = 940
READINGS = T.READINGS
MINLEN = 4
KBIN = 5
CORE, MANTLE = {"k", "t", "p", "f", "ckh", "cth", "cph", "cfh"}, {"ch", "sh", "e"}
PS = .0025
EXK, SHUF, CAL_COPIES, CAL_ITERS, COPIES = 20, 1000, 8, 14, 1000
PLANT = {"A": {"below": -.14, "above": .12}, "B": {"below": -.12, "above": .11}}
G_SHUF_OUT, G_PLANT_CALL, G_PLANT_NL = 10, 900, 100
C_REF_OUT, C_HELD_OUT, C_NAT_NL, C_HELD_NL = 9, 6, 44, 29
_BT = {}
TOK = B.TOK if hasattr(B.TOK, "findall") else re.compile(B.TOK)


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


def rep_mask(M):
    L = M.shape[1]; r = np.zeros(len(M), bool)
    for d in range(2, L): r |= (M[:, :L - d] == M[:, d:]).any(axis=1)
    return r


class Lex:
    """Types of MINLEN+ glyphs by length class, glyphs as ids, with token counts. R = share of types holding a non-adjacent repeat.
    mode "pos": slot class of a glyph = one of KBIN bins of its mean relative position over the scored types (equal glyph counts);
    "stolfi": core / mantle / crust layers; None: no classes. The null shuffles glyphs among positions of the same class."""
    def __init__(self, ws, mode="pos"):
        self.n = len(ws); c = Counter(ws); ids = {}; byl = {}
        for w in sorted(c):
            g = TOK.findall(w)
            if "".join(g) != w: g = list(w)
            if len(g) < MINLEN: continue
            byl.setdefault(len(g), []).append(([ids.setdefault(x, len(ids)) for x in g], c[w]))
        self.M = {L: np.array([a for a, _ in v], dtype=np.int16) for L, v in sorted(byl.items())}
        self.W = {L: np.array([b for _, b in v], dtype=float) for L, v in sorted(byl.items())}
        self.nt = sum(len(m) for m in self.M.values()); self.wt = sum(w.sum() for w in self.W.values())
        self.pool = np.concatenate([m.ravel() for m in self.M.values()]); self.m = None; self.mode = mode; self.ids = ids
        self.sizes = [m.size for m in self.M.values()]; self.flat_cls = None
        if mode:
            cl = self.classes(); self.flat_cls = np.concatenate([np.vectorize(cl.__getitem__, otypes=[np.int16])(m).ravel() for m in self.M.values()])
            self.cidx = [np.nonzero(self.flat_cls == k)[0] for k in range(int(self.flat_cls.max()) + 1)]

    def classes(self):
        if self.mode == "stolfi":
            return {i: (2 if g in CORE else 1 if g in MANTLE else 0) for g, i in self.ids.items()}
        pos, tot = {}, {}
        for L, M in self.M.items():
            for j in range(L):
                for g in M[:, j].tolist(): pos[g] = pos.get(g, 0.) + (j + .5) / L; tot[g] = tot.get(g, 0) + 1
        n = sum(tot.values()); cls = {}; cum = 0
        for g in sorted(pos, key=lambda g: (pos[g] / tot[g], g)):
            cls[g] = min(KBIN - 1, int(cum * KBIN / n)); cum += tot[g]
        return cls

    def R(self, M=None):
        M = M or self.M; a = sum(int(rep_mask(m).sum()) for m in M.values()); b = sum(float(self.W[L][rep_mask(m)].sum()) for L, m in M.items())
        return a / self.nt, b / self.wt

    def shuffled(self, rng):
        if not self.mode: return {L: rng.permutation(m.ravel()).reshape(m.shape) for L, m in self.M.items()}
        flat = np.concatenate([m.ravel() for m in self.M.values()]); new = flat.copy()
        for idx in self.cidx: new[idx] = flat[rng.permutation(idx)]
        out, o = {}, 0
        for (L, M), n in zip(self.M.items(), self.sizes): out[L] = new[o:o + n].reshape(M.shape); o += n
        return out

    def fit(self, rng, K=EXK):
        v = np.array([self.R(self.shuffled(rng)) for _ in range(K)]); self.m = v.mean(axis=0); return self

    def D(self, M=None):
        r, rt = self.R(M); return r - self.m[0], rt - self.m[1]

    def nulls(self, rng, K):
        return np.sort(np.array([self.R(self.shuffled(rng))[0] for _ in range(K)]) - self.m[0])

    def p_low(self, D, nul): return (1 + int(np.searchsorted(nul, D, side="right"))) / (1 + len(nul))
    def p_high(self, D, nul): return (1 + len(nul) - int(np.searchsorted(nul, D, side="left"))) / (1 + len(nul))

    def plant(self, rng, kind, s):
        """Glyph-shuffled lexicon, then each type with a repeat (below) loses it, or each type without one (above) gets one, with chance s."""
        out = self.shuffled(rng)
        if s <= 0: return out
        for L, M in out.items():
            r = rep_mask(M)
            if kind == "below":
                rows = np.nonzero(r & (rng.random(len(M)) < s))[0]
                if not len(rows): continue
                sub = M[rows]; eq = np.zeros(sub.shape, bool)
                for j in range(2, L): eq[:, j] = (sub[:, :j - 1] == sub[:, j:j + 1]).any(axis=1)
                col = eq.argmax(axis=1); todo = np.arange(len(rows))
                for _ in range(8):
                    c = self.pool[rng.integers(len(self.pool), size=len(todo))]
                    ok = ~(sub[todo] == c[:, None]).any(axis=1); sub[todo[ok], col[todo[ok]]] = c[ok]; todo = todo[~ok]
                    if not len(todo): break
                M[rows] = sub
            else:
                rows = np.nonzero(~r & (rng.random(len(M)) < s))[0]
                if not len(rows): continue
                j = rng.integers(2, L, size=len(rows)); i = (rng.random(len(rows)) * (j - 1)).astype(int)
                M[rows, j] = M[rows, i]
        return out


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
                t = Lex(a).fit(nrng(f"ref:{n}:{lang}:{i}")); rows.append((lang, i, t.D()[0], t))
        cache[n] = rows
    return cache[n]


def thresholds(rows, skip=None):
    v = np.array([r[2] for r in rows if r[1] % 2 == 0 and r[0] != skip])
    return float(v.min()), float(np.quantile(v, .05)), float(np.quantile(v, .95)), float(v.max()), v


def call(D, pl, ph, th):
    mn, q05, q95, mx = th
    if D < mn and pl <= PS: return "below natural"
    if D > mx and ph <= PS: return "above natural"
    return "natural-like" if q05 <= D <= q95 else "undecided"


def calibrate(t, kind, target, label):
    def f(s): return float(np.mean([t.D(t.plant(nrng(f"{label}:cal{j}"), kind, s))[0] for j in range(CAL_COPIES)]))
    a, b = 0., 1.
    for _ in range(CAL_ITERS):
        mid = (a + b) / 2
        if (f(mid) > target) == (kind == "below"): a = mid
        else: b = mid
    s = (a + b) / 2; return s, f(s)


def gate_rows(name, t, th, copies, cls, targets):
    t.fit(nrng(f"{name}:ex")); nul = t.nulls(nrng(f"{name}:null"), SHUF); cnt = {}; cal = {}
    for kind in ("shuffled", "below", "above"):
        s = 0.
        if kind != "shuffled": s, v = calibrate(t, kind, targets[kind], f"{name}:{kind}"); cal[kind] = (s, v)
        rng = nrng(f"{name}:{kind}"); res = []; Ds = []
        for _ in range(copies):
            d = t.D(t.plant(rng, kind if kind != "shuffled" else "below", s))[0]; Ds.append(d); res.append(call(d, t.p_low(d, nul), t.p_high(d, nul), th))
        cnt[kind] = {x: res.count(x) for x in ("below natural", "above natural", "natural-like", "undecided")}; cnt[kind]["mean"] = float(np.mean(Ds)); cnt[kind]["sd"] = float(np.std(Ds))
    k = copies / 1000
    def row(g, n, bar, ok): return [name, g, n, copies, bar, "pass" if ok else ("FAIL" if cls == "B" else "info-FAIL")]
    so = cnt["shuffled"]["below natural"] + cnt["shuffled"]["above natural"]
    rows = [row("shuffled lexicon called outside natural", so, round(G_SHUF_OUT * k), so <= G_SHUF_OUT * k),
            row(f"below plant (D {targets['below']}) called below natural", cnt["below"]["below natural"], round(G_PLANT_CALL * k), cnt["below"]["below natural"] >= G_PLANT_CALL * k),
            row("below plant called natural-like", cnt["below"]["natural-like"], round(G_PLANT_NL * k), cnt["below"]["natural-like"] <= G_PLANT_NL * k),
            row(f"above plant (D +{targets['above']}) called above natural", cnt["above"]["above natural"], round(G_PLANT_CALL * k), cnt["above"]["above natural"] >= G_PLANT_CALL * k),
            row("above plant called natural-like", cnt["above"]["natural-like"], round(G_PLANT_NL * k), cnt["above"]["natural-like"] <= G_PLANT_NL * k),
            [name, "info: shuffled lexicon called natural-like", cnt["shuffled"]["natural-like"], copies, "", "info"],
            [name, "info: natural min / q05 / q95 / max", "/".join(f"{x:.4f}" for x in th), copies, "", "info"],
            [name, "info: calibrated D below / above plant", f"{cal['below'][1]:.4f}/{cal['above'][1]:.4f}", copies, f"{targets['below']}/{targets['above']}", "info"],
            [name, "info: change share s below / above", f"{cal['below'][0]:.4f}/{cal['above'][0]:.4f}", copies, "", "info"],
            [name, "info: shuffled D mean/sd", f"{cnt['shuffled']['mean']:.4f}/{cnt['shuffled']['sd']:.4f}", copies, "", "info"],
            [name, "info: below plant D mean/sd", f"{cnt['below']['mean']:.4f}/{cnt['below']['sd']:.4f}", copies, "", "info"],
            [name, "info: above plant D mean/sd", f"{cnt['above']['mean']:.4f}/{cnt['above']['sd']:.4f}", copies, "", "info"],
            [name, "info: null D sd, 0.25 / 99.75 pct", f"{float(np.std(nul)):.4f}/{float(np.quantile(nul, .0025)):.4f}/{float(np.quantile(nul, .9975)):.4f}", SHUF, "", "info"]]
    print(name, cnt, "cal", {k_: (round(v[0], 3), round(v[1], 3)) for k_, v in cal.items()}, "thr", "/".join(f"{x:.3f}" for x in th), flush=True)
    return rows


def cell_setup(P, dl, idx):
    name = sorted(cell_tokens(P))[int(idx)]; t = Lex(cell_tokens(P)[name]); rows = ref_table(dl, t.n); th = thresholds(rows)[:4]
    return name, t, rows, th


def targets_for(name):
    return PLANT[name[-1]]


def cmd_natref(dl, out, P):
    rows = [["cell", "tokens", "types_4plus", "stretches", "min", "q05", "median", "q95", "max"]]
    for name in sorted(cell_tokens(P)):
        n = len(cell_tokens(P)[name]); ref = ref_table(dl, n); mn, q05, q95, mx, v = thresholds(ref)
        rows.append([name, n, "", len(v), f"{mn:.4f}", f"{q05:.4f}", f"{float(np.median(v)):.4f}", f"{q95:.4f}", f"{mx:.4f}"])
    with (out / "natref.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(map(str, r)))


def cmd_reader(P, dl, out):
    rows = [["cell", "tokens", "types_4plus", "token_share_4plus", "natural_stretches", "natural_min", "natural_q05", "natural_median", "natural_q95", "natural_max"]]
    for name in sorted(cell_tokens(P)):
        t = Lex(cell_tokens(P)[name]); ref = ref_table(dl, t.n); mn, q05, q95, mx, v = thresholds(ref)
        rows.append([name, t.n, t.nt, f"{t.wt / t.n:.3f}", len(v), f"{mn:.4f}", f"{q05:.4f}", f"{float(np.median(v)):.4f}", f"{q95:.4f}", f"{mx:.4f}"])
    with (out / "reader.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(map(str, r)))


def cmd_gates(P, dl, out, arg, copies=COPIES, quiet=False):
    name, t, ref, th = cell_setup(P, dl, arg); rows = gate_rows(name, t, th, copies, name[-1], targets_for(name))
    if quiet:
        for r in rows: print(",".join(map(str, r)))
        return
    with (out / f"gates_{name}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def cmd_controls(P, dl, out, arg):
    name, t, ref, th = cell_setup(P, dl, arg); rows = []
    for lang, i, D, tx in ref:
        mn, q05, q95, mx = thresholds([r for r in ref if r[0] != lang])[:4] if i % 2 == 0 else th
        pl = ph = 1.0
        if D < mn or D > mx:
            nul = tx.nulls(nrng(f"{name}:{lang}:{i}"), SHUF); pl, ph = tx.p_low(D, nul), tx.p_high(D, nul)
        rows.append([name, lang, i, f"{D:.4f}", f"{mn:.4f}", f"{q05:.4f}", f"{q95:.4f}", f"{mx:.4f}", f"{pl:.4f}", f"{ph:.4f}", call(D, pl, ph, (mn, q05, q95, mx))])
    with (out / f"ctl_{name}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def merge_gates(out):
    rows = [r for p in sorted(out.glob("gates_*.csv")) for r in csv.reader(open(p))]
    with (out / "gates.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["cell", "gate", "count", "of", "bar", "result"]); w.writerows(rows)
    print(len(rows), "gate rows,", sum(r[-1] == "FAIL" for r in rows), "B FAIL,", sum(r[-1] == "info-FAIL" for r in rows), "A info-FAIL")
    [print(r) for r in rows if r[-1] in ("FAIL", "info-FAIL")]


def merge_controls(out):
    rows = [r for p in sorted(out.glob("ctl_*.csv")) for r in csv.reader(open(p))]
    with (out / "controls_stretches.csv").open("w", newline="") as f:
        w = csv.writer(f); w.writerow(["cell", "lang", "pos", "D", "other_langs_min", "q05", "q95", "max", "p_low", "p_high", "call"]); w.writerows(rows)
    ck = []
    for cell in sorted({r[0] for r in rows}):
        rr = [r for r in rows if r[0] == cell]; ref = [r for r in rr if int(r[2]) % 2 == 0]; held = [r for r in rr if int(r[2]) % 2 == 1]
        def res(ok): return "pass" if ok else ("FAIL" if cell.endswith("B") else "info-FAIL")
        def out_(x): return sum(r[10] in ("below natural", "above natural") for r in x)
        def nl(x): return sum(r[10] == "natural-like" for r in x)
        ck += [[cell, "reference stretches called outside natural (leave one language out)", len(ref), out_(ref), C_REF_OUT, res(out_(ref) <= C_REF_OUT)],
               [cell, "reference stretches called natural-like (leave one language out)", len(ref), nl(ref), C_NAT_NL, res(nl(ref) >= C_NAT_NL)],
               [cell, "held-out positions called outside natural", len(held), out_(held), C_HELD_OUT, res(out_(held) <= C_HELD_OUT)],
               [cell, "held-out positions called natural-like", len(held), nl(held), C_HELD_NL, res(nl(held) >= C_HELD_NL)]]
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
    rows, calls = [["cell", "tokens", "types_4plus", "R", "null_mean", "D", "D_token_weighted", "p_low", "p_high", "natural_min", "natural_q05", "natural_q95", "natural_max", "call"]], {}
    for i, name in enumerate(sorted(cell_tokens(P))):
        n, t, ref, th = cell_setup(P, dl, i); t.fit(nrng(f"score:{name}:ex")); R, Rt = t.R(); D, Dt = R - t.m[0], Rt - t.m[1]
        nul = t.nulls(nrng(f"score:{name}"), SHUF); pl, ph = t.p_low(D, nul), t.p_high(D, nul); c = call(D, pl, ph, th); calls[name] = c
        rows.append([name, t.n, t.nt, f"{R:.4f}", f"{t.m[0]:.4f}", f"{D:.4f}", f"{Dt:.4f}", f"{pl:.4f}", f"{ph:.4f}"] + [f"{x:.4f}" for x in th] + [c]); print(",".join(map(str, rows[-1])), flush=True)
    with (out / "scores.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    b = [calls[f"{r}-B"] for r in READINGS]
    v = "supported" if (all(x == "below natural" for x in b) or all(x == "above natural" for x in b)) else ("refuted" if all(x == "natural-like" for x in b) else "undecided")
    if bad: v = f"control-failed (B reading, descriptive and outside the verdict: {v})"
    print("verdict", v, calls); (out / "verdict.txt").write_text(f"{v}\n{calls}\n")


def cmd_beside(P, dl, repo, out):
    rows = [["part", "text", "tokens", "types_4plus", "D_slot", "D_slot_token_weighted", "p_low", "p_high", "call_vs_cell_natural_range", "D_plain", "D_stolfi", "D_stolfi_token_weighted"]]
    for i, name in enumerate(sorted(cell_tokens(P))):
        if name != "ZL3b-B": continue
        n, t, ref, th = cell_setup(P, dl, i)
        texts = [(f"timm-{k:02d}", [w for l in tl if l for w in l]) for k, tl in enumerate(B.timm())] + [("naibbe", [w for l in B.naibbe(repo) if l for w in l])]
        texts.append(("dante", [w for l in (Path(dl) / "verse/dante.txt").read_text(errors="ignore").split("\n")[400:] for w in re.findall(r"[a-zà-ÿ]+", l.lower())]))
        texts.append((name, cell_tokens(P)[name]))
        for nm, ws in texts:
            if len(ws) < t.n: continue
            ws = ws[:t.n]; x = Lex(ws).fit(nrng(f"beside:{nm}:ex")); D, Dt = x.D(); nul = x.nulls(nrng(f"beside:{nm}"), SHUF); pl, ph = x.p_low(D, nul), x.p_high(D, nul)
            pn = Lex(ws, None).fit(nrng(f"beside:{nm}:plain")); st = Lex(ws, "stolfi").fit(nrng(f"beside:{nm}:stolfi")); Ds, Dst = st.D()
            part = "manuscript" if nm == name else "generated" if nm != "dante" else "verse"
            rows.append([part, nm, x.n, x.nt, f"{D:.4f}", f"{Dt:.4f}", f"{pl:.4f}", f"{ph:.4f}", call(D, pl, ph, th), f"{pn.D()[0]:.4f}", f"{Ds:.4f}", f"{Dst:.4f}"])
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
    {"reader": lambda: cmd_reader(P, dl, out), "natref": lambda: cmd_natref(dl, out, P), "dry": lambda: cmd_gates(P, dl, out, arg, 200, True), "gates": lambda: cmd_gates(P, dl, out, arg),
     "controls": lambda: cmd_controls(P, dl, out, arg), "score": lambda: cmd_score(P, dl, out), "beside": lambda: cmd_beside(P, dl, repo, out)}[step]()


if __name__ == "__main__": main()
