"""T810 register: do the 30 ZL panels without an A/B tag read like A pages, B pages, or neither? Plan: results/t810/plan.md.
Usage: t810_register.py IVTFF_DIR DL_DIR OUTDIR PHASE [READING VARIANT]
PHASE: selftest | gate | score    READING: ZL3b | IT2a    VARIANT: base | trim | merge
gate writes gate_READING_VARIANT.json (sizes, bars, power, mix plant, Latin control) and never scores a panel.
score refuses unless plan.sha256 matches plan.md and all six gate files exist.
T810_SEED overrides the seed for pilots; T810_MUT=noexclude|flip breaks the code for the selftest."""
import collections, hashlib, html, json, os, re, sys
from pathlib import Path
import numpy as np

SEED = int(os.environ.get("T810_SEED", 810)); MUT = os.environ.get("T810_MUT", "")
NNULL, NGATE, NPLANT, NEED, MINW, MIX, POWER = 2000, 2000, 20, 16, 40, .3, .8
SWEEP, NSWEEP = (.1, .2, .3, .5, .7, .9), 200
FILE = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
READINGS, VARIANTS = ("ZL3b", "IT2a"), ("base", "trim", "merge")
CODE = {"ZL3b": 1, "IT2a": 2, "base": 1, "trim": 2, "merge": 3, "null": 1, "gate": 2, "plant": 3, "fresh": 4, "sweep": 5}


def rng_for(reading, variant, purpose):
    return np.random.default_rng(np.random.SeedSequence([SEED, CODE[reading], CODE[variant], CODE[purpose]]))


def words_of(text, variant):
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
    t = t.replace(",", "" if variant == "merge" else ".")
    w = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
    return w[1:-1] if variant == "trim" else w


def load(path, variant):
    """Returns (ref pages [(page, L, lines)], panels {page: lines of C, R and P}, labels {Q: words}, Q of every page)."""
    hdr, kinds = {}, collections.OrderedDict()
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f[0-9a-z]+)>\s+<!(.*)>", raw)
        if h: hdr[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])); continue
        m = re.match(r"<(f[0-9a-z]+)\.(\d+),([^>]*)>\s*(.*)", raw)
        if not m or m[1] not in hdr: continue
        k = re.sub(r"[@+*=~&]", "", m[3])[:1]
        w = words_of(m[4], variant)
        if w: kinds.setdefault(m[1], collections.defaultdict(list))[k].append(w)
    ref, panels, labels = [], collections.OrderedDict(), collections.defaultdict(list)
    for p, d in hdr.items():
        K = kinds.get(p, {})
        if d.get("L") in ("A", "B"):
            if K.get("P"): ref.append((p, d["L"], K["P"]))
        else:
            ls = [l for k in "CRP" for l in K.get(k, [])]
            if sum(map(len, ls)) >= MINW: panels[p] = ls
            for l in K.get("L", []): labels[d.get("Q", "?")] += l
    return ref, panels, dict(labels), {p: d.get("Q") for p, d in hdr.items()}


def flat(ls): return [w for l in ls for w in l]


class Model:
    """Two smoothed unigram word models over the reference pages; a word the side never saw backs off to its
    first-two and last-two glyph classes. Side counts exclude one page when scoring that page."""

    def __init__(self, ref):
        self.ref = ref; self.page = {}
        self.side = {s: dict(c=collections.Counter(), f=collections.Counter(), l=collections.Counter(), N=0) for s in "AB"}
        for p, s, ls in ref:
            w = flat(ls); pc = dict(c=collections.Counter(w), f=collections.Counter(x[:2] for x in w),
                                    l=collections.Counter(x[-2:] for x in w), N=len(w))
            self.page[p] = (s, pc)
            sd = self.side[s]
            for k in "cfl": sd[k].update(pc[k])
            sd["N"] += pc["N"]
        self.kf = len({x for s in "AB" for x in self.side[s]["f"]}) + 1
        self.kl = len({x for s in "AB" for x in self.side[s]["l"]}) + 1
        for s in "AB": self.side[s]["alpha"] = sum(1 for v in self.side[s]["c"].values() if v == 1)

    def logp(self, words, excl=None):
        """log2 probabilities of words under models A and B; page `excl` is left out of its own side."""
        out = np.empty((2, len(words)))
        ex = self.page[excl] if excl else None
        for i, s in enumerate("AB"):
            sd = self.side[s]; skip = ex and ex[0] == s and MUT != "noexclude"
            N = sd["N"] - (ex[1]["N"] if skip else 0); a = sd["alpha"]
            cache = {}
            for j, w in enumerate(words):
                v = cache.get(w)
                if v is None:
                    c = sd["c"][w] - (ex[1]["c"][w] if skip else 0)
                    f = sd["f"][w[:2]] - (ex[1]["f"][w[:2]] if skip else 0)
                    l = sd["l"][w[-2:]] - (ex[1]["l"][w[-2:]] if skip else 0)
                    q = (f + .5) / (N + .5 * self.kf) * (l + .5) / (N + .5 * self.kl)
                    v = cache[w] = np.log2((c + a * q) / (N + a))
                out[i, j] = v
        return out


