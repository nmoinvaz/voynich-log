"""T612: does he alternate his line openers? Plan: results/t612/plan.md.
Usage: python3 -I -B t612_alternation.py REPO BIBLES WORK DL OUTDIR STAGE [A|B]
STAGE: repro | ctl L | ctlreport | run L | report   (run refuses unless controls.json passed)"""
import collections, json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t586_openings as O  # noqa: E402  (T586's loader; also makes numpy importable)
import numpy as np  # noqa: E402

OUT = O.OUT
LAGS = (1, 2, 3, 4)
NSHUF, NCHAIN, MINSEC = 2000, 1000, 150
SEED_SHUF, SEED_CHAIN, SEED_CTL = 612, 6121, 6120
NPLANT, FRAC_PLANT, FOUND_MIN, FALSE_MAX = 20, .10, 18, 3
NTOP, EMIN = 20, 5.0
LOGGED = {"A": (.39, 1.20), "B": (.58, 1.21)}


class Data:
    """Lines in file order with page, paragraph position, section and first glyph."""

    def __init__(self, d, fg=None):
        self.d = d; self.n = d.n; self.G = d.G; self.alpha = d.alpha
        self.page, self.pos, self.sec, self.secs = d.page, d.pos, d.sec, d.secs
        self.fg = d.fg if fg is None else fg
        assert (np.diff(self.page) >= 0).all()
        self.npage = int(self.page.max()) + 1
        self.idx = {}
        for k in LAGS:
            i = np.arange(self.n - k); ok = (self.page[i] == self.page[i + k]) & (self.pos[i + k] >= k)
            self.idx[k] = i[ok]
        i = np.arange(self.n - 1); self.idx_all1 = i[self.page[i] == self.page[i + 1]]
        self.m = {k: np.bincount(self.page[v], minlength=self.npage) for k, v in self.idx.items()}
        self.m["all1"] = np.bincount(self.page[self.idx_all1], minlength=self.npage)
        ins = self.idx[1]; cnt = collections.Counter(self.sec[ins + 1].tolist())
        self.grp = np.array([s if cnt[s] >= MINSEC else -1 for s in self.sec])
        self.groups = sorted(set(self.grp.tolist()))

    def with_fg(self, fg):
        x = object.__new__(Data); x.__dict__.update(self.__dict__); x.fg = fg; return x


def fit_chain(D, fg):
    """Per group: first-line distribution, transition cumulative table (previous opening -> opening)."""
    G = D.G; chain = {}
    for g in D.groups:
        sel = D.grp == g
        p0 = np.bincount(fg[sel & (D.pos == 0)], minlength=G).astype(float)
        mar = np.bincount(fg[sel & (D.pos > 0)], minlength=G).astype(float)
        i = D.idx[1]; i = i[sel[i + 1]]
        T = np.bincount(fg[i] * G + fg[i + 1], minlength=G * G).reshape(G, G).astype(float)
        if p0.sum() == 0: p0 = np.bincount(fg[D.pos == 0], minlength=G).astype(float)
        if mar.sum() == 0: mar = np.bincount(fg, minlength=G).astype(float)
        empty = T.sum(1) == 0; T[empty] = mar
        cum = lambda a: np.minimum(np.cumsum(a / a.sum(-1, keepdims=True), -1), 1.0)
        c0, cT = cum(p0), cum(T); c0[-1] = 2; cT[:, -1] = 2
        chain[g] = (c0, cT)
    return chain


def gen_chain(D, chain, ndraw, rng):
    out = np.empty((ndraw, D.n), dtype=np.int64); u = rng.random((ndraw, D.n))
    for j in range(D.n):
        c0, cT = chain[D.grp[j]]
        if D.pos[j] == 0: out[:, j] = (u[:, j, None] > c0[None, :]).sum(1)
        else: out[:, j] = (u[:, j, None] > cT[out[:, j - 1]]).sum(1)
    return out


def expected(D, fg, key):
    """Exact expected same-opening pairs under a within-page shuffle of the openings."""
    C = np.bincount(D.page * D.G + fg, minlength=D.npage * D.G).reshape(D.npage, D.G).astype(float)
    n = C.sum(1); S = (C * (C - 1)).sum(1) / np.maximum(n * (n - 1), 1)
    return float((D.m[key] * S).sum())


