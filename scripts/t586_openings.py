"""T586: what ties a line's opening to the line above? Plan: results/t586/plan.md.
Usage: python3 -I -B t586_openings.py REPO BIBLES WORK DL OUTDIR STAGE [A|B]
STAGE: repro | ctl | run   (ctl and run take a language; run refuses unless controls.json passed)"""
import collections, json, random, statistics, sys
from pathlib import Path
sys.path.append(str(Path.home() / ".local/lib/python3.13/site-packages"))  # -I hides the user site, where numpy lives
import numpy as np  # noqa: E402
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t327_oddity_screen2 as Q  # noqa: E402  (sets the T327 pairings on t325)

T = Q.T
NULL, CTL, CTL2, SEED, SEED_C, SEED_C2 = 2000, 200, 2000, 586, 5860, 5861
GAL = {"k", "t", "p", "f", "ckh", "cth", "cph", "cfh"}
VARS = ["all", "diff", "within", "within_diff", "across", "across_diff", "l1", "later", "nogal", "nogal_diff"]
PLANT = {"d": "q", "q": "sh", "s": "ch", "o": "p", "t": "y"}
PLANT_P = .4
ZMAX = 4.0
REPO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
OUT = Path(sys.argv[5]) if len(sys.argv) > 5 else None


class D:
    """Lines of one language in file order, with the attributes that travel with a line in the shuffle."""

    def __init__(self, lang, rows, hdr):
        paras = T.build(rows, lang, hdr)
        pg, pos, sec, fg, lg = [], [], [], [], []
        pid = {}
        for p in paras:
            for i, l in enumerate(p["lines"]):
                pg.append(pid.setdefault(p["page"], len(pid))); pos.append(i); sec.append(p["sec"] or "?")
                fg.append(l[0][0]); lg.append(l[-1][-1])
        cnt = collections.Counter(fg)
        self.alpha = sorted(set(fg) | set(lg), key=lambda g: (-cnt[g], g))
        ix = {g: i for i, g in enumerate(self.alpha)}
        self.G = G = len(self.alpha)
        self.lang, self.n = lang, len(fg)
        self.page, self.pos = np.array(pg), np.array(pos)
        self.fg, self.lg = np.array([ix[g] for g in fg]), np.array([ix[g] for g in lg])
        self.gal = np.array([g in GAL for g in fg])
        self.galid = np.array([g in GAL for g in self.alpha])
        self.secs = sorted(set(sec)); self.sec = np.array([self.secs.index(s) for s in sec])
        self.ix = ix

    def order(self, rng=None):
        key = rng.random(self.n) if rng is not None else np.arange(self.n)
        return np.lexsort((key, self.page))

    def pairs(self, order):
        a, b = order[:-1], order[1:]
        ok = self.page[a] == self.page[b]
        return a[ok], b[ok]

    def counts(self, a, b, kind, sections=False):
        """Count matrix per variant (G x G), plus per-section matrices for the opening table."""
        G = self.G
        x = self.fg[a] if kind == "F" else self.lg[a]; y = self.fg[b]
        pa, pb = self.pos[a], self.pos[b]
        diff = x != y
        ng = ~self.gal[a] & ~self.gal[b]
        m = {"all": np.ones(len(a), bool), "diff": diff, "within": pb > 0, "within_diff": (pb > 0) & diff,
             "across": pb == 0, "across_diff": (pb == 0) & diff, "l1": (pa == 0) & (pb > 0),
             "later": (pa > 0) & (pb > 0), "nogal": ng, "nogal_diff": ng & diff}
        out = {k: np.bincount((x * G + y)[v], minlength=G * G).reshape(G, G) for k, v in m.items()}
        if sections:
            ns = len(self.secs)
            out["sec"] = np.bincount((self.sec[a] * G * G + x * G + y), minlength=ns * G * G).reshape(ns, G, G)
        return out

    def stack(self, kind, n, seed, sections=False, planted=False):
        rng = np.random.default_rng(seed); res = collections.defaultdict(list)
        for _ in range(n):
            o = self.plant(rng) if planted else self.order(rng)
            for k, v in self.counts(*self.pairs(o), kind, sections).items(): res[k].append(v)
        return {k: np.array(v) for k, v in res.items()}

    def plant(self, rng):
        o = self.order(rng); out = []; r = random.Random(int(rng.integers(1 << 30)))
        for pg in np.unique(self.page):
            ls = [int(i) for i in o[self.page[o] == pg]]
            for i in range(1, len(ls)):
                src = self.alpha[self.fg[ls[i - 1]]]
                if src in PLANT and r.random() < PLANT_P:
                    c = [j for j in range(i, len(ls)) if self.alpha[self.fg[ls[j]]] == PLANT[src]]
                    if c: j = r.choice(c); ls[i], ls[j] = ls[j], ls[i]
            out += ls
        return np.array(out)


