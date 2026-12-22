"""T916: do lines carry a quota of word classes? Plan: results/t916/plan.md.
Usage: t916_quota.py REPO DL OUTDIR STEP [arg]
STEP: reader | dry i:tq:tw:tc | gates i | controls k/n | merge | det DIR NAME.. | score | beside [ctl]
Plants, gates and controls never compute R on the manuscript line counts. score refuses unless plan.sha256 matches plan.md and the
gate (B cells), control and determinism files pass. A cells' gates are information only."""
import csv, gzip, hashlib, math, random, re, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t865_alternation as T
B = T.B

SEED = 916
READINGS = T.READINGS
CLASSES = ("G", "Q", "C", "Y", "N", "L")
PS, QB, CB = .0025, .88, 1.12
MINLINE, PAGE = 7, 400
DRAWS, BOOT, CTRL_D, GBOOT = 10000, 10000, 2000, 1000
COPIES, CAL_COPIES, CAL_ITERS, NRED = 1000, 8, 14, 10
TQ, TW, TC = .80, .93, 1.25
NEED, FALSE_MAX, EVEN_NEED, WEAK_MAX, CONTIG_MAX = 900, 30, 800, 200, 30
C_NAT, C_RED = 9, 30
SHARE_B = (.06, .21, .26, .47, .17, .29)
SHARE_A = (.12, .12, .30, .34, .14, .36)


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


def ms_labels(ws):
    out = np.zeros((len(ws), 6), dtype=np.int8)
    for i, w in enumerate(ws):
        g = B.TOK.findall(w)
        out[i, 0] = g[0] in ("k", "t", "p", "f") or w.startswith(("cth", "ckh", "cph", "cfh")); out[i, 1] = g[0] == "q"; out[i, 2] = g[0] in ("ch", "sh")
        out[i, 3] = g[-1] == "y"; out[i, 4] = g[-1] == "n"; out[i, 5] = g[-1] in ("l", "r")
    return out


def letter_labeler(shares):
    def f(ws):
        n = len(ws); cands = []
        for kind, ix in (("first", 0), ("last", -1)):
            cnt = {}
            for w in ws: cnt[w[ix]] = cnt.get(w[ix], 0) + 1
            cands += [(kind, ch, c / n) for ch, c in sorted(cnt.items())]
        used, out = set(), np.zeros((n, 6), dtype=np.int8)
        for k, tgt in enumerate(shares):
            best = min((c for c in cands if (c[0], c[1]) not in used), key=lambda c: (abs(c[2] - tgt), c[0], c[1])); used.add((best[0], best[1]))
            ix = 0 if best[0] == "first" else -1; out[:, k] = [w[ix] == best[1] for w in ws]
        return out
    return f


class Cell:
    """Interior tokens (words 3 to n-2 of lines with 7+ words), grouped by line and page, with six class labels."""
    def __init__(self, pages, labeler=ms_labels):
        ws, lid, pid, nl, lpage, P, L = [], [], [], [], [], 0, 0
        for lines in pages:
            use = [l for l in lines if len(l) >= MINLINE]
            if not use: continue
            for l in use:
                inner = l[2:-2]; ws += inner; lid += [L] * len(inner); pid += [P] * len(inner); nl.append(len(inner)); lpage.append(P); L += 1
            P += 1
        self.ws, self.P, self.L, self.n = ws, P, L, len(ws)
        self.nl, self.lpage, self.pid = np.array(nl), np.array(lpage), np.array(pid)
        self.tstart = np.concatenate([[0], np.cumsum(self.nl)[:-1]]); self.lstart = np.concatenate([[0], np.flatnonzero(np.diff(self.lpage)) + 1]); self.lend = np.concatenate([self.lstart[1:], [L]])
        self.lab = labeler(ws); self.cl = np.add.reduceat(self.lab, self.tstart, axis=0).astype(float)
        self.Np = np.add.reduceat(self.nl, self.lstart).astype(float); self.Kp = np.add.reduceat(self.cl, self.lstart, axis=0)
        pi = self.Kp / self.Np[:, None]; self.mu = self.nl[:, None] * pi[self.lpage]; N = self.Np[self.lpage][:, None]
        self.Ep = np.add.reduceat(self.nl[:, None] * pi[self.lpage] * (1 - pi[self.lpage]) * (N - self.nl[:, None]) / (N - 1), self.lstart, axis=0)
        self.E = self.Ep.sum(0); self.share = self.Kp.sum(0) / self.n; self.Vp = self.vp(self.cl); self.R = self.Vp.sum(0) / np.where(self.E > 0, self.E, np.nan)

    def vp(self, c): return np.add.reduceat((c - self.mu) ** 2, self.lstart, axis=0)

    def nulls(self, rng, D, chunk=50):
        out = []
        for a in range(0, D, chunk):
            c = min(chunk, D - a); idx = np.argsort(self.pid[None, :] + rng.random((c, self.n)), axis=1)
            cs = np.add.reduceat(self.lab[idx], self.tstart, axis=1)
            out.append(((cs - self.mu[None]) ** 2).sum(1))
        return np.concatenate(out)