def oe(D, fg, k, group=None):
    i = D.idx[k] if k != "all1" else D.idx_all1; j = i + (1 if k == "all1" else k)
    if group is not None:
        s = D.grp[j] == group; i, j = i[s], j[s]
        m = np.bincount(D.page[i], minlength=D.npage)
    else: m = D.m[k]
    C = np.bincount(D.page * D.G + fg, minlength=D.npage * D.G).reshape(D.npage, D.G).astype(float)
    n = C.sum(1); S = (C * (C - 1)).sum(1) / np.maximum(n * (n - 1), 1)
    return float((fg[i] == fg[j]).sum() / (m * S).sum())


def scores(D, fgs, groups=False):
    """O/E at lags 1-4 inside paragraphs plus lag 1 over all pairs, per row of fgs."""
    keys = list(LAGS) + ["all1"]
    r = np.array([[oe(D, f, k) for k in keys] for f in fgs])
    if not groups: return r
    return r, {g: np.array([oe(D, f, 2, g) for f in fgs]) for g in D.groups}


def shuffles(D, n, rng):
    out = np.empty((n, D.n), dtype=np.int64)
    for t in range(n):
        out[t] = D.fg[np.lexsort((rng.random(D.n), D.page))]
    return out


def band(x, q=(2.5, 97.5)): return [float(v) for v in np.percentile(x, q, axis=0)] if np.ndim(x) else None


def chain_test(D, fg, seed, groups=False):
    """Fit the chain to fg, generate NCHAIN datasets, return observed lag O/E and the chain's lag-2 95th percentile."""
    Dx = D.with_fg(fg); ch = fit_chain(D, fg); gen = gen_chain(D, ch, NCHAIN, np.random.default_rng(seed))
    obs = scores(Dx, [fg]); sc = scores(D, gen)
    return dict(obs=obs[0], chain=sc, p95=np.percentile(sc, 95, axis=0), gen=gen, chain_model=ch)


def planted_fg(D, rng, base_fg, top6, frac=FRAC_PLANT):
    fg = base_fg.copy(); npl = max(1, round(frac * D.npage))
    for p in rng.choice(D.npage, npl, replace=False):
        a, b = rng.choice(top6, 2, replace=False); ph = int(rng.integers(2)); sel = np.where(D.page == p)[0]
        fg[sel] = [(a, b)[(t + ph) % 2] for t in range(len(sel))]
    return fg


# ---------------------------------------------------------------- stages

def ctl(L):
    d = O.load(L); D = Data(d); res = dict(lang=L, lines=D.n, pairs_all1=int(len(D.idx_all1)), pairs_in={k: int(len(v)) for k, v in D.idx.items()})
    obs = scores(D, [D.fg])[0]; res["obs_lag1_all"] = float(obs[4]); res["obs_lag2_in"] = float(obs[1])
    top6 = np.argsort(-np.bincount(D.fg, minlength=D.G))[:6]
    rng = np.random.default_rng(SEED_CTL + (0 if L == "A" else 100))
    base = [D.fg[np.lexsort((rng.random(D.n), D.page))] for _ in range(NPLANT)]
    res["alphabet_top6"] = [D.alpha[g] for g in top6]
    def run(kind):
        out = []
        for t in range(NPLANT):
            if kind == "planted": fg = planted_fg(D, rng, base[t], top6)
            elif kind == "shuffled": fg = base[t]
            else:  # chain-generated from the Voynich-fitted chain
                fg = gen_chain(D, fit_chain(D, D.fg), 1, np.random.default_rng(SEED_CTL + 1000 + t + (0 if L == "A" else 100)))[0]
            r = chain_test(D, fg, SEED_CTL + 5000 + t)
            out.append(dict(lag2=float(r["obs"][1]), p95=float(r["p95"][1]), found=bool(r["obs"][1] > r["p95"][1])))
            print(L, kind, t, out[-1], flush=True)
        return out
    for kind in ("planted", "shuffled", "chain"): res[kind] = run(kind)
    # null calibration: shuffle mean against the exact E
    sh = shuffles(D, NSHUF, np.random.default_rng(SEED_SHUF)); cal = {}
    for k in LAGS:
        i = D.idx[k]; mean = float(np.mean([(f[i] == f[i + k]).sum() for f in sh])); cal[k] = dict(mean=mean, exact=expected(D, D.fg, k), rel=mean / expected(D, D.fg, k) - 1)
    i = D.idx_all1; mean = float(np.mean([(f[i] == f[i + 1]).sum() for f in sh])); cal["all1"] = dict(mean=mean, exact=expected(D, D.fg, "all1"), rel=mean / expected(D, D.fg, "all1") - 1)
    res["calibration"] = cal
    (OUT / f"controls_{L}.json").write_text(json.dumps(res, indent=1) + "\n")


