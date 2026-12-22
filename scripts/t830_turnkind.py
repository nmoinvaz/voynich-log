"""T830: is the page-turn echo carried by the leaf flip or by the spread? Plan: results/t830/plan.md.
Usage: t830_turnkind.py REPO DL OUTDIR STEP
STEP: reader | gates | gatesnull | controls | score
reader prints transition counts by kind and the forward counts checked against T294; no split by kind.
gates and controls never print a manuscript Delta. score refuses unless plan.sha256 matches plan.md,
the gate and control files exist, and every gate and control passed."""
import csv, gzip, hashlib, random, re, sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t294_catchwords import one_edit  # noqa: E402

SEED, DRAWS, COPIES, ALPHA, BOOT, CHANCE = 830, 10000, 1000, .05, 10000, 200
READINGS = ("ZL3b", "IT2a")
PLANT = .12
KEEP = HERE.parent / "results/t830"


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


def parse(text):
    out, hdr, order = defaultdict(list), {}, []
    for raw in text.split("\n"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h: hdr[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])); order.append(h[1]); continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[5]); t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        ws = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if ws: out[m[1]].append((m[4], ws, m[3]))
    return out, hdr, order


class Corpus:
    def __init__(self, text):
        self.L, self.H, order = parse(text)
        self.pages = [p for p in order if self.L.get(p)]
        self.first, self.foot = {}, {}
        for p in self.pages:
            par = [ws for t, ws, _ in self.L[p] if t.startswith("P")]; lab = [w for t, ws, _ in self.L[p] if t.startswith("L") for w in ws]
            self.first[p] = [w for ws in par for w in ws][:3]
            self.foot[p] = (par[-1][-3:] if par else []) + lab

    def transitions(self): return list(zip(self.pages, self.pages[1:]))
    def join(self, a, b): return self.H[a].get("Q") != self.H[b].get("Q")

    def kinds(self):
        out = []
        for a, b in self.transitions():
            if self.join(a, b): continue
            ma, mb = re.fullmatch(r"f(\d+)([rv])", a), re.fullmatch(r"f(\d+)([rv])", b)
            if not (ma and mb): continue
            if ma[2] == "r" and mb[2] == "v" and ma[1] == mb[1]: out.append((a, b, "flip"))
            elif ma[2] == "v" and mb[2] == "r": out.append((a, b, "spread"))
        return out


def hit(a, b, exact=False):
    return any(len(x) >= 4 and len(y) >= 4 and (x == y if exact else one_edit(x, y)) for x in a for y in b)


def load(repo):
    dat = Path(repo) / "voynich_20261028/data"
    return {r: Corpus((dat / f"{r}-n.txt").read_text(encoding="utf-8")) for r in READINGS}


def delta_num(k, M, nf, ns): return k * ns - (M - k) * nf


def test(F, flip, rng, draws=DRAWS):
    """F: 0/1 per unit, flip: bool per unit. Returns Delta and the label-exchange two-sided p."""
    F = np.asarray(F); flip = np.asarray(flip, bool); nf, ns = int(flip.sum()), int((~flip).sum()); M = int(F.sum()); k = int(F[flip].sum())
    d = delta_num(k, M, nf, ns); nk = rng.hypergeometric(M, nf + ns - M, nf, draws)
    nd = nk * ns - (M - nk) * nf
    p = (1 + int(np.sum(np.abs(nd) >= abs(d)))) / (draws + 1)
    return {"nf": nf, "ns": ns, "kf": k, "ks": M - k, "rf": k / nf, "rs": (M - k) / ns, "delta": k / nf - (M - k) / ns, "p": p}


def eligible(foot):
    return any(len(w) >= 4 for w in foot)


def plant_F(F, flip, elig, rnd, kind):
    F = list(F); idx = [i for i, (f, e, fl) in enumerate(zip(F, elig, flip)) if not f and e and (fl == (kind == "flip"))]
    n = round(PLANT * sum(1 for fl in flip if fl == (kind == "flip")))
    for i in rnd.sample(idx, min(n, len(idx))): F[i] = 1
    return F