class Pool:
    """Per-word scores of held-out reference pages, by side, with window sums by cumulative sums."""

    def __init__(self, model):
        self.side = {}
        for s in "AB":
            pages = [(p, flat(ls)) for p, t, ls in model.ref if t == s]
            arrs = []
            for p, w in pages:
                lp = model.logp(w, p)
                arrs.append(np.vstack([(lp[1] - lp[0]) if MUT == "flip" else (lp[0] - lp[1]), lp[0], lp[1]]))
            self.side[s] = dict(arr=arrs, len=np.array([a.shape[1] for a in arrs]))
            cs = [np.concatenate([np.zeros((3, 1)), np.cumsum(a, axis=1)], axis=1) for a in arrs]
            self.side[s]["cs"] = np.concatenate(cs, axis=1)
            self.side[s]["off"] = np.cumsum([0] + [c.shape[1] for c in cs])[:-1]
            self.side[s]["tok"] = np.concatenate(arrs, axis=1)

    def draws(self, s, n, k, rng):
        d = self.side[s]; el = np.flatnonzero(d["len"] >= n)
        if len(el) == 0: return None
        w = (d["len"][el] - n + 1).astype(float)
        i = el[rng.choice(len(el), size=k, p=w / w.sum())]
        st = (rng.random(k) * (d["len"][i] - n + 1)).astype(int)
        lo = d["off"][i] + st
        return (d["cs"][:, lo + n] - d["cs"][:, lo]) / n, i, st

    def stats(self, tri):
        """tri: rows lr, la, lb as per-word means -> (delta, H_A, H_B)."""
        return tri[0], -tri[1], -tri[2]


def pct(x, q): return float(np.percentile(x, q))


def bars(pool, n, rng):
    dA, _, _ = pool.draws("A", n, NNULL, rng); dB, _, _ = pool.draws("B", n, NNULL, rng)
    return dict(dB95=pct(dB[0], 95), dA05=pct(dA[0], 5), hA95=pct(-dA[1], 95), hB95=pct(-dB[2], 95))


def call(delta, hA, hB, b):
    if hA > b["hA95"] and hB > b["hB95"]: return "outside both"
    a, bb = delta > b["dB95"] and hA <= b["hA95"], delta < b["dA05"] and hB <= b["hB95"]
    if a and not bb: return "A-like"
    if bb and not a: return "B-like"
    return "between"


def calls(tri, b):
    d, hA, hB = tri[0], -tri[1], -tri[2]
    return [call(*x, b) for x in zip(d, hA, hB)]


def frac(cs, want): return sum(c == want for c in cs) / max(1, len(cs))


def mix_plant(pool, n, rng, mix=MIX, k=NPLANT):
    """B draws with a fraction of positions replaced by A tokens, and the reverse; detected is past the null bar."""
    b = pool.bars_[n]; out = {}
    for src, oth, key in (("B", "A", "ba"), ("A", "B", "ab")):
        tri, i, st = pool.draws(src, n, k, rng); hit = 0
        tok = pool.side[oth]["tok"]
        for r in range(k):
            win = pool.side[src]["arr"][i[r]][:, st[r]:st[r] + n].copy()
            m = int(round(mix * n)); pos = rng.choice(n, m, replace=False)
            win[:, pos] = tok[:, rng.integers(0, tok.shape[1], m)]
            d = win.mean(axis=1)
            hit += (d[0] > b["dB95"]) if src == "B" else (d[0] < b["dA05"])
        out[key] = int(hit)
    return out