def power(L):
    """Exploratory: planted ABAB at larger page fractions; the Voynich is not scored."""
    D = Data(O.load(L)); top6 = np.argsort(-np.bincount(D.fg, minlength=D.G))[:6]; res = {}
    for frac in (.10, .20, .30, .50):
        rng = np.random.default_rng(SEED_CTL + 7000 + int(frac * 100) + (0 if L == "A" else 100)); out = []
        for t in range(NPLANT):
            base = D.fg[np.lexsort((rng.random(D.n), D.page))]; fg = planted_fg(D, rng, base, top6, frac)
            r = chain_test(D, fg, SEED_CTL + 9000 + t); out.append(dict(lag2=float(r["obs"][1]), p95=float(r["p95"][1]), found=bool(r["obs"][1] > r["p95"][1])))
        res[str(frac)] = dict(found=sum(x["found"] for x in out), median_lag2=float(np.median([x["lag2"] for x in out])), median_p95=float(np.median([x["p95"] for x in out])))
        print(L, frac, res[str(frac)], flush=True)
    (OUT / f"power_{L}.json").write_text(json.dumps(res, indent=1) + "\n")


def say(f, *a):
    t = "\n".join(map(str, a)); print(t, flush=True)
    with open(OUT / f, "a") as h: print(t, file=h)


def ctlreport():
    c = {L: json.loads((OUT / f"controls_{L}.json").read_text()) for L in "AB"}
    rep = json.loads((OUT / "repro.json").read_text()); (OUT / "controls.md").write_text("")
    say("controls.md", "## T612 controls", "", "### 1. F685 and F325 reproduction (required)", "",
        "| Item | Lang | Logged | This run | Match |", "|---|---|---:|---:|---|")
    ok1 = True
    for L, i in (("A", 0), ("B", 1)):
        want1, want2 = LOGGED[L]
        got = round(c[L]["obs_lag1_all"], 2); m = got == want1; ok1 &= m
        say("controls.md", f"| lag-1 same-opening O/E, all same-page pairs (T586 pairs) | {L} | {want1} | {c[L]['obs_lag1_all']:.3f} | {'yes' if m else 'NO'} |")
        r = rep[L]["line start -> start two lines down|F|F"]; g = r["same_O"] / r["same_E"]; m = round(g, 2) == want2; ok1 &= m
        say("controls.md", f"| lag-2 same-glyph O/E, F325's screen rerun (paragraph shuffle) | {L} | {want2} | {g:.3f} | {'yes' if m else 'NO'} |")
        dd = abs(c[L]["obs_lag2_in"] - want2); say("controls.md", f"| lag-2 same-glyph O/E, this script (page shuffle, inside paragraphs) | {L} | {want2} | {c[L]['obs_lag2_in']:.3f} | {'within .10' if dd <= .10 else 'FLAG: differs by %.2f' % dd} |")
        pa = {"A": 1443, "B": 2384}[L]; m = c[L]["pairs_all1"] == pa; ok1 &= m
        say("controls.md", f"| adjacent same-page pairs | {L} | {pa} | {c[L]['pairs_all1']} | {'yes' if m else 'NO'} |")
    say("controls.md", "", "### 2. Planted ABAB on 10% of pages (required; found = lag-2 O/E above the chain's 95th percentile)", "",
        "| Lang | Found | Needed | Median lag-2 O/E | Median chain p95 |", "|---|---:|---:|---:|---:|")
    ok2 = True
    for L in "AB":
        p = c[L]["planted"]; f = sum(x["found"] for x in p); ok2 &= f >= FOUND_MIN
        say("controls.md", f"| {L} | {f}/{NPLANT} | {FOUND_MIN} | {np.median([x['lag2'] for x in p]):.3f} | {np.median([x['p95'] for x in p]):.3f} |")
    say("controls.md", "", "### 3. No-alternation negatives (supplementary; false alarm = lag-2 O/E above the chain's 95th percentile)", "",
        "| Lang | Dataset | False alarms | Allowed | Median lag-2 O/E | Median chain p95 |", "|---|---|---:|---:|---:|---:|")
    ok3 = True
    for L in "AB":
        for kind, name in (("shuffled", "within-page shuffle of the real openings"), ("chain", "generated from the fitted chain, refitted")):
            p = c[L][kind]; f = sum(x["found"] for x in p); ok3 &= f <= FALSE_MAX
            say("controls.md", f"| {L} | {name} | {f}/{NPLANT} | {FALSE_MAX} | {np.median([x['lag2'] for x in p]):.3f} | {np.median([x['p95'] for x in p]):.3f} |")
    say("controls.md", "", "### 4. Shuffle null against the exact expectation (2,000 draws; supplementary)", "", "| Lang | Lag | Null mean pairs | Exact E | Relative difference |", "|---|---|---:|---:|---:|")
    ok4 = True
    for L in "AB":
        for k, v in c[L]["calibration"].items():
            ok4 &= abs(v["rel"]) <= .005; say("controls.md", f"| {L} | {k} | {v['mean']:.2f} | {v['exact']:.2f} | {v['rel']:+.4f} |")
    ok = ok1 and ok2
    say("controls.md", "", f"Control 1 {ok1}, control 2 {ok2}; supplementary 3 {ok3}, 4 {ok4}. **Required controls pass: {ok}**")
    (OUT / "controls.json").write_text(json.dumps({"pass": ok, "c1": ok1, "c2": ok2, "c3": ok3, "c4": ok4}, indent=1) + "\n")