def unit_arrays(c):
    ks = c.kinds()
    F = [int(hit(c.foot[a], c.first[b])) for a, b, _ in ks]; flip = [k == "flip" for _, _, k in ks]; elig = [eligible(c.foot[a]) and bool(c.first[b]) for a, b, _ in ks]
    return ks, F, flip, elig


def cmd_reader(C, out):
    print("reader check (counts only)")
    for r in READINGS:
        c = C[r]; allt = c.transitions(); js = [t for t in allt if c.join(*t)]
        ex = sum(hit(c.foot[a], c.first[b], True) for a, b in allt); oe = sum(hit(c.foot[a], c.first[b]) for a, b in allt)
        ks = c.kinds(); nf = sum(k == "flip" for *_, k in ks); ns = len(ks) - nf
        print(f"{r}: transitions {len(allt)} exact {ex} one-edit {oe}; joins {len(js)}; within-quire {len(allt) - len(js)}; flip {nf} spread {ns} other {len(allt) - len(js) - len(ks)}")


def cmd_gates(C, out):
    rows = []
    for r in READINGS:
        c = C[r]; ks, F, flip, elig = unit_arrays(c); n = len(ks)
        calls = {"flip": 0, "spread": 0}
        for kind in calls:
            rnd, rng = prand(f"plant:{kind}:{r}"), nrng(f"plantnull:{kind}:{r}")
            for _ in range(COPIES):
                t = test(plant_F(F, flip, elig, rnd, kind), flip, rng)
                calls[kind] += (t["delta"] > 0 if kind == "flip" else t["delta"] < 0) and t["p"] <= ALPHA
        rnd, rng = prand(f"scramble:{r}"), nrng(f"scramblenull:{r}"); sc = 0
        for _ in range(COPIES):
            lab = list(flip); rnd.shuffle(lab); sc += test(F, lab, rng)["p"] <= ALPHA
        pl = plant_F(F, flip, elig, prand(f"swap:{r}"), "flip")
        a = test(pl, flip, nrng(f"swapnull:{r}")); b = test(pl, [not x for x in flip], nrng(f"swapnull:{r}"))
        swap = abs(a["delta"] + b["delta"]) < 1e-12 and a["delta"] != 0
        rows += [(r, "plant-flip", n, ALPHA, calls["flip"], COPIES, 800, "pass" if calls["flip"] >= 800 else "FAIL"),
                 (r, "plant-spread", n, ALPHA, calls["spread"], COPIES, 800, "pass" if calls["spread"] >= 800 else "FAIL"),
                 (r, "scramble", n, ALPHA, sc, COPIES, 70, "pass" if sc <= 70 else "FAIL"),
                 (r, "swap", n, "", int(swap), 1, 1, "pass" if swap else "FAIL")]
        for row in rows[-4:]: print(*row)
    with open(out / "gates.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["reading", "gate", "units", "alpha", "calls", "copies", "bar", "result"]); w.writerows(rows)


def cmd_gates_null(C, out):
    """Post-hoc diagnostic, not a gate: the same plants on randomly relabeled units, so the real kind difference cannot help or hide a plant."""
    rows = []
    for r in READINGS:
        c = C[r]; ks, F, flip, elig = unit_arrays(c); n = len(ks)
        for kind in ("flip", "spread"):
            rnd, rng = prand(f"nullplant:{kind}:{r}"), nrng(f"nullplantnull:{kind}:{r}"); calls = 0
            for _ in range(COPIES):
                lab = list(flip); rnd.shuffle(lab); t = test(plant_F(F, lab, elig, rnd, kind), lab, rng)
                calls += (t["delta"] > 0 if kind == "flip" else t["delta"] < 0) and t["p"] <= ALPHA
            rows.append((r, f"null-plant-{kind}", n, ALPHA, calls, COPIES, 800, "info")); print(*rows[-1])
    with open(out / "gates_null.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["reading", "gate", "units", "alpha", "calls", "copies", "bar", "result"]); w.writerows(rows)


def pages_of(words): return [words[i:i + 200] for i in range(0, len(words) - 199, 200)]


def latin_pages(bibles):
    import html
    raw = (Path(bibles) / "Latin.xml").read_text(encoding="utf-8"); book = defaultdict(list); seen = []
    for b, seg in re.findall(r"""<seg id=['"]b\.(\w+)\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        if b not in book: seen.append(b)
        book[b] += re.findall(r"[a-z]+", html.unescape(seg).lower())
    pages, n = [], 0
    for b in seen:
        ws = book[b]; paras = [ws[i:i + 40] for i in range(0, len(ws) - 39, 40)]
        for k in range(0, len(paras) - 4, 5):
            pages.append((b, [w for para in paras[k:k + 5] for w in para])); n += 1
        if n >= 400: break
    return pages


def pool_units(seqs):
    F, E = [], []
    for pages in seqs:
        for a, b in zip(pages, pages[1:]):
            F.append(int(hit(a[-3:], b[:3]))); E.append(eligible(a[-3:]))
    return F, E


def control_draws(F, E, pattern, label, plant=False, n=167):
    rnd, rng = prand(label), nrng(label + ":null"); called = 0
    for _ in range(COPIES):
        idx = sorted(rnd.sample(range(len(F)), n)); fl = [pattern[i % len(pattern)] for i in range(n)]
        f = [F[i] for i in idx]
        if plant: f = plant_F(f, fl, [E[i] for i in idx], rnd, "flip")
        t = test(f, fl, rng)
        called += (t["delta"] > 0 and t["p"] <= ALPHA) if plant else (t["p"] <= ALPHA)
    return called


def cmd_controls(C, out, repo, dl):
    rows = []
    lat = latin_pages(Path(dl) / "bible"); by = defaultdict(list)
    for b, ws in lat: by[b].append(ws)
    LF, LE = pool_units(list(by.values()))
    seqs = [pages_of(gzip.open(f, "rt").read().split()) for f in sorted((HERE.parent / "results/t795/texts").glob("seed*.txt.gz"))]
    TF, TE = pool_units(seqs)
    for r in READINGS:
        pat = [k == "flip" for *_, k in C[r].kinds()]
        c1 = control_draws(TF, TE, pat, f"ctl:timm:{r}")
        rows.append((f"timm-{r}", len(TF), c1, 70, "pass" if c1 <= 70 else "FAIL"))
    c2 = control_draws(LF, LE, [True, False], "ctl:latin"); rows.append(("latin", len(LF), c2, 70, "pass" if c2 <= 70 else "FAIL"))
    c3 = control_draws(LF, LE, [True, False], "ctl:latin-plant", plant=True); rows.append(("latin-flip-plant", len(LF), c3, 800, "pass" if c3 >= 800 else "FAIL"))
    with open(out / "controls.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["control", "pool_transitions", "calls_of_1000", "bar", "result"]); w.writerows(rows)
    for row in rows: print(*row)
    print("controls", "pass" if all(r[-1] == "pass" for r in rows) else "FAIL")


def cmd_score(C, out):
    if (KEEP / "plan.sha256").read_text().split()[0] != hashlib.sha256((KEEP / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    for need in ("gates.csv", "controls.csv"):
        if not (out / need).exists(): raise SystemExit(f"{need} missing: run gates and controls first")
    bad = [r for r in csv.DictReader(open(out / "gates.csv")) if r["result"] != "pass"] + [r for r in csv.DictReader(open(out / "controls.csv")) if r["result"] != "pass"]
    if bad: raise SystemExit(f"gates or controls failed, no manuscript Delta computed: {bad}")
    rows, beside = [], []
    for r in READINGS:
        c = C[r]; ks, F, flip, elig = unit_arrays(c); t = test(F, flip, nrng(f"score:{r}"))
        rng = nrng(f"boot:{r}"); kf = rng.binomial(t["nf"], t["rf"], BOOT) / t["nf"]; kss = rng.binomial(t["ns"], t["rs"], BOOT) / t["ns"]
        lo, hi = np.percentile(kf - kss, [2.5, 97.5])
        ex = [int(hit(c.foot[a], c.first[b], True)) for a, b, _ in ks]
        t.update({"reading": r, "ci_lo": lo, "ci_hi": hi, "exact_f": sum(e for e, fl in zip(ex, flip) if fl), "exact_s": sum(e for e, fl in zip(ex, flip) if not fl)}); rows.append(t)
        role = {"flip": "v", "spread": "r"}; strat = defaultdict(list)
        for p in c.pages: strat[(p[-1], c.H[p].get("I"), c.H[p].get("H"))].append(p)
        crnd = prand(f"chance:{r}")
        for kind in ("flip", "spread"):
            sel = [(a, b) for a, b, k in ks if k == kind]; hits = tot = 0
            for a, b in sel:
                pool = [q for q in strat[(role[kind], c.H[b].get("I"), c.H[b].get("H"))] if q not in (a, b) and c.first[q]]
                for q in (crnd.choice(pool) for _ in range(CHANCE)) if pool else []: hits += hit(c.foot[a], c.first[q]); tot += 1
            real = sum(F[i] for i, fl in enumerate(flip) if fl == (kind == "flip")); n = len(sel)
            ch = hits / tot; b = nrng(f"chboot:{r}:{kind}").binomial(n, real / n, BOOT) / n
            lo2, hi2 = np.percentile(b - ch, [2.5, 97.5])
            beside.append({"reading": r, "kind": kind, "n": n, "matches": real, "rate": real / n, "chance": ch, "diff": real / n - ch, "ci_lo": lo2, "ci_hi": hi2})
    cols = ["reading", "nf", "ns", "kf", "ks", "rf", "rs", "delta", "ci_lo", "ci_hi", "p", "exact_f", "exact_s"]
    with open(out / "scores.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(cols)
        for t in rows: w.writerow([t[k] if isinstance(t[k], (int, str)) else f"{t[k]:.4f}" for k in cols])
    bc = ["reading", "kind", "n", "matches", "rate", "chance", "diff", "ci_lo", "ci_hi"]
    with open(out / "beside.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(bc)
        for t in beside: w.writerow([t[k] if isinstance(t[k], (int, str)) else f"{t[k]:.4f}" for k in bc])
    zl, it = rows
    v = ("supported" if zl["p"] <= .05 and it["p"] <= .05 and zl["delta"] * it["delta"] > 0 else
         "refuted" if zl["p"] > .10 and it["p"] > .10 and all(-PLANT < t["ci_lo"] and t["ci_hi"] < PLANT for t in rows) else "undecided")
    with open(out / "verdicts.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["finding", "verdict", "zl_delta", "zl_p", "it_delta", "it_p"])
        w.writerow(["T830 turn kind", v, f"{zl['delta']:.4f}", f"{zl['p']:.4f}", f"{it['delta']:.4f}", f"{it['p']:.4f}"])
    print(v); [print({k: (round(x, 4) if isinstance(x, float) else x) for k, x in t.items()}) for t in rows + beside]


if __name__ == "__main__":
    repo, dl, out, step = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    out.mkdir(parents=True, exist_ok=True); C = load(repo)
    {"reader": lambda: cmd_reader(C, out), "gates": lambda: cmd_gates(C, out), "gatesnull": lambda: cmd_gates_null(C, out), "controls": lambda: cmd_controls(C, out, repo, dl),
     "score": lambda: cmd_score(C, out)}[step]()
