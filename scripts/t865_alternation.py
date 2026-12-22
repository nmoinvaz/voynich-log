"""T865: do adjacent words in a Voynich line have negatively related type frequencies? Plan: results/t865/plan.md.
Usage: t865_alternation.py REPO DL OUTDIR STEP [arg]
STEP: reader | nullsd | gates [k] | controls [k/n] | merge | score
reader, nullsd, gates and controls never compute the observed delta. score refuses unless plan.sha256 matches plan.md,
the gate, control and determinism files exist, and every gate and control passed."""
import csv, hashlib, random, re, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t859_surprisal as B

SEED = 865
READINGS = ("IT2a", "ZL3b")
PS, ZPS = .0025, 2.8070337683438042
BAR = .05
DRAWS, BOOT, NULLSD_D, NULLSD_COPIES, NULLSD_BOOT = 10000, 10000, 2000, 20, 1000
PAGE = 400
REFB = -.05
CTRL_D, GATE_COPIES, REF_COPIES, GBOOT, CAL_COPIES = 2000, 1000, 200, 1000, 30
NSCR, NPLANT_STRETCH, PLANT_COPIES = 10, 10, 100
GATE_NEED, REF_NEED, FALSE_MAX, CNEED, CFALSE, CPLANT = 900, 160, 30, 152, 57, 900


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


