"""T527: label length and first glyph by position round a ring. Plan: results/t527/plan.md.
Usage: t527_ring_label_order.py REPO BIBLES WORK DL OUT_DIR"""
import math, os, random, re, sys, tempfile
from collections import Counter
from pathlib import Path
from multiprocessing import Pool
from operator import mul
sys.path.insert(0, str(Path(__file__).parent))
from t459_hands import page_info  # noqa: E402
import t517_ring_origin as t517  # noqa: E402
from t495_decan_arcs import LOC, HDR  # noqa: E402
import vx  # noqa: E402

SEED, NCTL, NMC, NMC_CTL = 527, 400, 200000, 4000
GAL = {"k", "t", "p", "f", "cth", "ckh", "cph", "cfh"}
RARE = ["d", "s", "y", "l", "r", "a", "e", "q", "sh", "ch", "i", "n", "m", "g", "x"]
CLKR = re.compile(r"<!\d\d:\d\d>")


def clean(raw):
    """Words of a label as lists of glyphs, or None when any character is unreadable."""
    s = CLKR.sub("", raw)
    s = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", s).replace("<->", ".")
    s = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", s)).replace(",", ".")
    ws = [w for w in s.strip().split(".") if w]
    if not ws or any(not re.fullmatch(r"[a-z]+", w) for w in ws): return None
    return [vx.glyphs(w) for w in ws]


def locus_text(path):
    out = {}
    for raw in open(path, encoding="utf-8", errors="replace"):
        m = LOC.match(raw)
        if m: out[f"{m[1]}.{m[2]}"] = (m[5].rstrip("\n"))
    return out


def get_rings(path, pages):
    """[(page, type, [(locus id, raw text)])] in ZL order, testable rings only."""
    P = t517.parse(path, pages); T = locus_text(path); R = []
    for pg, runs in sorted(P.items()):
        for r in runs:
            if t517.testable(r): R.append((pg, r["type"], [(i, T[i]) for i in r["ids"]]))
    return R


def midrank(x):
    o = sorted(range(len(x)), key=lambda i: x[i]); r = [0.0] * len(x); i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and x[o[j + 1]] == x[o[i]]: j += 1
        for q in range(i, j + 1): r[o[q]] = (i + j) / 2 + 1
        i = j + 1
    return r


def prep(rings):
    """Per ring: readable positions, glyph lists, for scoring."""
    out = []
    for pg, ty, ls in rings:
        W = [clean(tx) for _, tx in ls]; out.append(dict(pg=pg, type=ty, W=W, n=len(W)))
    return out


def centred(r, getlen):
    ix = [i for i, w in enumerate(r["W"]) if w is not None]
    if len(ix) < 3: return None
    lr = midrank([getlen(r["W"][i]) for i in ix]); p = midrank(ix); ma, mb = sum(lr) / len(lr), sum(p) / len(p)
    a, b = [x - ma for x in lr], [x - mb for x in p]; sa, sb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
    return a, b, sa, sb, len(ix)


def length_stat(rings, getlen):
    """Weighted mean Spearman rho; per-ring detail."""
    num = den = 0.0; det = []
    for r in rings:
        c = centred(r, getlen)
        if c is None: det.append(0.0); continue
        a, b, sa, sb, n = c; rho = sum(map(mul, a, b)) / (sa * sb) if sa > 0 else 0.0
        det.append(rho); num += rho * n; den += n
    return num / den, det


def glen(w): return sum(len(x) for x in w)
def wlen(w): return len(w)


def perm_null(rings, getlen, rnd, nmc):
    """Null distribution of the weighted mean rho under within-ring label permutation."""
    cs = [c for c in (centred(r, getlen) for r in rings) if c is not None]; den = sum(c[4] for c in cs); out = []
    cs = [(list(c[0]), c[1], c[4] / (c[2] * c[3]) if c[2] > 0 else 0.0) for c in cs]
    for _ in range(nmc):
        t = 0.0
        for a, b, w in cs:
            if w: rnd.shuffle(a); t += w * sum(map(mul, a, b))
        out.append(t / den)
    return out