def bible_words(dl):
    raw = (Path(dl) / "bible/Latin.xml").read_text(encoding="utf-8"); out = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        out += re.findall(r"[^\W\d_]+", html.unescape(seg).lower())
    return out


def latin(s):
    return re.findall(r"[a-z]+", html.unescape(s).lower().replace("j", "i").replace("v", "u"))


def pliny_words(dl, books=range(20, 28)):
    s = (Path(dl) / "pliny/phi0978.phi001.perseus-lat2.xml").read_text(encoding="utf-8"); out = []
    for n, body in re.findall(r'<div type="textpart" subtype="book" n="(\d+)">(.*?)(?=<div type="textpart" subtype="book"|</body>)', s, re.S):
        if int(n) in books:
            out += latin(re.sub(r"<[^>]+>", " ", re.sub(r"<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>", " ", body, flags=re.S)))
    return out


def apicius_words(dl):
    out = []
    for f in sorted(Path(dl, "apicius").glob("apicius[1-5].shtml")):
        t = re.sub(r"<(script|style)\b.*?</\1>|<title>.*?</title>", " ", f.read_text(encoding="utf-8", errors="ignore"), flags=re.S | re.I)
        out += latin(re.sub(r"<[^>]+>", " ", t))
    return out


def pour(ref, side_words, start, side):
    out, k = [], start[side]
    for p, s, ls in ref:
        if s != side: continue
        lines = []
        for x in ls:
            lines.append([side_words[(k + j) % len(side_words)] for j in range(len(x))]); k += len(x)
        out.append((p, s, lines))
    return out, k