def cycles(D, fg, chain_gen, shuf):
    G = D.G; i = D.idx[1]; Om = np.bincount(fg[i] * G + fg[i + 1], minlength=G * G).reshape(G, G).astype(float)
    C = np.bincount(D.page * D.G + fg, minlength=D.npage * G).reshape(D.npage, G).astype(float)
    n = C.sum(1); w = D.m[1] / np.maximum(n * (n - 1), 1)
    E = (C * w[:, None]).T @ C - np.diag((C * w[:, None]).sum(0))
    ok = (E >= EMIN) & ~np.eye(G, dtype=bool)
    z = np.where(ok, (Om - E) / np.sqrt(np.maximum(E, 1e-9)), -np.inf)
    top = [divmod(int(t), G) for t in np.argsort(-z.ravel())[:NTOP] if np.isfinite(z.ravel()[t])]
    ratio = np.where(E > 0, Om / np.maximum(E, 1e-9), 0)

    def best(edges, length):
        es = set(edges); b = None
        for x, y in edges:
            if length == 2:
                if (y, x) in es:
                    s = (ratio[x, y] * ratio[y, x]) ** .5
                    if b is None or s > b[0]: b = (s, (x, y))
            else:
                for zz in range(G):
                    if zz not in (x, y) and (y, zz) in es and (zz, x) in es:
                        s = (ratio[x, y] * ratio[y, zz] * ratio[zz, x]) ** (1 / 3)
                        if b is None or s > b[0]: b = (s, (x, y, zz))
        return b
    wide = [(x, y) for x in range(G) for y in range(G) if ok[x, y] and ratio[x, y] >= 1.3]
    out = {}
    for length in (2, 3):
        b = best(top, length); tag = "top20"
        if b is None: b = best(wide, length); tag = "widened (exploratory)"
        if b is None: out[length] = None; continue
        cyc = b[1]; out[length] = dict(cycle=[D.alpha[g] for g in cyc], geomean_oe=float(b[0]), edges=tag,
                                       edge_oe=[float(ratio[cyc[t], cyc[(t + 1) % length]]) for t in range(length)],
                                       edge_O=[int(Om[cyc[t], cyc[(t + 1) % length]]) for t in range(length)], edge_E=[float(E[cyc[t], cyc[(t + 1) % length]]) for t in range(length)])
        def count(f):
            if length == 2:
                j = np.where((D.page[:-2] == D.page[2:]) & (D.pos[2:] >= 2))[0]; x, y = cyc
                return int((((f[j] == x) & (f[j + 1] == y) & (f[j + 2] == x)) | ((f[j] == y) & (f[j + 1] == x) & (f[j + 2] == y))).sum())
            j = np.where((D.page[:-3] == D.page[3:]) & (D.pos[3:] >= 3))[0]; r = 0
            for s in range(3):
                a, b2, c = cyc[s], cyc[(s + 1) % 3], cyc[(s + 2) % 3]
                r += int(((f[j] == a) & (f[j + 1] == b2) & (f[j + 2] == c) & (f[j + 3] == a)).sum())
            return r
        o = count(fg); ch = np.array([count(f) for f in chain_gen]); sh = np.array([count(f) for f in shuf[:500]])
        out[length].update(closing_obs=o, chain_mean=float(ch.mean()), chain_p95=float(np.percentile(ch, 95)), chain_p_ge=float((ch >= o).mean()),
                           shuffle_mean=float(sh.mean()), beyond_chain=bool(o > np.percentile(ch, 95)))
    return out


