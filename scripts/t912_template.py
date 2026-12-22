"""T912: do common word types have a preferred place inside the line? Plan: results/t912/plan.md.
Usage: t912_template.py REPO DL OUTDIR STEP [arg]
STEP: reader | dry | gates k | controls k/n | merge | det DIR NAME.. | score | beside
reader, dry, gates and controls never compute Q on a manuscript line order. score refuses unless plan.sha256 matches
plan.md, the gate, control and determinism files exist, and every gate and control passed."""
import csv, gzip, hashlib, math, random, re, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t865_alternation as T
B = T.B

SEED = 912
READINGS = T.READINGS
PS, DBAR, MINN, MINLINE = .0025, .03, 40, 7
DRAWS, BOOT, CTRL_D, GBOOT = 10000, 10000, 2000, 1000
COPIES, CAL_COPIES, CAL_ITERS = 1000, 8, 16
SRC_D = {"A": .10, "B": .06}
WEAK_D = .02
LEN_D = {"A": .07, "B": .05}
NEED, WEAK_MAX, FALSE_MAX, FREE_NEED = 900, 200, 30, 700
C_NAT, C_FALSE, NSCR = 9, 30, 10
PAGE = 400


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


class Cell:
    """Interior tokens (words 3 to n-2 of lines with 7+ words) with place u in 0..1, the lines' page, glyph count and K-type index."""
    def __init__(self, pages, generic=False, minn=MINN):
        ws, lid, pid, u = [], [], [], []; L = 0
        for pi, lines in enumerate(pages):
            for l in lines:
                if len(l) < MINLINE: continue
                inner = l[2:-2]; m = len(inner)
                for j, w in enumerate(inner): ws.append(w); lid.append(L); pid.append(pi); u.append(j / (m - 1))
                L += 1
        self.P = len(pages); self.n = len(ws); self.L = L
        self.lid, self.pid, self.u = np.array(lid), np.array(pid), np.array(u)
        cnt = {}
        for w in ws: cnt[w] = cnt.get(w, 0) + 1
        self.K = sorted([w for w, c in cnt.items() if c >= minn], key=lambda w: (-cnt[w], w)); self.nK = len(self.K)
        kid = {w: i + 1 for i, w in enumerate(self.K)}
        self.kt0 = np.array([kid.get(w, 0) for w in ws]); self.ws = ws
        self.gl0 = np.array([len(w) if generic else B.glyphs(w) for w in ws])
        self.Nt = np.bincount(self.kt0, minlength=self.nK + 1)[1:].astype(float)
        self.den = 12 * self.Nt.sum()
        kp = self.pid * (self.nK + 1) + self.kt0
        self.Np = np.bincount(kp, minlength=self.P * (self.nK + 1)).reshape(self.P, -1)[:, 1:].astype(float)
        self.Vp = self.base_var_pages()
        self.E0b = 12 * float((self.Vp.sum(0)[self.Nt > 0] / self.Nt[self.Nt > 0]).sum()) if self.nK else 0.
        self.line_lens = None

    def group_var(self, hid, kt, u, want_pages=False):
        """Per K type: sum over groups of c (m - c) / (m - 1) * pv, and the mean term sum of c (mean u - .5)."""
        inv = np.unique(hid, return_inverse=True)[1]; G = int(inv.max()) + 1 if len(inv) else 0; K1 = self.nK + 1
        m = np.bincount(inv, minlength=G).astype(float); su = np.bincount(inv, weights=u, minlength=G); su2 = np.bincount(inv, weights=u * u, minlength=G)
        pv = su2 / m - (su / m) ** 2; mu = su / m
        c = np.bincount(inv * K1 + kt, minlength=G * K1).reshape(G, K1)[:, 1:].astype(float)
        f = np.where(m > 1, pv / np.maximum(m - 1, 1), 0.)[:, None]
        V = c * (m[:, None] - c) * f; M = c * (mu - .5)[:, None]
        if want_pages:
            pg = np.zeros(G, dtype=int); pg[inv] = self.pid
            Vp = np.zeros((self.P, self.nK)); np.add.at(Vp, pg, V); return Vp
        return V.sum(0), M.sum(0)

    def base_var_pages(self):
        if not self.nK: return np.zeros((self.P, 0))
        return self.group_var(self.lid, self.kt0, self.u, True)

    def e0(self, kt, gl, held):
        if not self.nK: return 0.
        hid = self.lid * 64 + np.minimum(gl, 63) if held else self.lid
        V, M = self.group_var(hid, kt, self.u)
        ok = self.Nt > 0
        return 12 * float(((M[ok] ** 2 + V[ok]) / self.Nt[ok]).sum())

    def dsum(self, kt):
        w = self.u - .5
        return np.bincount(kt, weights=w, minlength=self.nK + 1)[1:]

    def Q(self, kt):
        ok = self.Nt > 0
        D = self.dsum(kt); return 12 * float((D[ok] ** 2 / self.Nt[ok]).sum())

    def dval(self, Q, E0): return math.sqrt(max(0., (Q - E0) / self.den)) if self.den else 0.

    def nulls(self, rng, D, held, chunk=100):
        """Q under permutations of interior words inside each line (held: inside each line among equal glyph counts)."""
        if not self.nK: return np.zeros(D)
        if held: hid = self.lid * 64 + np.minimum(self.gl0, 63); idx = np.argsort(hid, kind="stable")
        else: hid = self.lid; idx = np.arange(self.n)
        hs = hid[idx].astype(float); ks = self.kt0[idx]; ws = (self.u - .5)[idx]; K1 = self.nK + 1; out = []
        ok = self.Nt > 0
        for a in range(0, D, chunk):
            c = min(chunk, D - a); key = hs[None, :] + rng.random((c, self.n)); order = np.argsort(key, axis=1)
            kt = ks[order]; flat = (np.arange(c)[:, None] * K1 + kt).ravel()
            Dm = np.bincount(flat, weights=np.broadcast_to(ws, (c, self.n)).ravel(), minlength=c * K1).reshape(c, K1)[:, 1:]
            out.append(12 * (Dm[:, ok] ** 2 / self.Nt[ok]).sum(1))
        return np.concatenate(out)

    def boot(self, rng, kt, Bn, chunk=1000):
        """Page bootstrap of d with each page's own squared term dropped, so duplicated pages add no bias."""
        if not self.nK: return np.zeros(Bn)
        w = self.u - .5; K1 = self.nK + 1
        Dp = np.bincount(self.pid * K1 + kt, weights=w, minlength=self.P * K1).reshape(self.P, -1)[:, 1:]
        out = []
        for a in range(0, Bn, chunk):
            c = min(chunk, Bn - a); cnt = rng.multinomial(self.P, np.full(self.P, 1 / self.P), size=c).astype(float)
            Db, Nb = cnt @ Dp, cnt @ self.Np; ok = Nb > 0; sq = (cnt * cnt) @ (Dp * Dp)
            q = 12 * np.where(ok, (Db ** 2 - sq) / np.where(ok, Nb, 1), 0).sum(1)
            den = 12 * Nb.sum(1); out.append(np.sqrt(np.maximum(0, q / np.maximum(den, 1))))
        return np.concatenate(out)

    def state(self, src):
        return self.kt0[src], self.gl0[src]