def pval2(obs, null): return (1 + sum(abs(x) >= abs(obs) - 1e-12 for x in null)) / (len(null) + 1)


def opening(rings):
    """Per ring: (first readable label is first locus?, indicator of first label, k, n, gallows-only ind, commonest-only ind)."""
    rows = []
    for r in rings:
        if r["W"][0] is None: continue
        fg = [w[0][0] for w in r["W"] if w is not None]
        c = Counter(fg); mx = max(c.values()); com = {g for g, v in c.items() if v == mx}
        ind = lambda g: g in GAL or g in com
        f = r["W"][0][0][0]
        rows.append(dict(pg=r["pg"], type=r["type"], n=len(fg), k=sum(ind(g) for g in fg), first=f, ind=int(ind(f)),
                         gal=int(f in GAL), com=int(f in com), kg=sum(g in GAL for g in fg), kc=sum(g in com for g in fg), commonest=sorted(com)))
    return rows


def pb_pmf(ps):
    pm = [1.0]
    for p in ps:
        nx = [0.0] * (len(pm) + 1)
        for i, v in enumerate(pm): nx[i] += v * (1 - p); nx[i + 1] += v * p
        pm = nx
    return pm


def pval_pb(ps, obs):
    pm = pb_pmf(ps); return sum(v for v in pm if v <= pm[obs] * (1 + 1e-9))


def score(rings, rnd, nmc):
    rho, det = length_stat(rings, glen); null = perm_null(rings, glen, rnd, nmc) if nmc else [0.0]; p1 = pval2(rho, null) if nmc else 1.0
    rows = opening(rings); obs = sum(x["ind"] for x in rows); p2 = pval_pb([x["k"] / x["n"] for x in rows], obs)
    return dict(rho=rho, p1=p1, obs=obs, nr=len(rows), exp=sum(x["k"] / x["n"] for x in rows), p2=p2, det=det, rows=rows, null=null)


# ---- synthetic files
def words_text(ws): return ".".join("".join(w) for w in ws)


def synth(rings, mode, rnd):
    """New ring list [(page, type, [(id, text)])]. Labels permuted within ring among readable slots."""
    out = []
    for r, (pg, ty, ls) in zip(PR, rings):
        ix = [i for i, w in enumerate(r["W"]) if w is not None]; ws = [r["W"][i] for i in ix]; rnd.shuffle(ws)
        W = list(r["W"])
        for i, w in zip(ix, ws): W[i] = [list(x) for x in w]
        n = r["n"]
        if mode == "shrink":
            for k, i in enumerate(ix):
                s = i / (n - 1); cut = int(s) + (rnd.random() < s - int(s)); w = W[i]
                while cut > 0 and sum(len(x) for x in w) > 1:
                    if len(w[-1]) > 1: w[-1].pop()
                    else: w.pop()
                    cut -= 1
        if mode == "open" and W[0] is not None:
            others = Counter(w[0][0] for j, w in enumerate(W) if w is not None and j)
            pool = [g for g in RARE if g not in GAL]; g = min(pool, key=lambda x: (others[x], rnd.random()))
            W[0] = [list(x) for x in W[0]]; W[0][0][0] = g
        labs = [(i0, (ls[j][1] if W[j] is None else words_text(W[j]))) for j, (i0, _) in enumerate(ls)]
        out.append((pg, ty, labs))
    return out


def write_syn(rings, path):
    ln, last = [], None
    for pg, ty, labs in rings:
        if pg != last: ln.append(f"<{pg}>      <! $I=Z>"); last = pg
        for j, (i, tx) in enumerate(labs):
            num = i.split(".")[1]; ln.append(f"<{i},{'@' if j == 0 else '&'}{ty}>   " + (tx if CLKR.search(tx) else "<!00:00>" + tx))
        ln.append(f"<{pg}.9999,@Pz>   zzz")
    Path(path).write_text("\n".join(ln) + "\n")


def reread(rings, tmp, pages):
    """Write synthetic file and read it back through the same parser."""
    f = Path(tmp) / "syn.txt"; write_syn(rings, f); return prep(get_rings(f, pages))