def deal_page(rng, n, K, kind, s):
    N = int(n.sum()); K = int(K)
    if kind == "quota":
        Ke = int(round(s * K)); raw = Ke * n / N; q = np.floor(raw).astype(int); r = Ke - int(q.sum())
        if r > 0: q[np.argsort(-(raw - q), kind="stable")[:r]] += 1
        q = np.minimum(q, n); return q + rng.multivariate_hypergeometric(n - q, K - int(q.sum()))
    if kind in ("hot", "contig"):
        if kind == "hot":
            hot = rng.random(len(n)) < .5
            if not hot.any(): hot[rng.integers(len(n))] = True
        else:
            hot = np.zeros(len(n), bool); m = max(1, len(n) // 3); hot[(rng.integers(len(n)) + np.arange(m)) % len(n)] = True
        cap = n * hot; Kh = min(int(round(s * K)), int(cap.sum())); ch = rng.multivariate_hypergeometric(cap, Kh) if Kh else np.zeros(len(n), int)
        return ch + rng.multivariate_hypergeometric(n - ch, K - Kh)
    return rng.multivariate_hypergeometric(n, K)


def deal(c, rng, k, kind, s):
    out = np.zeros(c.L)
    for p in range(c.P):
        a, b = c.lstart[p], c.lend[p]; out[a:b] = deal_page(rng, c.nl[a:b], c.Kp[p, k], kind, s)
    return out


def calls(c, V, Vp, nullV, cnt):
    R = V / c.E; plo = (1 + (nullV <= V[None]).sum(0)) / (1 + len(nullV)); phi = (1 + (nullV >= V[None]).sum(0)) / (1 + len(nullV))
    Rb = (cnt @ Vp) / (cnt @ c.Ep); lo, hi = np.quantile(Rb, .025, axis=0), np.quantile(Rb, .975, axis=0)
    quota = (R <= QB) & (plo <= PS); clu = (R >= CB) & (phi <= PS); even = ~quota & ~clu & (lo > QB)
    call = np.where(quota, "quota", np.where(clu, "clustered", np.where(even, "even", "undecided"))); call[~(c.E > 0)] = "absent"
    return dict(R=R, plo=plo, phi=phi, lo=lo, hi=hi, call=call)


def boot_counts(rng, P, Bn): return rng.multinomial(P, np.full(P, 1 / P), size=Bn).astype(float)


def analyze(c, label, D, Bn):
    rng = nrng(label); nullV = c.nulls(rng, D); cnt = boot_counts(rng, c.P, Bn); r = calls(c, c.Vp.sum(0), c.Vp, nullV, cnt)
    r["nullV"], r["cnt"] = nullV, cnt
    r["pool_R"] = float(c.Vp.sum() / c.E.sum()); r["pool_p"] = (1 + int((nullV.sum(1) <= c.Vp.sum()).sum())) / (1 + D)
    return r


def copy_calls(c, rng, k, kind, s, base):
    cl = c.cl.copy(); cl[:, k] = deal(c, rng, k, kind, s); Vp = c.vp(cl)
    r = calls(c, Vp.sum(0), Vp, base["nullV"], base["cnt"]); return {x: (r[x][k] if x == "call" else float(r[x][k])) for x in r}


def calibrate(c, k, kind, target, label, lo=0., hi=1.):
    def f(s):
        vals = []
        for j in range(CAL_COPIES):
            cl = deal(c, nrng(f"{label}:cal{j}"), k, kind, s)
            vals.append(float(c.vp(np.where(np.arange(6) == k, cl[:, None], c.cl))[:, k].sum() / c.E[k]))
        return float(np.mean(vals))
    for _ in range(CAL_ITERS):
        mid = (lo + hi) / 2
        if (f(mid) > target) == (kind == "quota"): lo = mid
        else: hi = mid
    return (lo + hi) / 2, f((lo + hi) / 2)


def cells(P): return {f"{r}-{L}": (Cell(P[r][0][L]), L) for r in READINGS for L in ("A", "B")}


def gate_rows(name, c, L, copies, tq, tw, tc):
    base = analyze(c, f"{name}:base", DRAWS if copies >= COPIES else 2000, GBOOT); rows = []
    for k, cn in enumerate(CLASSES):
        if not c.E[k] > 0: continue
        sq, rq = calibrate(c, k, "quota", tq, f"{name}:{cn}:q"); sw, rw = calibrate(c, k, "quota", tw, f"{name}:{cn}:w"); sc, rc = calibrate(c, k, "hot", tc, f"{name}:{cn}:h"); sg, rg = calibrate(c, k, "contig", tc, f"{name}:{cn}:g")
        cnt = {}
        for kind, kk, s in (("quota", "quota", sq), ("null", "quota", 0.), ("weak", "quota", sw), ("hot", "hot", sc), ("contig", "contig", sg)):
            rng = nrng(f"{name}:{cn}:{kind}"); res = [copy_calls(c, rng, k, kk, s, base)["call"] for _ in range(copies)]
            cnt[kind] = {x: res.count(x) for x in ("quota", "clustered", "even", "undecided")}
        sc_ = copies / 1000
        def row(g, n, bar, ok, bside=True): return [name, cn, g, n, copies, bar, ("pass" if ok else "FAIL") if (L == "B" or not bside) else ("pass" if ok else "info-FAIL")]
        rows += [row("quota plant called quota", cnt["quota"]["quota"], round(NEED * sc_), cnt["quota"]["quota"] >= NEED * sc_),
                 row("re-dealt copy called quota", cnt["null"]["quota"], round(FALSE_MAX * sc_), cnt["null"]["quota"] <= FALSE_MAX * sc_),
                 row("re-dealt copy called even", cnt["null"]["even"], round(EVEN_NEED * sc_), cnt["null"]["even"] >= EVEN_NEED * sc_),
                 row("weak plant called quota", cnt["weak"]["quota"], round(WEAK_MAX * sc_), cnt["weak"]["quota"] <= WEAK_MAX * sc_),
                 row("cluster plant called clustered", cnt["hot"]["clustered"], round(NEED * sc_), cnt["hot"]["clustered"] >= NEED * sc_),
                 row("contiguous-block plant called quota", cnt["contig"]["quota"], round(CONTIG_MAX * sc_), cnt["contig"]["quota"] <= CONTIG_MAX * sc_),
                 [name, cn, "calibrated R (quota, weak, cluster, contiguous)", f"{rq:.3f}/{rw:.3f}/{rc:.3f}/{rg:.3f}", copies, f"{tq}/{tw}/{tc}/{tc}", "info"]]
        print(name, cn, "R", f"{rq:.3f}/{rw:.3f}/{rc:.3f}/{rg:.3f}", {k2: v["quota"] for k2, v in cnt.items()}, "clu", cnt["hot"]["clustered"], "even", cnt["null"]["even"], flush=True)
    return rows


def cmd_reader(P, out):
    rows = [["cell", "lines_7plus", "interior_tokens", "pages"] + [f"share_{x}" for x in CLASSES]]
    for name, (c, L) in cells(P).items(): rows.append([name, c.L, c.n, c.P] + [f"{x:.3f}" for x in c.share])
    with (out / "reader.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(map(str, r)))


def cmd_gates(P, out, arg):
    name = list(cells(P))[int(arg)]; c, L = cells(P)[name]; rows = gate_rows(name, c, L, COPIES, TQ, TW, TC)
    with (out / f"gates_{name}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def cmd_dry(P, out, arg):
    idx, *t = arg.split(":"); tq, tw, tc = [float(x) if x else d for x, d in zip(t + [""] * 3, (TQ, TW, TC))]
    name = list(cells(P))[int(idx)]; c, L = cells(P)[name]; rows = gate_rows(name, c, L, 200, tq, tw, tc)
    for r in rows: print(",".join(map(str, r)))


def merge_gates(out):
    rows = [r for p in sorted(out.glob("gates_*.csv")) for r in csv.reader(open(p))]
    with (out / "gates.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["cell", "class", "gate", "count", "of", "bar", "result"]); w.writerows(rows)
    bad = [r for r in rows if r[-1] == "FAIL"]; print(len(rows), "gate rows,", len(bad), "B rows FAIL,", sum(r[-1] == "info-FAIL" for r in rows), "A rows info-FAIL"); [print(r) for r in bad]


def pagify(lines):
    flat = [(li, w) for li, l in enumerate(lines) for w in l]; pages = []
    for a in range(0, len(flat), PAGE):
        blk, cur, last = [], [], None
        for li, w in flat[a:a + PAGE]:
            if li != last and cur: blk.append(cur); cur = []
            cur.append(w); last = li
        blk.append(cur); pages.append(blk)
    return pages


def wrap(ws, lens, rng):
    lines, i = [], 0
    while i < len(ws):
        n = lens[rng.randrange(len(lens))]; lines.append(ws[i:i + n]); i += n
    return lines


def cmd_controls(P, dl, out, arg):
    k, n = map(int, arg.split("/")); items = sorted(B.stretch_list(dl), key=lambda t: (t[0], t[1], t[2])); rows = []
    zl = {L: [len(l) for pg in P["ZL3b"][0][L] for l in pg] for L in ("A", "B")}
    for j, (lang, size, i, ws, st) in enumerate(items):
        if j % n != k: continue
        lab = f"{lang}-{size}-{i}"; lines = wrap(ws, zl[size], prand(f"wrap:{lab}")); c = Cell(pagify(lines), letter_labeler(SHARE_A if size == "A" else SHARE_B))
        r = analyze(c, f"ctl:{lab}", CTRL_D, GBOOT); rng = nrng(f"red:{lab}")
        for kk, cn in enumerate(CLASSES):
            red = sum(copy_calls(c, rng, kk, "quota", 0., r)["call"] == "quota" for _ in range(NRED))
            rows.append([lang, size, i, cn, f"{c.share[kk]:.3f}", f"{r['R'][kk]:.4f}", f"{r['plo'][kk]:.4f}", f"{r['phi'][kk]:.4f}", f"{r['lo'][kk]:.4f}", r["call"][kk], red])
        print(lab, flush=True)
    with (out / f"controls_part{k}of{n}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def merge_controls(out):
    rows = [r for p in sorted(out.glob("controls_part*of*.csv")) for r in csv.reader(open(p))]
    with (out / "controls_stretches.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["lang", "size", "stretch", "class", "share", "R", "p_low", "p_high", "R_lo", "call", "redealt_quota_of_10"]); w.writerows(rows)
    ck = []
    for cn in CLASSES:
        rr = [r for r in rows if r[3] == cn]; nq = sum(r[9] == "quota" for r in rr); fq = sum(int(r[10]) for r in rr)
        ck += [[f"natural-called-quota-{cn}", len(rr), nq, C_NAT, "pass" if nq <= C_NAT else "FAIL"], [f"redealt-called-quota-{cn}", len(rr) * NRED, fq, C_RED, "pass" if fq <= C_RED else "FAIL"]]
    with (out / "controls.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["control", "units", "calls", "bar", "result"]); w.writerows(ck)
    for r in ck: print(",".join(map(str, r)))


def cmd_det(out, args):
    import filecmp
    rows = [["file", "identical"]] + [[nm, filecmp.cmp(out / nm, Path(args[0]) / nm, shallow=False)] for nm in args[1:]]
    with (out / "determinism.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(r)


def score_rows(name, c, r):
    rows = [[name, cn, c.L, f"{c.share[k]:.3f}", f"{r['R'][k]:.4f}", f"{r['plo'][k]:.5f}", f"{r['phi'][k]:.5f}", f"{r['lo'][k]:.4f}", f"{r['hi'][k]:.4f}", r["call"][k]] for k, cn in enumerate(CLASSES)]
    rows.append([name, "pooled", c.L, "", f"{r['pool_R']:.4f}", f"{r['pool_p']:.5f}", "", "", "", "beside"]); return rows


def cmd_score(P, out, dl):
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest(): sys.exit("plan changed")
    for need in ("gates.csv", "controls.csv", "determinism.csv"):
        if not (out / need).exists(): sys.exit(f"missing {need}")
    bad = [r for r in csv.DictReader(open(out / "gates.csv")) if r["result"] == "FAIL"] + [r for r in csv.DictReader(open(out / "controls.csv")) if r["result"] != "pass"] + [r for r in csv.DictReader(open(out / "determinism.csv")) if r["identical"] != "True"]
    failed = bool(bad)
    rows = [["cell", "class", "lines_7plus", "share", "R", "p_low", "p_high", "R_lo", "R_hi", "call"]]; calls_ = {}
    for name, (c, L) in cells(P).items():
        r = analyze(c, f"score:{name}", DRAWS, BOOT); calls_[name] = list(r["call"]); rows += score_rows(name, c, r)
        for x in score_rows(name, c, r)[:6]: print(",".join(map(str, x)), flush=True)
    with (out / "scores.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    qb = [sum(calls_[f"{rd}-B"][k] == "quota" for rd in READINGS) == 2 for k in range(6)]
    eb = [all(calls_[f"{rd}-B"][k] in ("even", "clustered") for rd in READINGS) for k in range(6)]
    v = "supported" if sum(qb) >= 3 else ("refuted" if sum(eb) >= 5 else "undecided")
    if failed: v = f"control-failed (B reading, descriptive and outside the verdict: {v})"
    print("verdict", v, "quota classes", [CLASSES[k] for k in range(6) if qb[k]], "even/clustered classes", [CLASSES[k] for k in range(6) if eb[k]])
    (out / "verdict.txt").write_text(f"{v}\nquota in both B readings: {[CLASSES[k] for k in range(6) if qb[k]]}\neven or clustered in both: {[CLASSES[k] for k in range(6) if eb[k]]}\n{calls_}\n")


def parse_flags(text):
    lang, pages, cur = {}, {"A": {}, "B": {}}, None
    for raw in text.split("\n"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h: lang[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("L"); continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m or not m[4].startswith("P") or lang.get(m[1]) not in ("A", "B"): continue
        t = re.sub(r"<[-~]>", ".", m[5]); t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t); t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        ws = [x for x in t.split(".") if x and re.fullmatch(r"[a-z]+", x)]
        if ws: pages[lang[m[1]]].setdefault(m[1], []).append((ws, m[3] == "@"))
    return {k: [v[p] for p in sorted(v)] for k, v in pages.items()}


def cmd_beside(P, out, repo, dl, mode=None):
    rows = [["part", "text", "class", "lines_7plus", "R", "p_low", "p_high", "R_lo", "call"]]
    def put(part, nm, c, r):
        for k, cn in enumerate(CLASSES): rows.append([part, nm, cn, c.L, f"{r['R'][k]:.4f}", f"{r['plo'][k]:.5f}", f"{r['phi'][k]:.5f}", f"{r['lo'][k]:.4f}", r["call"][k]])
        rows.append([part, nm, "pooled", c.L, f"{r['pool_R']:.4f}", f"{r['pool_p']:.5f}", "", "", ""]); print(part, nm, flush=True)
    for nm, lines in [(f"timm-{k:02d}", [l for l in t if l]) for k, t in enumerate(B.timm())] + [("naibbe", [l for l in B.naibbe(repo) if l])]:
        c = Cell(pagify(lines)); put("generated", nm, c, analyze(c, f"beside:{nm}", CTRL_D, GBOOT))
    txt = (Path(dl) / "verse/dante.txt").read_text(errors="ignore").split("\n"); lines = [re.findall(r"[a-zà-ÿ]+", l.lower()) for l in txt[400:19000] if l.strip()]
    c = Cell(pagify([l for l in lines if l]), letter_labeler(SHARE_B)); put("verse", "dante", c, analyze(c, "beside:dante", CTRL_D, GBOOT))
    if mode == "ctl":
        with (out / "beside_ctl.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
        return
    dat = Path(repo) / "voynich_20261028/data"
    for rd in READINGS:
        fl = parse_flags((dat / f"{rd}-n.txt").read_text(encoding="utf-8"))
        for L in ("A", "B"):
            assert [[w for w, _ in pg] for pg in fl[L]] == P[rd][0][L]
            sub = [[w for w, f in pg if not f] for pg in fl[L]]; c = Cell(sub); put("manuscript", f"{rd}-{L} paragraph-first lines removed", c, analyze(c, f"beside:{rd}-{L}:nofirst", DRAWS, BOOT))
    with (out / "beside.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def main():
    repo, dl, out, step = sys.argv[1:5]; arg = sys.argv[5] if len(sys.argv) > 5 else None; out = Path(out); out.mkdir(parents=True, exist_ok=True)
    if step == "merge":
        if list(out.glob("gates_*.csv")): merge_gates(out)
        if list(out.glob("controls_part*of*.csv")): merge_controls(out)
        return
    if step == "det": return cmd_det(out, sys.argv[5:])
    P = T.load(repo)
    if step == "controls": return cmd_controls(P, dl, out, arg)
    {"reader": lambda: cmd_reader(P, out), "dry": lambda: cmd_dry(P, out, arg), "gates": lambda: cmd_gates(P, out, arg), "score": lambda: cmd_score(P, out, dl), "beside": lambda: cmd_beside(P, out, repo, dl, arg)}[step]()


if __name__ == "__main__": main()