def parse(text):
    lang, pages, cur, drop, splits = {}, {"A": {}, "B": {}}, None, 0, 0
    for raw in text.split("\n"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h: lang[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("L"); continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m or not m[4].startswith("P") or lang.get(m[1]) not in ("A", "B"): continue
        t = m[5]; splits += len(re.findall(r"<[-~]>", t)); t = re.sub(r"<[-~]>", ".", t)
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t); t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        raw_words = [x for x in t.split(".") if x]; ws = [x for x in raw_words if re.fullmatch(r"[a-z]+", x)]; drop += len(raw_words) - len(ws)
        if ws: pages[lang[m[1]]].setdefault(m[1], []).append(ws)
    return {k: [v[p] for p in sorted(v)] for k, v in pages.items()}, drop, splits


def load(repo):
    dat = Path(repo) / "voynich_20261028/data"
    return {r: parse((dat / f"{r}-n.txt").read_text(encoding="utf-8")) for r in READINGS}


class Cell:
    """Tokens in reading order with page, line and in-line position; z is the centered mid-rank of the token's type count."""
    def __init__(self, pages, zfn=None, first_only=False):
        ws, page, line, pos = [], [], [], []; lid = 0
        for pi, lines in enumerate(pages):
            for l in lines:
                for j, w in enumerate(l): ws.append(w); page.append(pi); line.append(lid); pos.append(j)
                lid += 1
        self.ws, self.page, self.line, self.pos = ws, np.array(page), np.array(line), np.array(pos)
        self.n, self.P = len(ws), len(pages)
        self.ok = np.nonzero((self.line[:-1] == self.line[1:]) & ((self.pos[:-1] == 0) if first_only else True))[0]
        self.set_z(zfn)

    def set_z(self, zfn=None):
        types = sorted(set(self.ws)); tid = {w: i for i, w in enumerate(types)}
        t = np.array([tid[w] for w in self.ws]); cnt = np.bincount(t).astype(float)
        self.types, self.count = len(types), cnt[t]
        if zfn is None: r = B.mid(self.count)
        else: r = zfn(self, t)
        self.z = r - r.mean(); self.s2 = float((self.z ** 2).mean())
        self.prep()

    def prep(self):
        z, pg = self.z, self.page
        self.S = np.bincount(pg, weights=z, minlength=self.P); self.Q = np.bincount(pg, weights=z * z, minlength=self.P)
        self.n_p = np.bincount(pg, minlength=self.P).astype(float)
        self.NP = np.bincount(pg[self.ok], minlength=self.P).astype(float)
        den = np.maximum(self.n_p * (self.n_p - 1), 1)
        self.E = self.NP * (self.S ** 2 - self.Q) / den
        self.npairs = float(self.NP.sum()); self.D0 = self.npairs * self.s2

    def cross(self, z):
        a = self.ok; return np.bincount(self.page[a], weights=z[a] * z[a + 1], minlength=self.P)

    def delta_from(self, Xp): return float((Xp - self.E).sum() / self.D0)

    def delta(self, z): return self.delta_from(self.cross(z))

    def order(self, rng, k=1):
        key = self.page[None, :] + rng.random((k, self.n)); return np.argsort(key, axis=1)

    def nulls(self, rng, D, chunk=50):
        out = np.empty(D); Es = float(self.E.sum()); a = self.ok
        for s in range(0, D, chunk):
            k = min(chunk, D - s); o = self.order(rng, k); zz = self.z[o]
            out[s:s + k] = ((zz[:, a] * zz[:, a + 1]).sum(1) - Es) / self.D0
        return out

    def boot(self, rng, Xp, Bn):
        w = rng.multinomial(self.P, np.full(self.P, 1 / self.P), size=Bn).astype(float)
        return (w @ (Xp - self.E)) / ((w @ self.NP) * self.s2)


def cells(P):
    return {f"{r}-{L}": Cell(P[r][0][L]) for r in READINGS for L in ("A", "B")}


def cmd_reader(P, out):
    rows = [["cell", "tokens", "types", "pages", "lines", "adjacent_pairs", "dropped_non_az_tokens", "gap_marks_read_as_spaces"]]
    for r in READINGS:
        pg, drop, splits = P[r]
        for L in ("A", "B"):
            c = Cell(pg[L]); rows.append([f"{r}-{L}", c.n, c.types, c.P, int(c.line.max()) + 1, int(c.npairs), "", ""])
        rows[-2][6:] = [drop, splits]; rows[-1][6:] = ["same file", "same file"]
    with (out / "reader.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(map(str, r)))


def nullsd_rows(P, out):
    rows = [["cell", "tokens", "pairs", "pages", "perm_sd", "boot_sd", "mean_check_z", "bar_delta", "target_delta"]]
    for name, c in cells(P).items():
        rng = nrng(f"nullsd:{name}"); nl = c.nulls(rng, NULLSD_D); sd = float(nl.std(ddof=1)); chk = float(nl.mean() / (sd / np.sqrt(NULLSD_D)))
        bs = []
        for k in range(NULLSD_COPIES):
            o = c.order(rng)[0]; bs.append(float(c.boot(rng, c.cross(c.z[o]), NULLSD_BOOT).std(ddof=1)))
        bar = max(BAR, ZPS * sd); rows.append([name, c.n, int(c.npairs), c.P, f"{sd:.5f}", f"{np.mean(bs):.5f}", f"{chk:.2f}", f"{bar:.4f}", f"{bar + 2 * sd:.4f}"])
        print(",".join(map(str, rows[-1])), flush=True)
    with (out / "nullsd.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def call(delta, nls, lo=None):
    D = len(nls); pneg = (1 + np.searchsorted(nls, delta, "right")) / (1 + D); ppos = (1 + D - np.searchsorted(nls, delta, "left")) / (1 + D)
    if delta < 0 and pneg <= PS and delta <= -BAR: return "supported"
    if delta > 0 and ppos <= PS: return "reversed"
    if lo is not None and lo > REFB: return "refuted"
    return "undecided"


def redraw(c, key):
    so = np.lexsort((key, c.page)); to = np.lexsort((c.z, c.page)); z = np.empty(c.n); z[so] = c.z[to]; return z


def plant_inputs(c, kind, rng, k):
    g = rng.standard_normal((k, c.n)); sign = rng.choice([-1.0, 1.0], size=(k, int(c.line.max()) + 1))
    u = np.where(c.pos % 2 == 0, 1.0, -1.0)[None, :] if kind == "alt" else sign[:, c.line]
    return g, u


def plant_z(c, g, u, m): return [redraw(c, np.sqrt(1 - m) * g[i] + np.sqrt(m) * u[i if u.shape[0] > 1 else 0]) for i in range(len(g))]


def calibrate(c, kind, target, label):
    """kind alt: delta falls as m grows; kind same: delta rises. Direction comes from kind, never from the target."""
    rng = nrng(label); g, u = plant_inputs(c, kind, rng, CAL_COPIES); lo, hi = 0.0, 1.0
    for _ in range(24):
        m = (lo + hi) / 2; d = float(np.mean([c.delta(z) for z in plant_z(c, g, u, m)]))
        short = (d > target) if kind == "alt" else (d < target)
        if short: lo = m
        else: hi = m
    return (lo + hi) / 2


def run_plants(c, kind, m, nls, label, copies):
    rng = nrng(label); g, u = plant_inputs(c, kind, rng, copies); want = "supported" if kind == "alt" else "reversed"; hit, exact = 0, True
    for i in range(copies):
        z = plant_z(c, g[i:i + 1], u if kind == "alt" else u[i:i + 1], m)[0]
        hit += call(c.delta(z), nls) == want
        if i < 10: exact &= bool(np.array_equal(z[np.lexsort((z, c.page))], c.z[np.lexsort((c.z, c.page))]))
    return hit, exact


def targets(out): return {r["cell"]: (float(r["perm_sd"]), float(r["target_delta"])) for r in csv.DictReader(open(out / "nullsd.csv"))}


def cmd_gates(P, out, arg):
    cs = cells(P); names = sorted(cs); name = names[int(arg)]; c = cs[name]; sd, tgt = targets(out)[name]
    rng = nrng(f"gates:{name}:null"); nl = c.nulls(rng, DRAWS); nls = np.sort(nl); rows = []
    rows.append([name, "null-mean-check", f"{nl.mean() / (nl.std(ddof=1) / np.sqrt(DRAWS)):.2f}", "", "", 3.5, "pass" if abs(nl.mean() / (nl.std(ddof=1) / np.sqrt(DRAWS))) <= 3.5 else "FAIL"])
    for kind, want, gname in (("alt", "supported", "plant-alternate"), ("same", "reversed", "plant-same")):
        m = calibrate(c, kind, -tgt if kind == "alt" else tgt, f"gates:{name}:cal:{kind}"); hit, exact = run_plants(c, kind, m, nls, f"gates:{name}:plant:{kind}", GATE_COPIES)
        rows.append([name, gname, f"m={m:.4f}", hit, GATE_COPIES, GATE_NEED, "pass" if hit >= GATE_NEED else "FAIL"]); rows.append([name, f"swap-{kind}", "", int(exact), 1, 1, "pass" if exact else "FAIL"])
    rng = nrng(f"gates:{name}:scr"); fs = fr = 0
    for i in range(GATE_COPIES):
        o = c.order(rng)[0]; r = call(c.delta(c.z[o]), nls); fs += r == "supported"; fr += r == "reversed"
    rows += [[name, "scramble-supported", "", fs, GATE_COPIES, FALSE_MAX, "pass" if fs <= FALSE_MAX else "FAIL"], [name, "scramble-reversed", "", fr, GATE_COPIES, FALSE_MAX, "pass" if fr <= FALSE_MAX else "FAIL"]]
    rng = nrng(f"gates:{name}:ref"); ref = 0
    for i in range(REF_COPIES):
        o = c.order(rng)[0]; z = c.z[o]; Xp = c.cross(z); d = c.delta_from(Xp); lo = float(np.quantile(c.boot(rng, Xp, GBOOT), .025)); ref += call(d, nls, lo) == "refuted"
    rows.append([name, "refuted-reachable", "", ref, REF_COPIES, REF_NEED, "pass" if ref >= REF_NEED else "FAIL"])
    with (out / f"gates_{name}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(map(str, r)), flush=True)


def merge_gates(out):
    rows = [r for p in sorted(out.glob("gates_*-*.csv")) for r in csv.reader(open(p))]
    with (out / "gates.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["cell", "gate", "detail", "count", "of", "bar", "result"]); w.writerows(rows)
    bad = [r for r in rows if r[-1] != "pass"]; print(len(rows), "gate rows,", len(bad), "not pass"); [print(r) for r in bad]


def pagify(lines):
    flat = [(li, w) for li, l in enumerate(lines) for w in l]; pages = []
    for a in range(0, len(flat), PAGE):
        blk, cur, last = [], [], None
        for li, w in flat[a:a + PAGE]:
            if li != last and cur: blk.append(cur); cur = []
            cur.append(w); last = li
        blk.append(cur); pages.append(blk)
    return pages


def bible_lines(ws, st):
    lines = []
    for w, s in zip(ws, st):
        if s or not lines: lines.append([])
        lines[-1].append(w)
    return lines


def cmd_controls(arg):
    k, n = map(int, arg.split("/")); items = sorted(B.stretch_list(DL), key=lambda t: (t[0], t[1], t[2])); pick = set(prand("plantpick").sample(range(len(items)), NPLANT_STRETCH)); rows = []
    for j, (lang, size, i, ws, st) in enumerate(items):
        if j % n != k: continue
        c = Cell(pagify(bible_lines(ws, st))); lab = f"{lang}-{size}-{i}"; rng = nrng(f"ctl:{lab}")
        nl = c.nulls(rng, CTRL_D); nls = np.sort(nl); d = c.delta(c.z); r = call(d, nls); sd = float(nl.std(ddof=1))
        fs = fr = 0
        for _ in range(NSCR):
            o = c.order(rng)[0]; x = call(c.delta(c.z[o]), nls); fs += x == "supported"; fr += x == "reversed"
        hit = tot = 0
        if j in pick:
            m = calibrate(c, "alt", -(max(BAR, ZPS * sd) + 2 * sd), f"ctl:{lab}:cal"); hit, _ = run_plants(c, "alt", m, nls, f"ctl:{lab}:plant", PLANT_COPIES); tot = PLANT_COPIES
        rows.append([lang, size, i, f"{d:.4f}", r, f"{sd:.5f}", fs, fr, hit, tot]); print(",".join(map(str, rows[-1])), flush=True)
    with (OUTDIR / f"controls_part{k}of{n}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def merge_controls(out):
    rows = [r for p in sorted(out.glob("controls_part*of*.csv")) for r in csv.reader(open(p))]
    with (out / "controls_stretches.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["lang", "size", "stretch", "delta", "call", "perm_sd", "scr_false_supported", "scr_false_reversed", "plant_found", "plant_copies"]); w.writerows(rows)
    sup = sum(r[4] == "supported" for r in rows); fs = sum(int(r[6]) for r in rows); fr = sum(int(r[7]) for r in rows); ph = sum(int(r[8]) for r in rows); pt = sum(int(r[9]) for r in rows)
    med = float(np.median([float(r[3]) for r in rows]))
    ck = [["natural-called-supported", len(rows), sup, CNEED, "pass" if sup >= CNEED else "FAIL"], ["shuffled-false-supported", len(rows) * NSCR, fs, CFALSE, "pass" if fs <= CFALSE else "FAIL"],
          ["shuffled-false-reversed", len(rows) * NSCR, fr, CFALSE, "pass" if fr <= CFALSE else "FAIL"], ["plant-on-shuffled-found", pt, ph, CPLANT, "pass" if ph >= CPLANT else "FAIL"],
          ["bible-median-delta", len(rows), f"{med:.4f}", BAR, "info"]]
    with (out / "controls.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["control", "units", "calls", "bar", "result"]); w.writerows(ck)
    for r in ck: print(",".join(map(str, r)))


def analyze(c, label, D, Bn):
    rng = nrng(label); nls = np.sort(c.nulls(rng, D)); Xp = c.cross(c.z); d = c.delta_from(Xp); bs = c.boot(rng, Xp, Bn); lo, hi = float(np.quantile(bs, .025)), float(np.quantile(bs, .975))
    pneg = (1 + np.searchsorted(nls, d, "right")) / (1 + D); ppos = (1 + D - np.searchsorted(nls, d, "left")) / (1 + D)
    return dict(delta=d, pneg=pneg, ppos=ppos, lo=lo, hi=hi, call=call(d, nls, lo), sd=float(nls.std(ddof=1)))


def lenclass(c, t):
    lens = np.array([B.glyphs(w) for w in c.ws]); r = np.empty(c.n)
    for L in np.unique(lens): idx = lens == L; r[idx] = B.mid(c.count[idx]) / idx.sum()
    return r


def cmd_score(P, out, repo):
    keep = out
    if (keep / "plan.sha256").read_text().split()[0] != hashlib.sha256((keep / "plan.md").read_bytes()).hexdigest(): sys.exit("plan changed")
    for f in ("gates.csv", "controls.csv", "determinism.csv"):
        if not (keep / f).exists(): sys.exit(f"missing {f}")
    bad = [r for f in ("gates.csv", "controls.csv", "determinism.csv") for r in csv.DictReader(open(keep / f)) if r["result"] not in ("pass", "info")]
    if bad: sys.exit(f"gates or controls failed, no manuscript delta computed: {bad}")
    med = float([r for r in csv.DictReader(open(keep / "controls.csv")) if r["control"] == "bible-median-delta"][0]["calls"]); refuted_ok = med <= -BAR
    rows = [["cell", "tokens", "pairs", "pages", "delta", "p_neg", "p_pos", "lower_2.5", "upper_97.5", "call"]]; calls = {}
    pages = {r: P[r][0] for r in READINGS}
    for name, c in cells(P).items():
        a = analyze(c, f"score:{name}", DRAWS, BOOT); calls[name] = a["call"]
        rows.append([name, c.n, int(c.npairs), c.P, f"{a['delta']:.4f}", f"{a['pneg']:.5f}", f"{a['ppos']:.5f}", f"{a['lo']:.4f}", f"{a['hi']:.4f}", a["call"]])
    v = list(calls.values())
    finding = "supported" if all(x == "supported" for x in v) else ("refuted" if all(x in ("reversed", "refuted") for x in v) else "undecided")
    if finding == "refuted" and not refuted_ok: finding = "undecided"
    rows.append(["FINDING", "", "", "", "", "", "", "", "", f"{finding} (Bible median delta {med:.4f}, refuted available: {refuted_ok})"])
    with (keep / "scores.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(map(str, r)), flush=True)
    be = [["variant", "text", "delta", "p_neg", "p_pos", "lower_2.5", "upper_97.5", "call"]]
    for r in READINGS:
        for L in ("A", "B"):
            for var, c in (("length-class rank", Cell(pages[r][L], lenclass)), ("first and second word of line", Cell(pages[r][L], first_only=True))):
                a = analyze(c, f"beside:{var}:{r}-{L}", DRAWS, BOOT); be.append([var, f"{r}-{L}", f"{a['delta']:.4f}", f"{a['pneg']:.5f}", f"{a['ppos']:.5f}", f"{a['lo']:.4f}", f"{a['hi']:.4f}", a["call"]])
    texts = [(f"timm-{k:02d}", [l for l in t if l]) for k, t in enumerate(B.timm())] + [("naibbe", [l for l in B.naibbe(repo) if l])]
    for name, lines in texts:
        a = analyze(Cell(pagify(lines)), f"beside:{name}", CTRL_D, 1000); be.append(["all pairs", name, f"{a['delta']:.4f}", f"{a['pneg']:.5f}", f"{a['ppos']:.5f}", f"{a['lo']:.4f}", f"{a['hi']:.4f}", a["call"]])
    with (keep / "beside.csv").open("w", newline="") as f: csv.writer(f).writerows(be)
    for r in be: print(",".join(r), flush=True)


if __name__ == "__main__":
    repo, DL, out, step = sys.argv[1:5]; out = OUTDIR = Path(out); out.mkdir(parents=True, exist_ok=True)
    if step == "controls": cmd_controls(sys.argv[5]); sys.exit()
    if step == "merge": merge_gates(out); merge_controls(out); sys.exit()
    P = load(repo)
    if step == "reader": cmd_reader(P, out)
    elif step == "nullsd": nullsd_rows(P, out)
    elif step == "gates": cmd_gates(P, out, sys.argv[5])
    elif step == "score": cmd_score(P, out, repo)