def one_file(job):
    i, m = job; d = f"{TMP}/p{os.getpid()}"; os.makedirs(d, exist_ok=True); rnd = random.Random(f"{SEED}-{i}"); R = reread(synth(RR_G, m, rnd), d, PAGES)
    s = score(R, rnd, NMC_CTL if m != "open" else 0); return m, s["p1"], s["p2"]


def controls(real, rnd, tmp, pages, md):
    global RR_G, TMP, PAGES
    RR_G, TMP, PAGES = real, tmp, pages
    res = {m: dict(p1=[], p2=[]) for m in ("none", "shrink", "open")}
    with Pool(4) as pl:
        for m, p1, p2 in pl.imap_unordered(one_file, [(i, m) for i in range(NCTL) for m in res], chunksize=8):
            res[m]["p1"].append(p1); res[m]["p2"].append(p2)
    sh = lambda v, a: sum(x < a for x in v) / len(v)
    c1 = sh(res["shrink"]["p1"], .01); c2a, c2b = sh(res["none"]["p1"], .01), sh(res["none"]["p2"], .005)
    c3 = sh(res["open"]["p2"], .005); c3a = sh(res["none"]["p2"], .005)
    ok1, ok3 = c1 >= .9 and c2a <= .02, c3 >= .9 and c3a <= .02
    md += ["## Controls (synthetic ZL-format files, real ring layout, real labels permuted within rings)\n", f"{NCTL} files per row; {NMC_CTL} permutation draws per file for the length test; the opening test is exact.\n",
           "| Row | Test | Share with p below bar | Bar | Required |", "|---|---|---:|---|---|",
           f"| C1 planted shrinking (-1 glyph over the ring) | length | {c1:.3f} | .01 | >= .90 |",
           f"| C2 unplanted | length | {c2a:.3f} | .01 | <= .02 |",
           f"| C2 unplanted | opening | {c2b:.3f} | .005 | <= .02 |",
           f"| C3 planted rare opening on first label | opening | {c3:.3f} | .005 | >= .90 |",
           f"| C3 unplanted false alarm | opening | {c3a:.3f} | .005 | <= .02 |", "",
           f"Pass C1/C2: {'yes' if ok1 else 'NO'}. Pass C3: {'yes' if ok3 else 'NO'}.", "",
           "Blind spot: a gallows-only effect cannot move the gallows-or-commonest indicator.", ""]
    return ok1, ok3