def pvals(Q, null): return (1 + int((null >= Q).sum())) / (1 + len(null))


def call_cell(c, src, nb, nh, e0h_cell, bt=None, rng=None, Bn=GBOOT, full=True):
    """Calls for one arrangement src (token index in each slot). nb, nh are the sorted-free null Q draws of the cell."""
    kt, gl = c.state(src); Q = c.Q(kt)
    db = c.dval(Q, c.E0b); e0h = c.e0(kt, gl, True); dh = c.dval(Q, e0h)
    pb = pvals(Q, nb); ph = pvals(Q - e0h + e0h_cell, nh)
    base = pb <= PS and db >= DBAR; held = ph <= PS and dh >= DBAR
    r = dict(Q=Q, db=db, dh=dh, pb=pb, ph=ph, base=base, held=held, template=base and held, free=False, hi=float("nan"))
    if full and not r["template"] and bt is not None:
        hi = float(np.quantile(c.boot(rng, kt, Bn), .975)); r["hi"] = hi; r["free"] = hi < DBAR
    return r


def scramble_src(c, rng):
    return np.lexsort((rng.random(c.n), c.lid))


def source_src(c, a, r, pref):
    key = r + a * pref[c.kt0]; return np.lexsort((key, c.lid))


def length_src(c, b, r):
    key = r - b * c.gl0; return np.lexsort((key, c.lid))