def control(ref, sizes, dl, reading, variant):
    """Vulgate poured into the A layouts, Pliny into the B layouts, the same pipeline; fresh Vulgate, Pliny and
    Apicius draws of each panel size are called against the Latin null bars."""
    bw, pw, aw = bible_words(dl), pliny_words(dl), apicius_words(dl)
    rng = rng_for(reading, variant, "fresh")
    sb, sp = int(rng.integers(0, len(bw) // 2)), int(rng.integers(0, len(pw) // 2))
    pa, endb = pour(ref, bw, dict(A=sb), "A"); pb, endp = pour(ref, pw, dict(B=sp), "B")
    mod = Model(pa + pb); pool = Pool(mod); res = {}
    fresh = dict(A=bw[endb + 1000:], B=pw[endp + 1000:], O=aw)
    arrs = {}
    for key, txt in fresh.items():
        u = sorted(set(txt)); lp = mod.logp(u); ix = {w: i for i, w in enumerate(u)}
        t = lp[:, [ix[w] for w in txt]]
        arrs[key] = np.concatenate([np.zeros((3, 1)), np.cumsum(np.vstack([t[0] - t[1], t[0], t[1]]), axis=1)], axis=1)
    for n in sizes:
        b = bars(pool, n, rng); row = {}
        for key, cs_ in arrs.items():
            st = rng.integers(0, cs_.shape[1] - n - 1, NGATE)
            cs = calls((cs_[:, st + n] - cs_[:, st]) / n, b)
            row[key] = dict(A=frac(cs, "A-like"), B=frac(cs, "B-like"), out=frac(cs, "outside both"))
        ha, _, _ = pool.draws("A", n, NGATE, rng); hb, _, _ = pool.draws("B", n, NGATE, rng)
        res[n] = dict(vulgate_A=frac(calls(ha, b), "A-like"), pliny_B=frac(calls(hb, b), "B-like"), apicius_out=row["O"]["out"],
                      fresh_vulgate_A=row["A"]["A"], fresh_pliny_B=row["B"]["B"])
    return res, dict(bible_start=sb, pliny_start=sp, apicius_words=len(aw), bible_words=len(bw), pliny_words=len(pw))


def sizes_of(panels, labels):
    return sorted({sum(map(len, ls)) for ls in panels.values()} | {len(w) for w in labels.values() if len(w) >= MINW})


def gate(ivtff, dl, out, reading, variant):
    ref, panels, labels, _ = load(Path(ivtff) / FILE[reading], variant)
    sizes = sizes_of(panels, labels); mod = Model(ref); pool = Pool(mod)
    rb, rg, rp = rng_for(reading, variant, "null"), rng_for(reading, variant, "gate"), rng_for(reading, variant, "plant")
    rs = rng_for(reading, variant, "sweep")
    pool.bars_ = {n: bars(pool, n, rb) for n in sizes}; res = {}
    for n in sizes:
        b = pool.bars_[n]; row = dict(bars=b)
        for s, want in (("A", "A-like"), ("B", "B-like")):
            tri, _, _ = pool.draws(s, n, NGATE, rg)
            row["power_" + s] = frac(calls(tri, b), want)
        row["plant"] = mix_plant(pool, n, rp)
        row["sweep"] = {f"{f:.1f}": {k2: v / NSWEEP for k2, v in mix_plant(pool, n, rs, f, NSWEEP).items()} for f in SWEEP}
        row["testable"] = bool(row["power_A"] >= POWER and row["power_B"] >= POWER
                               and row["plant"]["ba"] >= NEED and row["plant"]["ab"] >= NEED)
        res[n] = row
    ctl, meta = control(ref, sizes, dl, reading, variant)
    for n in sizes: res[n]["control"] = ctl[n]
    pages = collections.Counter(s for _, s, _ in ref)
    d = dict(reading=reading, variant=variant, seed=SEED, ref_pages=dict(pages), ref_words=sum(len(flat(l)) for _, _, l in ref),
             panels={p: sum(map(len, ls)) for p, ls in panels.items()}, labels={q: len(w) for q, w in labels.items()},
             sizes=res, control_meta=meta)
    Path(out, f"gate_{reading}_{variant}.json").write_text(json.dumps(d, indent=1, sort_keys=True) + "\n")
    return d


def selftest(ivtff):
    b = dict(dB95=1., dA05=-1., hA95=8., hB95=8.)
    assert call(2, 7, 9, b) == "A-like" and call(-2, 9, 7, b) == "B-like" and call(0, 7, 7, b) == "between"
    assert call(2, 9, 9, b) == "outside both" and call(2, 9, 7, b) == "between" and call(2, 7, 9, dict(b, dB95=3.)) == "between"
    ref, panels, labels, _ = load(Path(ivtff) / FILE["ZL3b"], "base")
    assert collections.Counter(s for _, s, _ in ref) == collections.Counter(A=114, B=82), "reference page counts"
    assert len(panels) == 27, len(panels)
    mod = Model(ref); p, s, ls = next(r for r in ref if r[1] == "A"); w = flat(ls)
    c = collections.Counter(x for _, t, l in ref if t == "A" for x in flat(l))
    uniq = [x for x in w if c[x] == mod.page[p][1]["c"][x]]
    assert uniq, "no page-only word"
    lp = mod.logp(uniq[:1]); lh = mod.logp(uniq[:1], p)
    assert lh[0, 0] < lp[0, 0] - 1, "held-out model still sees the page's own word"
    pool = Pool(mod); rg = np.random.default_rng(5)
    a, _, _ = pool.draws("A", 100, 500, rg); bb, _, _ = pool.draws("B", 100, 500, rg)
    assert a[0].mean() > bb[0].mean() + .5, "A draws do not sit above B draws"
    pool.bars_ = {100: bars(pool, 100, rg)}; m = mix_plant(pool, 100, rg)
    assert 0 <= m["ba"] <= NPLANT and 0 <= m["ab"] <= NPLANT
    print("selftest ok", dict(A=len(ref), mix=m, dA=float(a[0].mean()), dB=float(bb[0].mean())))


def main():
    ivtff, dl, out, phase = sys.argv[1:5]; out = Path(out)
    if phase == "selftest": selftest(ivtff)
    elif phase == "gate":
        d = gate(ivtff, dl, out, sys.argv[5], sys.argv[6])
        print(d["reading"], d["variant"], sum(r["testable"] for r in d["sizes"].values()), "of", len(d["sizes"]), "sizes testable")
    elif phase == "score":
        import t810_score; t810_score.run(ivtff, dl, out)
    else: raise SystemExit("phase?")


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent)); main()