def run(L):
    c = json.loads((OUT / "controls.json").read_text())
    if not c["pass"]: sys.exit("required controls failed; not scoring")
    D = Data(O.load(L)); res = dict(lang=L, lines=D.n, pairs={str(k): int(len(v)) for k, v in D.idx.items()}, groups={}, alpha=D.alpha)
    for g in D.groups: res["groups"][str(g)] = dict(name="rest" if g == -1 else D.secs[g], inside_pairs=int(((D.grp[D.idx[1] + 1]) == g).sum()))
    sh = shuffles(D, NSHUF, np.random.default_rng(SEED_SHUF)); ss = scores(D, sh)
    r = chain_test(D, D.fg, SEED_CHAIN); cs = r["chain"]; obs = r["obs"]
    names = [f"lag{k}" for k in LAGS] + ["lag1_all"]
    res["lags"] = {}
    for t, nm in enumerate(names):
        res["lags"][nm] = dict(obs=float(obs[t]), exact_E=expected(D, D.fg, LAGS[t] if t < 4 else "all1"),
                               shuffle_mean=float(ss[:, t].mean()), shuffle_lo=float(np.percentile(ss[:, t], 2.5)), shuffle_hi=float(np.percentile(ss[:, t], 97.5)),
                               shuffle_z=float((obs[t] - ss[:, t].mean()) / ss[:, t].std()),
                               chain_mean=float(cs[:, t].mean()), chain_lo=float(np.percentile(cs[:, t], 2.5)), chain_p95=float(np.percentile(cs[:, t], 95)), chain_hi=float(np.percentile(cs[:, t], 97.5)),
                               chain_p_ge=float((cs[:, t] >= obs[t]).mean()), above_p95=bool(obs[t] > np.percentile(cs[:, t], 95)))
    res["verdict_lag2_above_p95"] = res["lags"]["lag2"]["above_p95"]
    res["cycles"] = cycles(D, D.fg, r["gen"], sh)
    # exploratory: lag 2 per illustration group, chain fitted per language only
    _, gs = scores(D, r["gen"][:], groups=True); og = {g: oe(D, D.fg, 2, g) for g in D.groups}
    res["lag2_by_group"] = {res["groups"][str(g)]["name"]: dict(obs=og[g], chain_mean=float(gs[g].mean()), chain_p95=float(np.percentile(gs[g], 95)), above=bool(og[g] > np.percentile(gs[g], 95))) for g in D.groups}
    D1 = Data(O.load(L)); D1.grp = np.zeros(D.n, dtype=int); D1.groups = [0]
    ch1 = chain_test(D1, D.fg, SEED_CHAIN + 1)
    res["exploratory_language_chain"] = dict(lag2_obs=float(ch1["obs"][1]), lag2_p95=float(ch1["p95"][1]), lag2_mean=float(ch1["chain"][:, 1].mean()), above=bool(ch1["obs"][1] > ch1["p95"][1]))
    (OUT / f"t612_{L}.json").write_text(json.dumps(res, indent=1) + "\n"); print(L, "done", flush=True)