def prefs(c):
    p = np.zeros(c.nK + 1); p[1:] = np.where(np.arange(c.nK) % 2 == 0, 1., -1.); return p


def calibrate(c, make, target, label, lo=0., hi=4.):
    rs = [nrng(f"{label}:cal{k}").random(c.n) for k in range(CAL_COPIES)]
    def f(a): return float(np.mean([c.dval(c.Q(c.kt0[make(a, r)]), c.E0b) for r in rs]))
    for _ in range(CAL_ITERS):
        mid = (lo + hi) / 2
        if f(mid) < target: lo = mid
        else: hi = mid
    return (lo + hi) / 2, f((lo + hi) / 2)


def cell_nulls(c, name):
    rng = nrng(f"null:{name}"); nb = c.nulls(rng, DRAWS, False); nh = c.nulls(rng, DRAWS, True); return nb, nh, c.e0(c.kt0, c.gl0, True)


def cells(P): return {f"{r}-{L}": (Cell(P[r][0][L]), L) for r in READINGS for L in ("A", "B")}


def cmd_reader(P, out):
    rows = [["cell", "lines", "lines_7plus", "interior_tokens", "K_types", "K_tokens", "E0_base", "E0_held_layout", "pages"]]
    for name, (c, L) in cells(P).items():
        pg = P[name.split("-")[0]][0][L]
        rows.append([name, sum(len(p) for p in pg), c.L, c.n, c.nK, int(c.Nt.sum()), f"{c.E0b:.2f}", f"{c.e0(c.kt0, c.gl0, True):.2f}", c.P])
    with (out / "reader.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(map(str, r)))


def gate_rows(name, c, L, nb, nh, e0h_cell, copies, tgt_s=None, tgt_l=None):
    rows = []; pref = prefs(c)
    tgt_s = tgt_s or SRC_D[L]; tgt_l = tgt_l or LEN_D[L]
    a_s, ds = calibrate(c, lambda a, r: source_src(c, a, r, pref), tgt_s, f"{name}:src"); a_w, dw = calibrate(c, lambda a, r: source_src(c, a, r, pref), WEAK_D, f"{name}:weak")
    b_l, dl = calibrate(c, lambda b, r: length_src(c, b, r), tgt_l, f"{name}:len", 0., 1.)
    print(name, "calibrated: source a", round(a_s, 4), "d", round(ds, 4), "weak a", round(a_w, 4), "d", round(dw, 4), "length b", round(b_l, 4), "d", round(dl, 4), flush=True)
    kinds = {"source": lambda r: source_src(c, a_s, r, pref), "weak": lambda r: source_src(c, a_w, r, pref), "length": lambda r: length_src(c, b_l, r), "null": lambda r: np.lexsort((r, c.lid))}
    for kind, mk in kinds.items():
        rng = nrng(f"{name}:{kind}"); tb = th = tt = fr = 0; dbs = []
        for k in range(copies):
            r = call_cell(c, mk(rng.random(c.n)), nb, nh, e0h_cell, True if kind == "null" else None, rng, GBOOT, kind == "null")
            tb += r["base"]; th += r["held"]; tt += r["template"]; fr += r["free"]; dbs.append(r["db"])
        rows.append((kind, tb, th, tt, fr, float(np.mean(dbs))))
        print(name, kind, "base", tb, "held", th, "template", tt, "free", fr, "mean_db", round(float(np.mean(dbs)), 4), flush=True)
    res = []
    d = {k: v for k, *v in [(r[0], *r[1:]) for r in rows]}
    res.append([name, "source plant called template (both nulls)", d["source"][2], copies, NEED, "pass" if d["source"][2] >= NEED else "FAIL"])
    res.append([name, "null plant called template", d["null"][2], copies, FALSE_MAX, "pass" if d["null"][2] <= FALSE_MAX else "FAIL"])
    res.append([name, "weak plant (d .02) called template", d["weak"][2], copies, WEAK_MAX, "pass" if d["weak"][2] <= WEAK_MAX else "FAIL"])
    res.append([name, "length-gradient plant fires the plain null", d["length"][0], copies, NEED, "pass" if d["length"][0] >= NEED else "FAIL"])
    res.append([name, "length-gradient plant called template (length-held)", d["length"][2], copies, FALSE_MAX, "pass" if d["length"][2] <= FALSE_MAX else "FAIL"])
    fr = d["null"][3]
    res.append([name, "null plant called free", fr, copies, FREE_NEED, ("pass" if fr >= FREE_NEED else "FAIL") if L == "B" else "info"])
    res.append([name, "calibrated d (source, weak, length)", f"{ds:.4f}/{dw:.4f}/{dl:.4f}", copies, f"{tgt_s}/{WEAK_D}/{tgt_l}", "info"])
    return res


def cmd_gates(P, out, arg):
    names = list(cells(P)); name = names[int(arg)]; c, L = cells(P)[name]
    nb, nh, e0h = cell_nulls(c, name)
    rows = gate_rows(name, c, L, nb, nh, e0h, COPIES)
    with (out / f"gates_{name}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(map(str, r)))


def cmd_dry(P, out, arg):
    idx, ts, tl = (arg.split(":") + [None, None])[:3]; names = list(cells(P)); name = names[int(idx)]; c, L = cells(P)[name]
    global DRAWS; DRAWS = 2000
    nb, nh, e0h = cell_nulls(c, name)
    print("null sd base", round(float(nb.std()), 2), "mean", round(float(nb.mean()), 2), "E0b", round(c.E0b, 2), "held mean", round(float(nh.mean()), 2), "E0h", round(e0h, 2))
    rows = gate_rows(name, c, L, nb, nh, e0h, 200, float(ts) if ts else None, float(tl) if tl else None)
    for r in rows: print(",".join(map(str, r)))


def merge_gates(out):
    rows = [r for p in sorted(out.glob("gates_*.csv")) for r in csv.reader(open(p))]
    with (out / "gates.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["cell", "gate", "count", "of", "bar", "result"]); w.writerows(rows)
    bad = [r for r in rows if r[-1] not in ("pass", "info")]; print(len(rows), "gate rows,", len(bad), "not pass"); [print(r) for r in bad]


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


def analyze(c, label, D, Bn, rng=None):
    rng = rng or nrng(label); nb = c.nulls(rng, D, False); nh = c.nulls(rng, D, True); e0h = c.e0(c.kt0, c.gl0, True)
    src = np.arange(c.n); r = call_cell(c, src, nb, nh, e0h, True, rng, Bn, True); r["sdb"] = float(nb.std()); r["nb"], r["nh"], r["e0h"] = nb, nh, e0h
    return r


def cmd_controls(P, dl, out, arg):
    k, n = map(int, arg.split("/")); items = sorted(B.stretch_list(dl), key=lambda t: (t[0], t[1], t[2])); rows = []
    zl = {L: [len(l) for pg in P["ZL3b"][0][L] for l in pg] for L in ("A", "B")}
    for j, (lang, size, i, ws, st) in enumerate(items):
        if j % n != k: continue
        lab = f"{lang}-{size}-{i}"; rng = nrng(f"ctl:{lab}"); lines = wrap(ws, zl[size], prand(f"wrap:{lab}"))
        c = Cell(pagify(lines), generic=True); r = analyze(c, f"ctl:{lab}", CTRL_D, GBOOT, rng); fs = 0
        for s in range(NSCR):
            q = call_cell(c, scramble_src(c, rng), r["nb"], r["nh"], r["e0h"], None, rng, GBOOT, False); fs += q["template"]
        call = "template" if r["template"] else ("free" if r["free"] else "undecided")
        rows.append([lang, size, i, c.nK, f"{r['db']:.4f}", f"{r['dh']:.4f}", f"{r['pb']:.4f}", f"{r['ph']:.4f}", call, fs]); print(",".join(map(str, rows[-1])), flush=True)
    with (out / f"controls_part{k}of{n}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def merge_controls(out):
    rows = [r for p in sorted(out.glob("controls_part*of*.csv")) for r in csv.reader(open(p))]
    with (out / "controls_stretches.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["lang", "size", "stretch", "K_types", "d_base", "d_held", "p_base", "p_held", "call", "scr_false_template"]); w.writerows(rows)
    nt = sum(r[8] == "template" for r in rows); fs = sum(int(r[9]) for r in rows)
    ck = [["natural-called-template", len(rows), nt, C_NAT, "pass" if nt <= C_NAT else "FAIL"], ["shuffled-false-template", len(rows) * NSCR, fs, C_FALSE, "pass" if fs <= C_FALSE else "FAIL"],
          ["natural-median-d-base", len(rows), f"{float(np.median([float(r[4]) for r in rows])):.4f}", DBAR, "info"]]
    with (out / "controls.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["control", "units", "calls", "bar", "result"]); w.writerows(ck)
    for r in ck: print(",".join(map(str, r)))


def cmd_det(out, args):
    import filecmp
    rows = [["file", "identical"]]
    for nm in args[1:]: rows.append([nm, filecmp.cmp(out / nm, Path(args[0]) / nm, shallow=False)])
    with (out / "determinism.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(r)


def cell_rows(c, name, L, r):
    return [name, c.L, c.n, c.nK, f"{r['Q']:.2f}", f"{c.E0b:.2f}", f"{r['e0h']:.2f}", f"{r['db']:.4f}", f"{r['dh']:.4f}", f"{r['pb']:.4f}", f"{r['ph']:.4f}", f"{r['hi']:.4f}"]


def cmd_score(P, out, dl):
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest(): sys.exit("plan changed")
    for need in ("gates.csv", "controls.csv", "determinism.csv"):
        if not (out / need).exists(): sys.exit(f"missing {need}")
    gr = list(csv.DictReader(open(out / "gates.csv")))
    failA = sorted({r["cell"] for r in gr if r["result"] not in ("pass", "info") and r["cell"].endswith("-A")})
    bad = [r for r in gr if r["result"] not in ("pass", "info") and not r["cell"].endswith("-A")] + [r for r in csv.DictReader(open(out / "controls.csv")) if r["result"] not in ("pass", "info")] + [r for r in csv.DictReader(open(out / "determinism.csv")) if r["identical"] != "True"]
    if bad: sys.exit(f"gates or controls failed, no manuscript Q computed: {bad}")
    print("A cells with a failed gate (control-failed, not scored):", failA)
    rows = [["cell", "lines_7plus", "interior_tokens", "K_types", "Q", "E0_base", "E0_held", "d_base", "d_held", "p_base", "p_held", "boot_hi_d_base", "descriptive_call"]]; calls = {}; per = []
    for name, (c, L) in cells(P).items():
        if name in failA: calls[name] = "control-failed"; rows.append([name] + [""] * 11 + ["control-failed"]); continue
        r = analyze(c, f"score:{name}", DRAWS, BOOT); call = "template" if r["template"] else ("free" if r["free"] else "undecided"); calls[name] = call
        rows.append(cell_rows(c, name, L, r) + [call])
        Dm = c.dsum(c.kt0)
        for t in range(c.nK):
            m = .5 + Dm[t] / c.Nt[t]; z = Dm[t] / math.sqrt(max(1e-12, c.Vp.sum(0)[t])); per.append([name, c.K[t], int(c.Nt[t]), f"{m:.4f}", f"{z:.2f}"])
        print(",".join(map(str, rows[-1])), flush=True)
    with (out / "scores.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    with (out / "types.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["cell", "type", "interior_tokens", "mean_place", "z_base"]); w.writerows(per)
    b = [calls["ZL3b-B"], calls["IT2a-B"]]
    desc = "supported" if all(x == "template" for x in b) else ("refuted" if all(x == "free" for x in b) else "undecided")
    v = "control-failed" if failA else desc
    print("verdict", v, "(B descriptive reading, outside the verdict:", desc + ")" if failA else ")", calls)
    (out / "verdict.txt").write_text(f"{v}\nB reading, descriptive and outside the verdict when an A gate failed: {desc}\n{calls}\n")


def cmd_beside(P, out, repo, dl, mode=None):
    rows = [["part", "text", "lines_7plus", "K_types", "Q", "E0_base", "d_base", "d_held", "p_base", "p_held", "boot_hi_d_base", "call"]]
    def put(part, nm, c, r):
        call = "template" if r["template"] else ("free" if r["free"] else "undecided")
        rows.append([part, nm, c.L, c.nK, f"{r['Q']:.2f}", f"{c.E0b:.2f}", f"{r['db']:.4f}", f"{r['dh']:.4f}", f"{r['pb']:.4f}", f"{r['ph']:.4f}", f"{r['hi']:.4f}", call]); print(",".join(map(str, rows[-1])), flush=True)
    for nm, lines in [(f"timm-{k:02d}", [l for l in t if l]) for k, t in enumerate(B.timm())] + [("naibbe", [l for l in B.naibbe(repo) if l])]:
        c = Cell(pagify(lines)); put("generated", nm, c, analyze(c, f"beside:{nm}", CTRL_D, GBOOT))
    txt = (Path(dl) / "verse/dante.txt").read_text(errors="ignore").split("\n"); lines = [re.findall(r"[a-zà-ÿ]+", l.lower()) for l in txt[400:19000] if l.strip()]
    c = Cell(pagify([l for l in lines if l]), generic=True); put("verse", "dante", c, analyze(c, "beside:dante", CTRL_D, GBOOT))
    if mode == "ctl":
        with (out / "beside_ctl.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
        return
    for r in READINGS:
        for L in ("A", "B"):
            pg = P[r][0][L]
            for nm, sub in (("first lines", [[p[0]] for p in pg if p]), ("later lines", [p[1:] for p in pg])):
                c = Cell(sub, minn=15 if nm == "first lines" else MINN); put("manuscript", f"{r}-{L} {nm}", c, analyze(c, f"beside:{r}-{L}:{nm}", DRAWS, BOOT))
    with (out / "beside.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    rr = [["cell", "type", "interior_tokens", "per_line_interior", "per_line_word2", "per_line_word_n_1"]]
    for r in READINGS:
        for L in ("A", "B"):
            c = Cell(P[r][0][L]); lines = [l for pg in P[r][0][L] for l in pg if len(l) >= MINLINE]
            for t in c.K:
                it = sum(w == t for l in lines for w in l[2:-2]); i2 = sum(l[1] == t for l in lines); i1 = sum(l[-2] == t for l in lines)
                rr.append([f"{r}-{L}", t, it, f"{it / len(lines):.4f}", f"{i2 / len(lines):.4f}", f"{i1 / len(lines):.4f}"])
    with (out / "beside_edges.csv").open("w", newline="") as f: csv.writer(f).writerows(rr)


def main():
    repo, dl, out, step = sys.argv[1:5]; arg = sys.argv[5] if len(sys.argv) > 5 else None; out = Path(out); out.mkdir(parents=True, exist_ok=True)
    if step == "merge":
        if list(out.glob("gates_*.csv")): merge_gates(out)
        if list(out.glob("controls_part*of*.csv")): merge_controls(out)
        return
    if step == "det": return cmd_det(out, sys.argv[5:])
    if step == "controls":
        P = T.load(repo); return cmd_controls(P, dl, out, arg)
    P = T.load(repo)
    {"reader": lambda: cmd_reader(P, out), "dry": lambda: cmd_dry(P, out, arg), "gates": lambda: cmd_gates(P, out, arg), "score": lambda: cmd_score(P, out, dl), "beside": lambda: cmd_beside(P, out, repo, dl, arg)}[step]()


if __name__ == "__main__": main()