if __name__ == "__main__":
    dl, od = Path(sys.argv[4]), Path(sys.argv[5]); od.mkdir(parents=True, exist_ok=True)
    vx.setup(sys.argv[1], dl); rnd = random.Random(SEED)
    zl = dl / "ivtff/ZL3b-n.txt"; info = page_info(zl); pages = set(info)
    zod = {p for p, v in info.items() if v["section"] == "Z"}
    RR = get_rings(zl, pages); PR = prep(RR)
    nl = sum(r["n"] for r in PR); nu = sum(w is None for r in PR for w in r["W"])
    md = ["# T527 results\n", "## Structure (counted before scoring)\n",
          f"Rings: {len(PR)} ({sum(r['pg'] in zod for r in PR)} zodiac, {sum(r['pg'] not in zod for r in PR)} other); labels {nl}; unreadable (left out of both tests, position kept) {nu}.\n",
          "| Page | Type | Labels | Unreadable |", "|---|---|---:|---:|"]
    md += [f"| {r['pg']} | {r['type']} | {r['n']} | {sum(w is None for w in r['W'])} |" for r in PR] + [""]
    with tempfile.TemporaryDirectory() as tmp:
        ok1, ok3 = controls(RR, rnd, tmp, pages, md)
    (od / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not ok1:
        (od / "results.md").write_text("\n".join(md + ["Verdict: control-failed. Manuscript not scored.", ""])); print("control-failed"); sys.exit(0)
    s = score(PR, rnd, NMC)
    md += ["## Manuscript scores\n", "| Test | Statistic | Null | p (two-sided) | Bar |", "|---|---:|---:|---:|---|",
           f"| 1 length vs position (weighted mean Spearman rho) | {s['rho']:+.4f} | mean {sum(s['null']) / len(s['null']):+.4f}, sd {math.sqrt(sum(x * x for x in s['null']) / len(s['null'])):.4f} | {s['p1']:.5f} | .005 |",
           f"| 2 first labels opening in gallows or ring-commonest glyph | {s['obs']} of {s['nr']} rings | expected {s['exp']:.2f} | {s['p2']:.5f} | .005 |", ""]
    md += ["### Per ring\n", "| Page | Type | n | rho | First glyph | Commonest | First label indicator |", "|---|---|---:|---:|---|---|---:|"]
    orows = {(x["pg"], x["type"], x["n"]): x for x in s["rows"]}
    for r, d in zip(PR, s["det"]):
        x = [v for k, v in orows.items() if k[0] == r["pg"] and k[1] == r["type"]]
        x = [v for v in x if v["n"] <= r["n"]][:1]
        md.append(f"| {r['pg']} | {r['type']} | {r['n']} | {d:+.2f} | {x[0]['first'] if x else '-'} | {','.join(x[0]['commonest']) if x else '-'} | {x[0]['ind'] if x else '-'} |")
    md.append("")
    sign1 = s["rho"] < 0
    if s["p1"] < .005 and sign1 or s["p2"] < .005: v = "favored"
    elif s["p1"] > .2 and s["p2"] > .2: v = "refuted"
    else: v = "undecided"
    if s["p1"] < .005 and not sign1 and s["p2"] >= .005: v = "undecided"
    if not ok3: md += ["Control C3 failed: test 2 is not scored for the verdict (untestable); verdict rests on test 1.", ""]; v = "favored" if (s["p1"] < .005 and sign1) else "refuted" if s["p1"] > .2 else "undecided"
    # ---- exploratory
    md += ["## Exploratory (chosen after seeing the scores; not used for the verdict)\n"]
    for nm, sub in (("zodiac rings", [r for r in PR if r["pg"] in zod]), ("other rings", [r for r in PR if r["pg"] not in zod])):
        rho, _ = length_stat(sub, glen); nu_ = perm_null(sub, glen, rnd, 100000)
        md.append(f"- Length rho, {nm}: {rho:+.4f}, p {pval2(rho, nu_):.4f}")
    rw, _ = length_stat(PR, wlen); pw = pval2(rw, perm_null(PR, wlen, rnd, 100000)); md.append(f"- Word count per label vs position, all rings: rho {rw:+.4f}, p {pw:.4f}")
    rows = s["rows"]; md.append(f"- First label opens with a gallows: {sum(x['gal'] for x in rows)} of {len(rows)} rings (expected {sum(x['kg'] / x['n'] for x in rows):.2f}, p {pval_pb([x['kg'] / x['n'] for x in rows], sum(x['gal'] for x in rows)):.4f})")
    md.append(f"- First label opens with the ring's commonest glyph: {sum(x['com'] for x in rows)} of {len(rows)} rings (expected {sum(x['kc'] / x['n'] for x in rows):.2f}, p {pval_pb([x['kc'] / x['n'] for x in rows], sum(x['com'] for x in rows)):.4f})")
    L = [(i / (r["n"] - 1), glen(w)) for r in PR for i, w in enumerate(r["W"]) if w is not None]
    md += ["", "Mean glyph count by fifth of the ring (position fraction):", "", "| Fifth | Labels | Mean glyphs |", "|---|---:|---:|"]
    for q in range(5):
        v_ = [l for f, l in L if min(int(f * 5), 4) == q]; md.append(f"| {q + 1} | {len(v_)} | {sum(v_) / len(v_):.2f} |")
    fl = [glen(r["W"][0]) for r in PR if r["W"][0] is not None]; md += ["", f"First-label mean glyphs {sum(fl) / len(fl):.2f} over {len(fl)} rings; all labels {sum(l for _, l in L) / len(L):.2f}.", ""]
    md += [f"Verdict: {v} (length p {s['p1']:.5f}, rho {s['rho']:+.4f}; opening p {s['p2']:.5f}; controls C1 and C3 {'pass' if ok1 and ok3 else 'see above'}).", ""]
    (od / "results.md").write_text("\n".join(md)); print("\n".join(md[-40:]))