def report():
    R = {L: json.loads((OUT / f"t612_{L}.json").read_text()) for L in "AB"}; c = json.loads((OUT / "controls.json").read_text())
    ab = [R[L]["verdict_lag2_above_p95"] for L in "AB"]
    kind = "alternation" if all(ab) else "one-line tie suffices" if not any(ab) else "mixed"
    verdict = {"alternation": "favored", "one-line tie suffices": "refuted", "mixed": "undecided"}[kind]
    if not c["c3"] and verdict != "undecided": verdict_note = " (supplementary calibration 3 failed: capped at undecided)"; verdict = "undecided"
    else: verdict_note = ""
    (OUT / "t612.md").write_text("")
    say("t612.md", "## T612: does he alternate his line openers?", "", f"Plan: `plan.md`. Controls: `controls.md` (required pass: {c['pass']}; supplementary 3 {c['c3']}, 4 {c['c4']}). "
        f"Same-glyph O/E of line openings at lag k inside paragraphs (all k lines in one paragraph). Shuffle null: openings permuted within page, 2,000 draws, seed 612. "
        f"Chain null: first-order chain fitted per illustration section to inside-paragraph lag-1 pairs, regenerated on the real page layout, 1,000 draws.", "",
        "### Same-opening O/E by lag", "", "| Lang | Lag | Pairs | O/E | Shuffle mean (95% band) | Chain mean | Chain 95% band | Chain p95 | Above p95 |", "|---|---:|---:|---:|---|---:|---|---:|---|")
    for L in "AB":
        for k in LAGS:
            x = R[L]["lags"][f"lag{k}"]
            say("t612.md", f"| {L} | {k} | {R[L]['pairs'][str(k)]} | {x['obs']:.3f} | {x['shuffle_mean']:.3f} ({x['shuffle_lo']:.3f}-{x['shuffle_hi']:.3f}) | {x['chain_mean']:.3f} | {x['chain_lo']:.3f}-{x['chain_hi']:.3f} | {x['chain_p95']:.3f} | {'yes' if x['above_p95'] else 'no'}{'' if k == 2 else ' (exploratory)'} |")
    say("t612.md", "", f"### Decision (lag 2, one-sided chain 95th percentile)", "", f"A above: {ab[0]}; B above: {ab[1]}. Reading: **{kind}**. Verdict: **{verdict}**{verdict_note}.", "",
        "### Directed cycles (descriptive)", "", "Cycle chosen from the data among the 20 strongest lag-1 cells; its closing windows counted against the chain's draws (cycle fixed).", "",
        "| Lang | Length | Cycle | Edge O/E | Edge O (E) | Edges from | Closing windows | Chain mean (p95) | Shuffle mean | Beyond chain |", "|---|---:|---|---|---|---|---:|---|---:|---|")
    for L in "AB":
        for ln in ("2", "3"):
            x = R[L]["cycles"].get(ln) or R[L]["cycles"].get(int(ln))
            if not x: say("t612.md", f"| {L} | {ln} | none | | | | | | | |"); continue
            say("t612.md", f"| {L} | {ln} | {'>'.join(x['cycle'] + [x['cycle'][0]])} | {', '.join(f'{v:.2f}' for v in x['edge_oe'])} | {', '.join(f'{o} ({e:.1f})' for o, e in zip(x['edge_O'], x['edge_E']))} | {x['edges']} | {x['closing_obs']} | {x['chain_mean']:.1f} ({x['chain_p95']:.1f}) | {x['shuffle_mean']:.1f} | {'yes' if x['beyond_chain'] else 'no'} |")
    say("t612.md", "", "### Exploratory", "", "| Lang | Chain fitted per language only: lag-2 O/E | Chain mean (p95) | Above |", "|---|---:|---|---|")
    for L in "AB":
        x = R[L]["exploratory_language_chain"]; say("t612.md", f"| {L} | {x['lag2_obs']:.3f} | {x['lag2_mean']:.3f} ({x['lag2_p95']:.3f}) | {x['above']} |")
    say("t612.md", "", "Lag 2 by illustration section (chain fitted per section; `rest` = sections under 150 inside pairs):", "", "| Lang | Section | O/E | Chain mean (p95) | Above |", "|---|---|---:|---|---|")
    for L in "AB":
        for nm, x in R[L]["lag2_by_group"].items(): say("t612.md", f"| {L} | {nm} | {x['obs']:.3f} | {x['chain_mean']:.3f} ({x['chain_p95']:.3f}) | {x['above']} |")
    (OUT / "verdict.json").write_text(json.dumps(dict(kind=kind, verdict=verdict, note=verdict_note)) + "\n")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    st = sys.argv[6]
    {"repro": O.repro, "ctl": lambda: ctl(sys.argv[7]), "ctlreport": ctlreport, "run": lambda: run(sys.argv[7]), "report": report, "power": lambda: power(sys.argv[7])}[st]()
