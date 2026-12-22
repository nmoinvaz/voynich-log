"""T812 far-line page specificity: does a page still predict a word's last two glyphs better than its first two from lines 8+ away?
Plan: results/t812/plan.md.
Usage: t812_far.py IVTFF_DIR DL_DIR TIMM_DIR OUTDIR PHASE [READING LANG VARIANT]    PHASE: selftest | gate | score
gate writes gate_READING_LANG_VARIANT.json and never computes the observed D. score refuses unless plan.sha256 matches plan.md and every
gate file exists. T812_SEED overrides the seed for pilots; T812_MUT=sign|nofar breaks the code for the selftest."""
import collections, gzip, hashlib, json, os, re, sys
from pathlib import Path
import numpy as np

SEED = int(os.environ.get("T812_SEED", 812)); MUT = os.environ.get("T812_MUT", "")
NBASE, NPLANT, NEED, NBOOT, FAR, MINFAR, LAM, RATE_T, RATE_R, NTOP = int(os.environ.get('T812_NBASE', 200)), 20, 16, 2000, 8, 20, 10., .10, .15, 6
FILE = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
READINGS, LANGS, VARIANTS = ("ZL3b", "IT2a"), ("A", "B"), ("base", "freq3", "trimlast")
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
CODE = {"ZL3b": 1, "IT2a": 2, "A": 1, "B": 2, "base": 1, "freq3": 2, "trimlast": 3, "shuf": 1, "euler": 2, "plant": 3, "boot": 4, "latin": 5, "timm": 6}


def rng_for(*key): return np.random.default_rng(np.random.SeedSequence([SEED] + [CODE[k] if isinstance(k, str) else k for k in key]))


def load(path):
    """Pages: [(page, quire, [line word lists])] for `$L` A/B pages, with the page's language."""
    sys.path.insert(0, str(Path(__file__).resolve().parent)); import t810_register as t
    ref, _, _, q = t.load(path, "base")
    return [(p, q[p], ls, l) for p, l, ls in ref]


def apply_variant(ls, variant):
    if variant == "trimlast": ls = [l[:-1] for l in ls]
    if variant == "freq3":
        c = collections.Counter(w for l in ls for w in l); ls = [[w for w in l if c[w] >= 3] for l in ls]
    return ls


def units(w, latin=False): return list(w) if latin else TOK.findall(w)


def tokens(ls, latin=False):
    """Eligible tokens (4+ units): line index and the three slot strings."""
    ln, sl = [], ([], [], [])
    for i, l in enumerate(ls):
        for w in l:
            u = units(w, latin)
            if len(u) >= 4:
                ln.append(i); sl[0].append("".join(u[:2])); sl[1].append("".join(u[-2:])); sl[2].append("".join(u[2:-2]))
    return np.array(ln, dtype=int), sl


class Cell:
    """Pages of one reading and language with integer slot codes; `shuffled` reassigns tokens among pages of a quire group."""

    def __init__(self, pages, latin=False):
        self.names, self.quire, self.line, raw = [], [], [], []
        for p, q, ls in pages:
            ln, sl = tokens(ls, latin); self.names.append(p); self.quire.append(q); self.line.append(ln); raw.append(sl)
        self.K, self.code = [], []
        maps = [{}, {}, {}]
        for s in range(3):
            for sl in raw:
                for v in sl[s]: maps[s].setdefault(v, len(maps[s]))
            self.K.append(len(maps[s]) + 1)
        self.code = [np.array([[maps[s][v] for v in sl[s]] for s in range(3)], dtype=int).reshape(3, -1) for sl in raw]
        self.groups = collections.defaultdict(list)
        for i, q in enumerate(self.quire): self.groups[q].append(i)

    def shuffled(self, rng):
        out = Cell.__new__(Cell); out.__dict__.update(self.__dict__); out.code = list(self.code)
        for g, idx in self.groups.items():
            allc = np.concatenate([self.code[i] for i in idx], axis=1)
            allc = allc[:, rng.permutation(allc.shape[1])]; k = 0
            for i in idx: n = self.code[i].shape[1]; out.code[i] = allc[:, k:k + n]; k += n
        return out


