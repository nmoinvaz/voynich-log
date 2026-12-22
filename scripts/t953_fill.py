"""T953: do Voynich lines fill a width as tightly as medieval scribes' lines do? Plan: results/t953/plan.md.
Usage: t953_fill.py REPO DL OUTDIR MEDDL STEP [arg]
STEP: natural | dry i | gates i | merge | det DIR NAME.. | score | beside
R = CV of interior line glyph totals over the null mean CV (words shuffled within each paragraph, every line's word count kept).
natural reads only medieval text. gates and dry never compute R on a manuscript's own line order. score refuses unless plan.sha256
matches plan.md and natural.csv, gates.csv and determinism.csv exist. A cells' gates are information only."""
import csv, hashlib, random, re, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t865_alternation as T
import t652_sources as src
import t942_medieval as M

SEED = 953
READINGS = T.READINGS
MINPAR = 4
MINLINES = 600
PS = .0025
SHUF, CAL_COPIES, CAL_ITERS, COPIES = 1000, 8, 14, 1000
TIGHT, LOOSE = .32, 1.05
G_SHUF_OUT, G_PLANT_CALL, G_PLANT_NL, G_LOWO = 10, 900, 100, 2
UNITRX = re.compile(r"c[kptf]h|ch|sh")


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


def parse_lines(text):
    """{lang: [pages]}, page = [paragraph], paragraph = [(clean, gap, words)]. A paragraph starts at @ or *, or at the first P line of
    its page. clean = every token between spaces is a plain a-z word; gap = the line carries a drawing-gap mark."""
    lang, pages, cur, seen = {}, {"A": {}, "B": {}}, None, set()
    for raw in text.split("\n"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h: lang[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("L"); continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m or not m[4].startswith("P") or lang.get(m[1]) not in ("A", "B"): continue
        t = m[5]; gap = bool(re.search(r"<[-~]>", t)); t = re.sub(r"<[-~]>", ".", t)
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t); t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        rw = [x for x in t.split(".") if x]; ws = [x for x in rw if re.fullmatch(r"[a-z]+", x)]
        if not ws: continue
        first = m[3] in ("@", "*") or m[1] not in seen; seen.add(m[1])
        pg = pages[lang[m[1]]].setdefault(m[1], [])
        if first or not pg: pg.append([])
        pg[-1].append((len(ws) == len(rw), gap, ws))
    return {k: [pg for p in sorted(v) for pg in [v[p]]] for k, v in pages.items()}


def load(repo):
    dat = Path(repo) / "voynich_20261028/data"
    return {r: parse_lines((dat / f"{r}-n.txt").read_text(encoding="utf-8")) for r in READINGS}


def wlen(w, unit): return len(UNITRX.sub("X", w)) if unit == "eva" else len(w)


def units_voynich(pages, unit="letters", nogap=False):
    """Interior lines (not a paragraph's first or last) of paragraphs of MINPAR+ lines, kept when clean (and gap-free with nogap)."""
    out = []
    for pg in pages:
        for par in pg:
            if len(par) < MINPAR: continue
            ln = [[wlen(w, unit) for w in ws] for ok, gap, ws in par[1:-1] if ok and not (nogap and gap)]
            if len(ln) >= 2: out.append(ln)
    return out


def units_medieval(blocks):
    out = []
    for b in blocks:
        if len(b) < MINPAR: continue
        ln = [[len(w) for w in l[0]] for l in b[1:-1] if l[1] and l[2]]
        if len(ln) >= 2: out.append(ln)
    return out


class Fill:
    """Interior lines in unit order. Shuffles move word lengths within a unit; line word counts never change."""
    def __init__(self, units):
        self.units = units
        self.wc = np.array([len(l) for u in units for l in u]); self.nu = np.array([len(u) for u in units])
        self.lens = np.array([x for u in units for l in u for x in l])
        self.lstart = np.concatenate([[0], np.cumsum(self.wc)[:-1]]); self.ustart = np.concatenate([[0], np.cumsum(self.nu)[:-1]])
        self.uw = np.add.reduceat(self.wc, self.ustart); self.uid = np.repeat(np.arange(len(units)), self.uw)
        self.lines = int(self.nu.sum()); self.n = len(self.lens)

    def S(self, lens):
        tot = np.add.reduceat(lens, self.lstart) + self.wc - 1.0
        m = np.add.reduceat(tot, self.ustart) / self.nu; v = np.add.reduceat(tot * tot, self.ustart) / self.nu - m * m
        return float((self.nu * np.sqrt(np.maximum(v, 0)) / m).sum() / self.lines)

    def shuffled(self, rng):
        order = np.argsort(self.uid + rng.random(self.n), kind="stable"); return self.lens[order]

    def nulls(self, rng, K): return np.sort([self.S(self.shuffled(rng)) for _ in range(K)])

    def plant(self, rng, kind, q):
        """From a shuffled copy, q * words proposals: swap two words of the same paragraph that sit on different lines; keep the swap
        when it lowers (tight) or raises (loose) the sum of squared line totals."""
        L = self.shuffled(rng).tolist(); wc = self.wc.tolist(); ls = self.lstart.tolist(); T = (np.add.reduceat(np.array(L), self.lstart) + self.wc - 1).tolist()
        lineof = np.repeat(np.arange(len(wc)), self.wc).tolist(); w0 = np.concatenate([[0], np.cumsum(self.uw)]).tolist(); uid = self.uid.tolist()
        r = random.Random(int(rng.integers(1 << 62))); sgn = 1 if kind == "tight" else -1; n = self.n
        for _ in range(int(q * n)):
            x = int(r.random() * n); u = uid[x]; y = w0[u] + int(r.random() * (w0[u + 1] - w0[u])); a, b = lineof[x], lineof[y]
            if a == b: continue
            d = L[x] - L[y]
            if sgn * d * (d - (T[a] - T[b])) < 0: L[x], L[y] = L[y], L[x]; T[a] -= d; T[b] += d
        return np.array(L)


def p_low(R, nul): return (1 + int(np.searchsorted(nul, R, side="right"))) / (1 + len(nul))
def p_high(R, nul): return (1 + len(nul) - int(np.searchsorted(nul, R, side="left"))) / (1 + len(nul))


def call(R, pl, ph, lo, hi):
    if R < lo and pl <= PS: return "below natural"
    if R > hi and ph <= PS: return "above natural"
    return "natural-like" if lo <= R <= hi else "undecided"


def cmd_natural(out, med):
    wit, _ = M.witnesses(Path(med)); rows = [["witness", "blocks", "interior_lines", "S", "null_mean", "null_sd", "R", "p_low", "p_high", "used"]]
    for key, blocks in wit.items():
        f = Fill(units_medieval(blocks)) if units_medieval(blocks) else None
        if f is None: rows.append([key, len(blocks), 0, "", "", "", "", "", "", "no"]); continue
        S = f.S(f.lens); nul = f.nulls(nrng(f"med:{key}"), SHUF); R = S / nul.mean()
        rows.append([key, len(blocks), f.lines, f"{S:.5f}", f"{nul.mean():.5f}", f"{nul.std() / nul.mean():.5f}", f"{R:.4f}", f"{p_low(S, nul):.4f}", f"{p_high(S, nul):.4f}", "yes" if f.lines >= MINLINES else "no"])
        print(",".join(map(str, rows[-1])), flush=True)
    with (out / "natural.csv").open("w", newline="") as fh: csv.writer(fh).writerows(rows)
    use = [r for r in rows[1:] if r[-1] == "yes"]; Rs = [float(r[6]) for r in use]
    print(len(use), "witnesses used; natural min / max", min(Rs), max(Rs))


def natural(out):
    use = [r for r in csv.DictReader(open(out / "natural.csv")) if r["used"] == "yes"]
    return use, min(float(r["R"]) for r in use), max(float(r["R"]) for r in use)


def lowo(out):
    use, _, _ = natural(out); n_out, rows = 0, []
    for r in use:
        oth = [float(x["R"]) for x in use if x is not r]; lo, hi = min(oth), max(oth); R = float(r["R"])
        c = call(R, float(r["p_low"]), float(r["p_high"]), lo, hi); n_out += c in ("below natural", "above natural"); rows.append((r["witness"], R, c))
    return n_out, len(use), rows


def cells(P, unit="letters", nogap=False):
    return {f"{r}-{L}": Fill(units_voynich(P[r][L], unit, nogap)) for r in READINGS for L in ("A", "B")}


def calibrate(f, kind, target, label):
    def g(q): return float(np.mean([f.S(f.plant(nrng(f"{label}:cal{j}"), kind, q)) for j in range(CAL_COPIES)]))
    nm = f.nulls(nrng(f"{label}:calnull"), 200).mean(); a, b = 0., 400. if kind == "tight" else 4.
    for _ in range(CAL_ITERS):
        mid = (a + b) / 2
        if (g(mid) / nm > target) == (kind == "tight"): a = mid
        else: b = mid
    q = (a + b) / 2; return q, g(q) / nm


def gate_rows(name, f, lo, hi, copies, cls):
    nul = f.nulls(nrng(f"{name}:null"), SHUF); nm = nul.mean(); rows = []
    def row(g, n, bar, ok): return [name, g, n, copies, bar, "pass" if ok else ("FAIL" if cls == "B" else "info-FAIL")]
    k = copies / 1000
    rng = nrng(f"{name}:shuffled"); sh = [f.S(f.shuffled(rng)) for _ in range(copies)]
    calls = [call(s / nm, p_low(s, nul), p_high(s, nul), lo, hi) for s in sh]; so = sum(c in ("below natural", "above natural") for c in calls)
    rows.append(row("shuffled copy called outside natural", so, round(G_SHUF_OUT * k), so <= G_SHUF_OUT * k))
    info = [[name, "info: shuffled copy called natural-like", calls.count("natural-like"), copies, "", "info"],
            [name, "info: natural min / max", f"{lo:.4f}/{hi:.4f}", copies, "", "info"],
            [name, "info: null S sd / mean, relative", f"{nul.std() / nm:.4f}/{nm:.4f}", SHUF, "", "info"],
            [name, "info: null R 0.25 / 99.75 pct", f"{nul[int(.0025 * SHUF)] / nm:.4f}/{nul[int(.9975 * SHUF)] / nm:.4f}", SHUF, "", "info"]]
    cnt = {}
    for kind, target, want in (("tight", TIGHT, "below natural"), ("loose", LOOSE, "above natural")):
        q, v = calibrate(f, kind, target, f"{name}:{kind}")
        rng = nrng(f"{name}:{kind}"); Rs = [f.S(f.plant(rng, kind, q)) / nm for _ in range(copies)]
        cl = [call(R, p_low(R * nm, nul), p_high(R * nm, nul), lo, hi) for R in Rs]
        rows.append(row(f"{kind} plant (R {target}) called {want}", cl.count(want), round(G_PLANT_CALL * k), cl.count(want) >= G_PLANT_CALL * k))
        rows.append(row(f"{kind} plant called natural-like", cl.count("natural-like"), round(G_PLANT_NL * k), cl.count("natural-like") <= G_PLANT_NL * k))
        info += [[name, f"info: {kind} plant calibrated R / q", f"{v:.4f}/{q:.4f}", copies, f"{target}", "info"],
                 [name, f"info: {kind} plant R mean/sd", f"{np.mean(Rs):.4f}/{np.std(Rs):.4f}", copies, "", "info"]]
        cnt[kind] = (cl.count(want), cl.count("natural-like"), round(q, 3), round(v, 4))
    print(name, cnt, "natural", round(lo, 3), round(hi, 3), flush=True)
    return rows + info


def cmd_gates(P, out, arg, copies=COPIES, quiet=False):
    _, lo, hi = natural(out); name = sorted(cells(P))[int(arg)]; f = cells(P)[name]
    rows = gate_rows(name, f, lo, hi, copies, name[-1])
    if quiet:
        for r in rows: print(",".join(map(str, r)))
        return
    with (out / f"gates_{name}.csv").open("w", newline="") as fh: csv.writer(fh).writerows(rows)


def merge(out):
    rows = [r for p in sorted(out.glob("gates_*.csv")) for r in csv.reader(open(p))]
    n_out, n, lrows = lowo(out)
    with (out / "gates.csv").open("w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["cell", "gate", "count", "of", "bar", "result"]); w.writerows(rows)
        w.writerow(["medieval", "leave-one-witness-out called outside natural", n_out, n, G_LOWO, "pass" if n_out <= G_LOWO else "FAIL"])
    with (out / "lowo.csv").open("w", newline="") as fh: w = csv.writer(fh); w.writerow(["witness", "R", "call_vs_other_witnesses"]); w.writerows([[a, f"{b:.4f}", c] for a, b, c in lrows])
    print(len(rows) + 1, "gate rows,", sum(r[-1] == "FAIL" for r in rows) + (n_out > G_LOWO), "B FAIL,", sum(r[-1] == "info-FAIL" for r in rows), "A info-FAIL", "lowo", n_out, "of", n)
    [print(r) for r in rows if r[-1] in ("FAIL", "info-FAIL")]


def cmd_det(out, args):
    import filecmp
    rows = [["file", "identical"]] + [[nm, filecmp.cmp(out / nm, Path(args[0]) / nm, shallow=False)] for nm in args[1:]]
    with (out / "determinism.csv").open("w", newline="") as fh: csv.writer(fh).writerows(rows)
    for r in rows: print(r)


def score_cell(f, lo, hi, label):
    S = f.S(f.lens); nul = f.nulls(nrng(label), SHUF); nm = nul.mean(); R = S / nm; pl, ph = p_low(S, nul), p_high(S, nul)
    return f.lines, len(f.units), R, float(nul.std() / nm), pl, ph, call(R, pl, ph, lo, hi)


def cmd_score(P, out):
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest(): sys.exit("plan changed")
    for need in ("natural.csv", "gates.csv", "determinism.csv"):
        if not (out / need).exists(): sys.exit(f"missing {need}")
    bad = [r for r in csv.DictReader(open(out / "gates.csv")) if r["result"] == "FAIL"] + [r for r in csv.DictReader(open(out / "determinism.csv")) if r["identical"] != "True"]
    _, lo, hi = natural(out); rows, calls = [["cell", "interior_lines", "paragraphs", "R", "null_rel_sd", "p_low", "p_high", "natural_min", "natural_max", "call"]], {}
    for name, f in sorted(cells(P).items()):
        n, u, R, sd, pl, ph, cl = score_cell(f, lo, hi, f"score:{name}"); calls[name] = cl
        rows.append([name, n, u, f"{R:.4f}", f"{sd:.4f}", f"{pl:.4f}", f"{ph:.4f}", f"{lo:.4f}", f"{hi:.4f}", cl]); print(",".join(map(str, rows[-1])), flush=True)
    with (out / "scores.csv").open("w", newline="") as fh: csv.writer(fh).writerows(rows)
    b = [calls[f"{r}-B"] for r in READINGS]
    v = "supported" if len(set(b)) == 1 and b[0] in ("below natural", "above natural") else ("refuted" if all(c == "natural-like" for c in b) else "undecided")
    if bad: v = f"control-failed (B reading, descriptive and outside the verdict: {v})"
    print("verdict", v, b); (out / "verdict.txt").write_text(f"{v}\n{calls}\n")


def cmd_beside(P, out):
    _, lo, hi = natural(out); rows = [["part", "cell", "interior_lines", "R", "null_rel_sd", "p_low", "p_high", "call_vs_main_natural_range"]]
    for part, kw in (("EVA units (ch sh ckh cth cph cfh as one)", {"unit": "eva"}), ("lines with a drawing-gap mark excluded", {"nogap": True})):
        for name, f in sorted(cells(P, **kw).items()):
            n, u, R, sd, pl, ph, cl = score_cell(f, lo, hi, f"beside:{part[:3]}:{name}")
            rows.append([part, name, n, f"{R:.4f}", f"{sd:.4f}", f"{pl:.4f}", f"{ph:.4f}", cl]); print(",".join(map(str, rows[-1])), flush=True)
    with (out / "beside.csv").open("w", newline="") as fh: csv.writer(fh).writerows(rows)


def main():
    repo, dl, out, med, step = sys.argv[1:6]; arg = sys.argv[6] if len(sys.argv) > 6 else None; out = Path(out); out.mkdir(parents=True, exist_ok=True)
    if step == "merge": return merge(out)
    if step == "det": return cmd_det(out, sys.argv[6:])
    if step == "natural": return cmd_natural(out, med)
    P = load(repo)
    {"dry": lambda: cmd_gates(P, out, arg, 200, True), "gates": lambda: cmd_gates(P, out, arg), "score": lambda: cmd_score(P, out), "beside": lambda: cmd_beside(P, out)}[step]()


if __name__ == "__main__": main()