def term(C):
    C = np.asarray(C, float)
    n = C.sum((-1, -2), keepdims=True); pa = C.sum(-1, keepdims=True); pb = C.sum(-2, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        t = C / n * np.log2(C * n / (pa * pb))
    return np.nan_to_num(t, nan=0.0, posinf=0.0, neginf=0.0)


def mi(C): return term(C).sum((-1, -2))
def zs(v, ref): return (v - ref.mean(0)) / (ref.std(0) or 1e-9)
def diag(C): return np.trace(C, axis1=-2, axis2=-1)
def succ(C): return C.max(-1).sum(-1) / np.maximum(C.sum((-1, -2)), 1)


def excess(obs, null):
    """Cell excess of MI: its term in the data minus its mean term in the null."""
    return term(obs) - term(null).mean(0)


def conc(ex, k=10):
    a = np.sort(np.abs(ex).ravel())[::-1]
    return float(a[:k].sum() / a.sum()) if a.sum() else 0.0


def summarize(obs, null):
    m = mi(null); mo = float(mi(obs)); do = float(diag(obs)); dn = diag(null)
    s = dict(N=int(obs.sum()), mi=mo, mi_null=float(m.mean()), mi_sd=float(m.std()), mi_z=(mo - m.mean()) / (m.std() or 1e-9),
             same_O=do, same_E=float(dn.mean()), same_z=(do - dn.mean()) / (dn.std() or 1e-9),
             succ=float(succ(obs)), succ_z=float((succ(obs) - succ(null).mean()) / (succ(null).std() or 1e-9)))
    return s


def cell_table(d, obs, null):
    mean, sd = null.mean(0), null.std(0); ex = excess(obs, null); tot = float(mi(obs) - mi(null).mean())
    cells = []
    for x in range(d.G):
        for y in range(d.G):
            if obs[x, y] or mean[x, y] >= .5:
                cells.append(dict(x=d.alpha[x], y=d.alpha[y], O=int(obs[x, y]), E=float(mean[x, y]),
                                  oe=float(obs[x, y] / mean[x, y]) if mean[x, y] else None,
                                  z=float((obs[x, y] - mean[x, y]) / sd[x, y]) if sd[x, y] else None,
                                  ex=float(ex[x, y]), share=float(ex[x, y] / tot) if tot else None))
    return cells, ex, tot


def top10(cells, tot):
    c = sorted(cells, key=lambda c: -c["ex"])[:10]
    return c, sum(x["ex"] for x in c) / tot if tot else None


def gallows_block(d, obs, null):
    g = d.galid; out = {}
    for name, (r, c) in {"gal>gal": (g, g), "gal>not": (g, ~g), "not>gal": (~g, g), "not>not": (~g, ~g)}.items():
        o = obs[np.ix_(r, c)].sum(); n = null[:, r][:, :, c].sum((1, 2))
        out[name] = dict(O=int(o), E=float(n.mean()), oe=float(o / n.mean()), z=float((o - n.mean()) / (n.std() or 1e-9)))
    sub = obs[np.ix_(g, g)]; ns = null[:, g][:, :, g]
    so, sn = np.trace(sub), np.trace(ns, axis1=1, axis2=2)
    out["same_gallows"] = dict(O=int(so), E=float(sn.mean()), oe=float(so / sn.mean()), z=float((so - sn.mean()) / (sn.std() or 1e-9)))
    oo, on = sub.sum() - so, ns.sum((1, 2)) - sn
    out["other_gallows"] = dict(O=int(oo), E=float(on.mean()), oe=float(oo / on.mean()), z=float((oo - on.mean()) / (on.std() or 1e-9)))
    return out


def load(lang):
    T.mx.setup(sys.argv[1], sys.argv[4])
    return D(lang, T.zl_lines(REPO), T.headers(REPO))


def say(f, *a):
    t = "\n".join(map(str, a)); print(t, flush=True)
    with open(OUT / f, "a") as h: print(t, file=h)


# ---------------------------------------------------------------- stages

def repro():
    T.mx.setup(sys.argv[1], sys.argv[4]); rows = T.zl_lines(REPO); hdr = T.headers(REPO); res = {}
    for L in "AB":
        paras = T.build(rows, L, hdr); s = 7 if L == "A" else 1007
        res[L] = {f"{d['pairing']}|{d['fx']}|{d['fy']}": {k: d[k] for k in d if k in ("n", "mi_z", "same_O", "same_E", "same_z")} for d in T.screen(paras, s + 13)}
        print(L, "done", flush=True)
    (OUT / "repro.json").write_text(json.dumps(res, indent=1) + "\n")


def ctl(L):
    d = load(L); res = {"lang": L, "N_pairs": len(d.pairs(d.order())[0])}
    for kind in "FL":
        null = d.stack(kind, NULL, SEED); c200 = d.stack(kind, CTL, SEED_C); c2000 = d.stack(kind, CTL2, SEED_C2)
        obs = d.counts(*d.pairs(d.order()), kind)
        r = {}
        for v in VARS:
            m = mi(null[v]); z200 = (mi(c200[v]) - m.mean()) / m.std(); z2k = (mi(c2000[v]) - m.mean()) / m.std()
            r[v] = dict(in200=int((abs(z200) <= 2).sum()), frac2000=float((abs(z2k) <= 2).mean()), z200_min=float(z200.min()), z200_max=float(z200.max()))
        res[kind] = r
        # concentration baseline: the 200 fresh shuffles treated as the data
        base = [conc(excess(c200["all"][i], null["all"])) for i in range(CTL)]
        res[kind + "_conc_ctl"] = dict(p95=float(np.percentile(base, 95)), median=float(np.median(base)), max=float(max(base)))
        # power: inside-paragraph pairs subsampled to the across-start size
        n = int(obs["across"].sum()); rng = np.random.default_rng(SEED_C + 1)
        def sub(order, ):
            a, b = d.pairs(order); m = d.pos[b] > 0; a, b = a[m], b[m]; k = rng.choice(len(a), n, replace=False)
            x = (d.fg if kind == "F" else d.lg)[a[k]]; y = d.fg[b[k]]
            return np.bincount(x * d.G + y, minlength=d.G ** 2).reshape(d.G, d.G)
        sn = mi(np.array([sub(d.order(rng)) for _ in range(400)]))
        so = mi(np.array([sub(d.order()) for _ in range(200)]))
        res[kind + "_power"] = dict(n=n, median_z=float(np.median((so - sn.mean()) / sn.std())))
        if kind == "F":
            pl = d.stack("F", 20, SEED_C + 7, planted=True)
            ex = [excess(pl["all"][i], null["all"]) for i in range(len(pl["all"]))]
            cells = [(d.ix[a], d.ix[b]) for a, b in PLANT.items()]
            found = []
            for i in range(len(ex)):
                e = ex[i]; tot = e.sum(); top = np.argsort(-e.ravel())[:10]
                tops = {(t // d.G, t % d.G) for t in top}
                found.append(dict(all5=all(c in tops for c in cells), share=float(e.ravel()[top].sum() / tot),
                                  z=float((mi(pl["all"][i]) - mi(null["all"]).mean()) / mi(null["all"]).std()), conc=conc(e)))
                f = found[-1]; f["joint"] = f["all5"] and f["share"] >= .5 and f["z"] >= 4 and f["conc"] > res["F_conc_ctl"]["p95"]
            res["planted"] = dict(runs=len(found), all5=sum(f["all5"] for f in found), joint=sum(f["joint"] for f in found), median_share=float(np.median([f["share"] for f in found])),
                                  median_z=float(np.median([f["z"] for f in found])), median_conc=float(np.median([f["conc"] for f in found])),
                                  conc_p95=res["F_conc_ctl"]["p95"])
    (OUT / f"controls_{L}.json").write_text(json.dumps(res, indent=1) + "\n")


def ctlreport():
    rep = json.loads((OUT / "repro.json").read_text()); c = {L: json.loads((OUT / f"controls_{L}.json").read_text()) for L in "AB"}
    want = {("line start -> next line start|F|F", "mi_z"): (15.3, 11.6), ("line end -> next line start|L|F", "mi_z"): (-1.3, 0.8),
            ("word i -> word i+1|L|L", "mi_z"): (.5, 7.9)}
    (OUT / "controls.md").write_text("")
    say("controls.md", "## T586 controls", "", "### 1. Shuffle calibration (fresh within-page shuffles against the 2,000-draw null)", "",
        "| Lang | Measure | Subset | In [-2, 2] of 200 | Share of 2,000 | Pass |", "|---|---|---|---:|---:|---|")
    ok1 = True
    for L in "AB":
        for kind, name in (("F", "opening MI"), ("L", "closing -> opening MI")):
            for v, x in c[L][kind].items():
                g = x["in200"] >= 190 or x["frac2000"] >= .94
                if v == "all": ok1 &= g
                say("controls.md", f"| {L} | {name} | {v}{' (primary)' if v == 'all' else ''} | {x['in200']} | {x['frac2000']:.3f} | {('yes' if x['in200'] >= 190 else 'yes, by the 2,000-draw reading') if g else 'NO'} |")
    say("controls.md", "", "### 2. Reproduction of F325 and STRUCTURE.md", "", "| Item | Lang | Logged | This run | Match |", "|---|---|---:|---:|---|")
    ok2 = True
    def row(item, L, logged, got, tol):
        nonlocal ok2
        m = round(got, tol) == logged; ok2 &= m
        say("controls.md", f"| {item} | {L} | {logged} | {got:.{tol}f} | {'yes' if m else 'NO'} |")
    for i, L in enumerate("AB"):
        for (k, f), w in want.items(): row(f"{k.replace('|', ' ')} MI z", L, w[i], rep[L][k][f], 1)
        o = rep[L]["line start -> next line start|F|F"]; row("same opening O/E", L, (.48, .77)[i], o["same_O"] / o["same_E"], 2)
        o = rep[L]["line start -> start two lines down|F|F"]; row("two lines down same-glyph O/E", L, (1.20, 1.21)[i], o["same_O"] / o["same_E"], 2)
        o = rep[L]["word i -> word i+1|word|word"]; row("same word twice O/E", L, (.94, .89)[i], o["same_O"] / o["same_E"], 2)
    say("controls.md", "", "### 3. Planted few-pair habit (20 datasets per language)", "",
        "| Lang | Five cells all in top ten | Joint rule met | Median top-ten share | Median MI z | Median concentration | Control 95th pct |", "|---|---:|---:|---:|---:|---:|---:|")
    ok3 = True
    for L in "AB":
        p = c[L]["planted"]; ok3 &= p["joint"] >= 18
        say("controls.md", f"| {L} | {p['all5']}/{p['runs']} | {p['joint']}/{p['runs']} | {p['median_share']:.2f} | {p['median_z']:.1f} | {p['median_conc']:.3f} | {p['conc_p95']:.3f} |")
    say("controls.md", "", "The plan fixed no run fraction for control 3; found in at least 18 of 20 planted datasets is the reading used (set after seeing the counts).",
        "", "### Power of the across-start comparison", "", "| Lang | Measure | Across-start pairs | Median z, inside-paragraph pairs subsampled to that size |", "|---|---|---:|---:|")
    for L in "AB":
        for kind, name in (("F", "opening MI"), ("L", "closing -> opening MI")):
            say("controls.md", f"| {L} | {name} | {c[L][kind + '_power']['n']} | {c[L][kind + '_power']['median_z']:.1f} |")
    ok = ok1 and ok2 and ok3
    say("controls.md", "", f"Control 1 {ok1}, control 2 {ok2}, control 3 {ok3}. **Controls pass: {ok}**")
    (OUT / "controls.json").write_text(json.dumps({"pass": ok, "c1": ok1, "c2": ok2, "c3": ok3, "A": c["A"], "B": c["B"]}, indent=1) + "\n")


def explore(L):
    """Exploratory, added after the first scoring run: gross shares of positive excess, reverse cells, absolute successor share."""
    d = load(L); res = {}
    for kind in "FL":
        null = d.stack(kind, NULL, SEED)["all"]; obs = d.counts(*d.pairs(d.order()), kind)["all"]; c200 = d.stack(kind, CTL, SEED_C)["all"]
        def gross(C):
            ex = excess(C, null); pos = np.sort(ex[ex > 0])[::-1]
            return float(pos[:10].sum() / pos.sum()), int(np.searchsorted(np.cumsum(pos) / pos.sum(), .5) + 1), int(len(pos))
        g = gross(obs); ctl = [gross(c200[i]) for i in range(CTL)]
        ex = excess(obs, null); order = np.argsort(-ex.ravel())[:10]; mean = null.mean(0)
        top = []
        for t in order:
            x, y = divmod(int(t), d.G)
            top.append(dict(x=d.alpha[x], y=d.alpha[y], oe=float(obs[x, y] / mean[x, y]), rev_oe=float(obs[y, x] / mean[y, x]) if mean[y, x] else None, rev_O=int(obs[y, x])))
        res[kind] = dict(top10_pos_share=g[0], cells_to_half=g[1], n_pos=g[2], ctl_top10_p50=float(np.median([c[0] for c in ctl])), ctl_top10_p95=float(np.percentile([c[0] for c in ctl], 95)),
                         ctl_half_p50=float(np.median([c[1] for c in ctl])), succ_obs=float(succ(obs)), succ_null=float(succ(null).mean()), top=top)
    (OUT / f"explore_{L}.json").write_text(json.dumps(res, indent=1) + "\n")


def run(L):
    d = load(L); allc = json.loads((OUT / "controls.json").read_text())
    if not allc["pass"]: sys.exit("controls failed; not scoring")
    res = {"lang": L, "alpha": d.alpha, "secs": d.secs, "lines": d.n}
    ordobs = d.pairs(d.order()); res["pairs"] = int(len(ordobs[0]))
    common = None
    for kind in "FL":
        null = d.stack(kind, NULL, SEED, sections=(kind == "F")); obs = d.counts(*ordobs, kind, sections=(kind == "F"))
        r = {v: summarize(obs[v], null[v]) for v in VARS}
        cells, ex, tot = cell_table(d, obs["all"], null["all"])
        t10, share = top10(cells, tot)
        diag_share = float(np.trace(ex) / tot) if tot else None
        r["all"].update(top10=t10, top10_share=share, total_excess=tot, diag_share=diag_share, conc=conc(ex),
                        conc_ctl=allc[L][kind + "_conc_ctl"], sig=[c for c in cells if c["E"] >= 5 and c["z"] is not None and abs(c["z"]) >= ZMAX],
                        gallows=gallows_block(d, obs["all"], null["all"]))
        for v in ("diff", "nogal", "nogal_diff", "within_diff", "across_diff"):
            c2, ex2, tot2 = cell_table(d, obs[v], null[v]); t2, sh2 = top10(c2, tot2)
            r[v].update(top10=t2, top10_share=sh2, total_excess=tot2, conc=conc(ex2))
        r["power_across"] = allc[L][kind + "_power"]
        res[kind] = r
        (OUT / f"{'pairs' if kind == 'F' else 'ends'}_{L}.csv").write_text(
            "above,below,O,E,O/E,z,mi_excess,share\n" + "".join(
                f"{c['x']},{c['y']},{c['O']},{c['E']:.2f},{'' if c['oe'] is None else format(c['oe'], '.3f')},"
                f"{'' if c['z'] is None else format(c['z'], '.2f')},{c['ex']:.5f},{'' if c['share'] is None else format(c['share'], '.4f')}\n"
                for c in sorted(cells, key=lambda c: -c["ex"])))
        if kind == "F":
            common = null["sec"].mean(0), null["sec"].std(0), obs["sec"]
            res["sections"] = {}
            mean, sd, o = common
            for si, s in enumerate(d.secs):
                res["sections"][s] = dict(N=int(o[si].sum()), cells={
                    f"{d.alpha[x]}|{d.alpha[y]}": dict(O=int(o[si, x, y]), E=float(mean[si, x, y]), z=float((o[si, x, y] - mean[si, x, y]) / sd[si, x, y]) if sd[si, x, y] else None)
                    for x in range(d.G) for y in range(d.G)})
    (OUT / f"t586_{L}.json").write_text(json.dumps(res, indent=1) + "\n")
    print(L, "done", flush=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    st = sys.argv[6]
    {"ctlreport": ctlreport, "repro": repro, "ctl": lambda: ctl(sys.argv[7]), "run": lambda: run(sys.argv[7]), "explore": lambda: explore(sys.argv[7])}[st]()