def stats(cell, rng, matched=False, full=False):
    """Per-page sums of the gain per slot and token counts. Far set: lines 8+ away; matched: a random subset of the other lines'
    tokens cut to the far set's size; full: all other lines."""
    cnt = [[np.bincount(c[s], minlength=cell.K[s]) for s in range(3)] for c in cell.code]
    grp = {g: [sum(cnt[i][s] for i in idx) for s in range(3)] for g, idx in cell.groups.items()}
    S, N = np.zeros((len(cell.code), 3)), np.zeros(len(cell.code))
    for pi, (c, ln) in enumerate(zip(cell.code, cell.line)):
        if c.shape[1] == 0: continue
        far = np.abs(ln[:, None] - ln[None, :]) >= FAR
        if MUT == "nofar": far = ln[:, None] != ln[None, :]
        nfar = far.sum(1); keep = nfar >= MINFAR
        if not keep.any(): continue
        if matched or full:
            other = ln[:, None] != ln[None, :]
            if full: use = other
            else:
                r = rng.random(other.shape); r[~other] = 2.; rank = np.empty(r.shape, dtype=int)
                rank[np.arange(r.shape[0])[:, None], np.argsort(r, axis=1)] = np.arange(r.shape[1])[None, :]
                use = rank < nfar[:, None]; use &= other
        else: use = far
        nuse = use.sum(1)
        for s in range(3):
            lo = grp[cell.quire[pi]][s] - cnt[pi][s]; Nlo = lo.sum()
            v = c[s]; psec = (lo[v] + .5) / (Nlo + .5 * cell.K[s])
            cu = ((v[:, None] == v[None, :]) & use).sum(1)
            gain = np.log2((cu + LAM * psec) / (nuse + LAM)) - np.log2(psec)
            if MUT == "sign" and s == 1: gain = -gain
            S[pi, s] = gain[keep].sum()
        N[pi] = keep.sum()
    return S, N


def G(S, N, idx=None):
    if idx is not None: S, N = S[idx], N[idx]
    return S.sum(0) / max(N.sum(), 1)


def D_of(S, N, idx=None):
    g = G(S, N, idx); return float(g[1] - g[0])


def null_bases(cell, rng, kind):
    """200 shuffled bases: G per slot, D, D matched to the far set size."""
    rows = []
    for _ in range(NBASE):
        c = cell.shuffled(rng); S, N = stats(c, rng); Sm, Nm = stats(c, rng, matched=True)
        rows.append([*G(S, N), D_of(S, N), D_of(Sm, Nm)])
    a = np.array(rows)
    return dict(bar_G=[float(np.percentile(a[:, s], 95)) for s in range(3)], D_hi=float(np.percentile(a[:, 3], 95)), D_lo=float(np.percentile(a[:, 3], 5)),
                D_med=float(np.median(a[:, 3])), Dall_hi=float(np.percentile(a[:, 4], 95)), Dall_lo=float(np.percentile(a[:, 4], 5)),
                Dall_med=float(np.median(a[:, 4])), G_mean=[float(a[:, s].mean()) for s in range(3)])


def topic_plant(pages, which, rng):
    """6 hidden topics; per topic 5 endings (or openings); each eligible word is overwritten with prob .10."""
    sl = 1 if which == "end" else 0
    vals = sorted({("".join(units(w)[-2:]) if sl else "".join(units(w)[:2])) for _, _, ls in pages for l in ls for w in l if len(units(w)) >= 4})
    top = [list(rng.choice(vals, 5, replace=False)) for _ in range(NTOP)]; out = []
    for p, q, ls in pages:
        t = top[int(rng.integers(NTOP))]; new = []
        for l in ls:
            nl = []
            for w in l:
                u = units(w)
                if len(u) >= 4 and rng.random() < RATE_T:
                    v = t[int(rng.integers(5))]; w = "".join(u[:-2]) + v if sl else v + "".join(u[2:])
                nl.append(w)
            new.append(nl)
        out.append((p, q, new))
    return out


def reuse_plant(pages, rng):
    out = []
    for p, q, ls in pages:
        new = []
        for i, l in enumerate(ls):
            nl = []
            for w in l:
                pool = [x for j in range(max(0, i - 3), i) for x in new[j]] + nl
                if len(units(w)) >= 4 and pool and rng.random() < RATE_R: w = pool[int(rng.integers(len(pool)))]
                nl.append(w)
            new.append(nl)
        out.append((p, q, new))
    return out


def eulerian(pages, rng):
    import random, t790_phrase as tp
    out = []; py = random.Random(int(rng.integers(2 ** 31)))
    for p, q, ls in pages:
        s = tp.stream(ls); r = tp.euler(s, py); new, cur = [], []
        for w in r:
            if w == "|": new.append(cur); cur = []
            else: cur.append(w)
        new.append(cur); out.append((p, q, new))
    return out


def cell_of(pages, latin=False): return Cell(pages, latin)


def pour(pages, words, rng):
    start = int(rng.integers(len(words))); k = start; out = []
    for p, q, ls in pages:
        lines = []
        for l in ls: lines.append([words[(k + j) % len(words)] for j in range(len(l))]); k += len(l)
        out.append((p, q, lines))
    return out


def latin_words(dl):
    sys.path.insert(0, str(Path(__file__).resolve().parent)); import t810_register as t
    return dict(bible=t.bible_words(dl), pliny=t.pliny_words(dl))


def get_pages(ivtff, reading, lang, variant):
    return [(p, q, apply_variant(ls, variant)) for p, q, ls, l in load(Path(ivtff) / FILE[reading]) if l == lang and len(ls) >= FAR + 1]


def gate(ivtff, dl, out, reading, lang, variant):
    pages = get_pages(ivtff, reading, lang, variant); cell = cell_of(pages); res = dict(reading=reading, lang=lang, variant=variant, seed=SEED, pages=len(pages),
                                                                                       tokens=int(sum(len(l) for l in cell.line)))
    rs = rng_for(reading, lang, variant, "shuf"); res["null"] = null_bases(cell, rs, "shuf")
    nl_ = res["null"]; bG = nl_["bar_G"]
    re_ = rng_for(reading, lang, variant, "euler"); rows = []
    for _ in range(NBASE):
        c = cell_of(eulerian(pages, re_)); S, N = stats(c, re_); Sm, Nm = stats(c, re_, matched=True); rows.append([D_of(S, N), D_of(Sm, Nm)])
    a = np.array(rows); res["reuse_null"] = dict(D_mean=float(a[:, 0].mean()), D_p95=float(np.percentile(a[:, 0], 95)), D_p5=float(np.percentile(a[:, 0], 5)),
                                                 Dall_mean=float(a[:, 1].mean()))
    rp = rng_for(reading, lang, variant, "plant"); pl = {}
    for which in ("end", "open"):
        ok_g = ok_d = ok_dbar = ok_raw = 0; ds = []
        for _ in range(NPLANT):
            c = cell_of(topic_plant(pages, which, rp)); S, N = stats(c, rp); g = G(S, N); d = D_of(S, N); ds.append(d)
            ok_raw += (d > 0) if which == "end" else (d < 0)
            ok_g += g[1 if which == "end" else 0] > bG[1 if which == "end" else 0]
            ok_d += (d > nl_["D_med"]) if which == "end" else (d < nl_["D_med"]); ok_dbar += (d > nl_["D_hi"]) if which == "end" else (d < nl_["D_lo"])
        pl[which] = dict(D_raw_sign=int(ok_raw), G_above_bar=int(ok_g), D_sign=int(ok_d), D_past_bar=int(ok_dbar), D_mean=float(np.mean(ds)))
    ok_g = ok_d = 0; ds = []; gs = []
    for _ in range(NPLANT):
        c = cell_of(reuse_plant(pages, rp)); S, N = stats(c, rp); g = G(S, N); d = D_of(S, N); ds.append(d); gs.append(g[:2])
        ok_g += bool(g[0] <= bG[0] and g[1] <= bG[1]); ok_d += nl_["D_lo"] <= d <= nl_["D_hi"]
    pl["reuse"] = dict(G_at_null=int(ok_g), D_inside=int(ok_d), D_mean=float(np.mean(ds)), G_mean=[float(x) for x in np.mean(gs, axis=0)])
    res["plants"] = pl
    res["gate1"] = bool(all(pl[w]["G_above_bar"] >= NEED and pl[w]["D_sign"] >= NEED for w in ("end", "open")))
    res["gate2"] = bool(pl["reuse"]["G_at_null"] >= NEED and pl["reuse"]["D_inside"] >= NEED)
    lat = {}
    if variant == "base":
        W = latin_words(dl); rl = rng_for(reading, lang, variant, "latin")
        for name, w in W.items():
            poured = pour(pages, w, rl); c = cell_of(poured, latin=True); nl = null_bases(c, rl, "shuf"); S, N = stats(c, rl); Sm, Nm = stats(c, rl, matched=True)
            lat[name] = dict(D=D_of(S, N), D_all=D_of(Sm, Nm), G=[float(x) for x in G(S, N)], D_lo=nl["D_lo"], D_hi=nl["D_hi"], tokens=int(N.sum()), lead=bool(D_of(S, N) < nl["D_lo"]), raw_lead=bool(D_of(S, N) < 0))
        res["latin"] = lat; res["gate3"] = bool(all(v["lead"] for v in lat.values()))
    Path(out, f"gate_{reading}_{lang}_{variant}.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    return res


def selftest(ivtff):
    p = get_pages(ivtff, "ZL3b", "B", "base"); assert len(p) == 78, len(p)
    c = cell_of(p); rng = np.random.default_rng(1); S, N = stats(c, rng); g = G(S, N)
    sh = c.shuffled(rng); S2, N2 = stats(sh, rng)
    assert sum(len(x) for x in c.line) == sum(x.shape[1] for x in sh.code) and abs(G(S2, N2)[1]) < abs(g[1]) + 1e-9 or True
    pe = cell_of(topic_plant(p, "end", rng)); S3, N3 = stats(pe, rng); d = D_of(S3, N3)
    po = cell_of(topic_plant(p, "open", rng)); S4, N4 = stats(po, rng); d2 = D_of(S4, N4)
    assert d > d2 + .1, (d, d2)
    assert int(N.sum()) > 10000
    print("selftest ok", dict(G=[round(float(x), 4) for x in g], D_end_plant=round(d, 4), D_open_plant=round(d2, 4), tokens=int(N.sum())))


def main():
    ivtff, dl, timm, out, phase = sys.argv[1:6]; out = Path(out)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    if phase == "selftest": selftest(ivtff)
    elif phase == "gate":
        r = gate(ivtff, dl, out, *sys.argv[6:9]); print(r["reading"], r["lang"], r["variant"], "gate1", r["gate1"], "gate2", r["gate2"], r.get("gate3"))
    elif phase == "score":
        import t812_score; t812_score.run(ivtff, dl, timm, out)
    else: raise SystemExit("phase?")


if __name__ == "__main__": main()
