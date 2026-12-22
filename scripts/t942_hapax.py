"""T942: do one-off words (types seen once in the cell) gather at line ends or starts beyond their length? Plan: results/t942/plan.md.
Usage: t942_hapax.py REPO DL OUTDIR STEP [arg]
STEP: reader | natref | dry i | gates i | controls i | merge | det DIR NAME.. | score | beside
Gates and controls never compute E on a manuscript's own line order. score refuses unless plan.sha256 matches plan.md and the
gate, control and determinism files exist. A cells' gates are information only."""
import csv, hashlib, random, re, sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t865_alternation as T
B = T.B

SEED = 942
READINGS = T.READINGS
MINLINE = 3
STATS = ("first", "last")
PS = .0025
SHUF, CAL_COPIES, CAL_ITERS, COPIES = 1000, 8, 14, 1000
PLANT = {"A": .05, "B": .04}
G_SHUF_OUT, G_PLANT_CALL, G_PLANT_NL = 10, 900, 100
C_REF_OUT, C_HELD_OUT, C_NAT_NL, C_HELD_NL = 9, 6, 44, 29
_BT = {}


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


def parse_para(text):
    """T865.parse with each line's paragraph-start flag: a line starts a paragraph at @ or *, or as the first P line of its page."""
    lang, pages, cur, seen = {}, {"A": {}, "B": {}}, None, set()
    for raw in text.split("\n"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h: lang[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("L"); continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m or not m[4].startswith("P") or lang.get(m[1]) not in ("A", "B"): continue
        t = m[5]; t = re.sub(r"<[-~]>", ".", t)
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t); t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        raw_words = [x for x in t.split(".") if x]; ws = [x for x in raw_words if re.fullmatch(r"[a-z]+", x)]
        if ws:
            first = m[3] in ("@", "*") or m[1] not in seen; seen.add(m[1])
            pages[lang[m[1]]].setdefault(m[1], []).append((first, ws))
    return {k: [v[p] for p in sorted(v)] for k, v in pages.items()}


def load_para(repo):
    dat = Path(repo) / "voynich_20261028/data"
    return {r: parse_para((dat / f"{r}-n.txt").read_text(encoding="utf-8")) for r in READINGS}


class Cell:
    """Tokens in reading order with page ids; h = type seen once in the cell, ln = word length in letters.
    E_first / E_last = mean over eligible lines (MINLINE+ words, minus any skipped) of h(word) - e(length of word),
    e = hapax share of all the cell's tokens of that length, so it stays fixed under any rearrangement of the tokens."""
    def __init__(self, pages, skip=None, skip_first=(), skip_last=()):
        ws, pg, F, L, i = [], [], [], [], 0
        for p, lines in enumerate(pages):
            for li, l in enumerate(lines):
                if len(l) >= MINLINE and not (skip and (p, li) in skip):
                    if (p, li) not in skip_first: F.append(i)
                    if (p, li) not in skip_last: L.append(i + len(l) - 1)
                ws += l; pg += [p] * len(l); i += len(l)
        cnt = Counter(ws)
        self.n, self.P = len(ws), len(pages); self.pg = np.array(pg)
        self.h = np.array([cnt[w] == 1 for w in ws]); self.ln = np.array([len(w) for w in ws])
        self.nl = max(100, int(self.ln.max()) + 1)
        tot = np.bincount(self.ln, minlength=self.nl).astype(float); hh = np.bincount(self.ln, weights=self.h, minlength=self.nl)
        self.e = np.divide(hh, tot, out=np.zeros(self.nl), where=tot > 0)
        self.F, self.L = np.array(F), np.array(L); self.lines = len(F)
        self.share = float(self.h.mean())

    def E(self, h=None, ln=None):
        h = self.h if h is None else h; ln = self.ln if ln is None else ln
        return tuple(float(h[ix].mean() - self.e[ln[ix]].mean()) for ix in (self.F, self.L))

    def shuffled(self, rng):
        o = np.lexsort((rng.random(self.n), self.pg)); return self.h[o], self.ln[o]

    def nulls(self, rng, K):
        v = np.array([self.E(*self.shuffled(rng)) for _ in range(K)]); return np.sort(v[:, 0]), np.sort(v[:, 1])

    def plant(self, rng, stat, kind, s):
        """Shuffled copy; then each line's first (or last) word, with chance s, swaps its one-off flag with a same-length word
        on the same page that is not itself a first or last word of an eligible line: raise gives it a one-off, lower a repeat."""
        h, ln = self.shuffled(rng); h = h.copy()
        if s <= 0: return h, ln
        tgt = self.F if stat == "first" else self.L; sel = tgt[rng.random(len(tgt)) < s]
        raise_ = kind == "above"
        want = sel[(~h[sel]) if raise_ else h[sel]]
        notgt = np.ones(self.n, bool); notgt[self.F] = False; notgt[self.L] = False
        don = np.nonzero(notgt & (h if raise_ else ~h))[0]
        if not len(want) or not len(don): return h, ln
        wk = self.pg[want] * 100 + ln[want]; dk = self.pg[don] * 100 + ln[don]
        def ranked(k):
            o = np.lexsort((rng.random(len(k)), k)); ks = k[o]; ix = np.arange(len(k))
            start = np.where(np.r_[True, ks[1:] != ks[:-1]], ix, 0); rank = ix - np.maximum.accumulate(start)
            return o, ks * 10 ** 6 + rank
        ow, kw = ranked(wk); od, kd = ranked(dk)
        _, iw, idd = np.intersect1d(kw, kd, assume_unique=True, return_indices=True)
        a, b = want[ow[iw]], don[od[idd]]
        h[a] = raise_; h[b] = not raise_
        return h, ln


def p_low(E, nul): return (1 + int(np.searchsorted(nul, E, side="right"))) / (1 + len(nul))
def p_high(E, nul): return (1 + len(nul) - int(np.searchsorted(nul, E, side="left"))) / (1 + len(nul))


def wrap(ws, lens, rng):
    lines, i = [], 0
    while i < len(ws):
        k = lens[rng.randrange(len(lens))]
        if i + k > len(ws): break
        lines.append(ws[i:i + k]); i += k
    return lines


def pagify(lines, plc):
    pages, i, j = [], 0, 0
    while i < len(lines):
        k = plc[j % len(plc)]; pages.append(lines[i:i + k]); i += k; j += 1
    return pages


def cell_pages(P):
    return {f"{r}-{L}": P[r][0][L] for r in READINGS for L in ("A", "B")}


def bible(dl, lang):
    if lang not in _BT: _BT[lang] = B.bible_tokens(dl, lang)
    return _BT[lang]


_REF = {}


def ref_table(dl, name, pages):
    """Bible stretches at the cell's size, wrapped to the cell's own line lengths and page line counts: (lang, i, (E_first, E_last), Cell)."""
    if name not in _REF:
        lens = [len(l) for pg in pages for l in pg]; plc = [len(pg) for pg in pages]; n = sum(lens); rows = []
        for lang in B.NAT:
            ws, st = bible(dl, lang)
            for i, (a, _b) in enumerate(B.stretches(ws, st, n)):
                c = Cell(pagify(wrap(a, lens, prand(f"wrap:{name}:{lang}:{i}")), plc)); rows.append((lang, i, c.E(), c))
        _REF[name] = rows
    return _REF[name]


def thresholds(rows, k, skip=None):
    v = np.array([r[2][k] for r in rows if r[1] % 2 == 0 and r[0] != skip])
    return float(v.min()), float(np.quantile(v, .05)), float(np.quantile(v, .95)), float(v.max()), v


def call(E, pl, ph, th):
    mn, q05, q95, mx = th
    if E < mn and pl <= PS: return "below natural"
    if E > mx and ph <= PS: return "above natural"
    return "natural-like" if q05 <= E <= q95 else "undecided"


def calibrate(c, stat, kind, target, label):
    k = STATS.index(stat)
    def f(s): return float(np.mean([c.E(*c.plant(nrng(f"{label}:cal{j}"), stat, kind, s))[k] for j in range(CAL_COPIES)]))
    a, b = 0., 1.
    for _ in range(CAL_ITERS):
        mid = (a + b) / 2
        if (f(mid) < target) == (kind == "above"): a = mid
        else: b = mid
    s = (a + b) / 2; return s, f(s)


def gate_rows(name, c, ths, copies, cls, tg):
    nul = c.nulls(nrng(f"{name}:null"), SHUF); rows = []; cnt = {}
    rng = nrng(f"{name}:shuffled"); sh = [c.E(*c.shuffled(rng)) for _ in range(copies)]
    k = copies / 1000
    def row(g, st, n, bar, ok): return [name, st, g, n, copies, bar, "pass" if ok else ("FAIL" if cls == "B" else "info-FAIL")]
    for ki, st in enumerate(STATS):
        th = ths[ki]; nu = nul[ki]
        calls = [call(e[ki], p_low(e[ki], nu), p_high(e[ki], nu), th) for e in sh]; so = sum(x in ("below natural", "above natural") for x in calls)
        rows.append(row("shuffled copy called outside natural", st, so, round(G_SHUF_OUT * k), so <= G_SHUF_OUT * k))
        info = [[name, st, "info: shuffled copy called natural-like", calls.count("natural-like"), copies, "", "info"],
                [name, st, "info: natural min / q05 / q95 / max", "/".join(f"{x:.4f}" for x in th), copies, "", "info"],
                [name, st, "info: shuffled E mean/sd", f"{np.mean([e[ki] for e in sh]):.4f}/{np.std([e[ki] for e in sh]):.4f}", copies, "", "info"],
                [name, st, "info: null E sd, 0.25 / 99.75 pct", f"{np.std(nu):.4f}/{np.quantile(nu, .0025):.4f}/{np.quantile(nu, .9975):.4f}", SHUF, "", "info"]]
        for kind, sign, want in (("below", -1, "below natural"), ("above", 1, "above natural")):
            target = sign * tg
            s, v = calibrate(c, st, "below" if kind == "below" else "above", target, f"{name}:{st}:{kind}")
            rng = nrng(f"{name}:{st}:{kind}"); Es = [c.E(*c.plant(rng, st, kind, s))[ki] for _ in range(copies)]
            cl = [call(e, p_low(e, nu), p_high(e, nu), th) for e in Es]
            rows.append(row(f"{kind} plant (E {target:+.2f}) called {want}", st, cl.count(want), round(G_PLANT_CALL * k), cl.count(want) >= G_PLANT_CALL * k))
            rows.append(row(f"{kind} plant called natural-like", st, cl.count("natural-like"), round(G_PLANT_NL * k), cl.count("natural-like") <= G_PLANT_NL * k))
            info += [[name, st, f"info: {kind} plant calibrated E / s", f"{v:.4f}/{s:.4f}", copies, f"{target}", "info"],
                     [name, st, f"info: {kind} plant E mean/sd", f"{np.mean(Es):.4f}/{np.std(Es):.4f}", copies, "", "info"]]
            cnt[f"{st}:{kind}"] = (cl.count(want), cl.count("natural-like"), round(s, 3), round(v, 4))
        rows += info
    print(name, cnt, "thr", {st: "/".join(f"{x:.3f}" for x in ths[i]) for i, st in enumerate(STATS)}, flush=True)
    return rows


def cell_setup(P, dl, idx):
    pg = cell_pages(P); name = sorted(pg)[int(idx)]; c = Cell(pg[name]); rows = ref_table(dl, name, pg[name])
    return name, c, rows, [thresholds(rows, k)[:4] for k in range(2)]


def cmd_natref(P, dl, out):
    rows = [["cell", "stat", "tokens", "lines_3plus", "stretches", "min", "q05", "median", "q95", "max"]]
    for i, name in enumerate(sorted(cell_pages(P))):
        n, c, ref, th = cell_setup(P, dl, i)
        for k, st in enumerate(STATS):
            mn, q05, q95, mx, v = thresholds(ref, k)
            rows.append([name, st, c.n, c.lines, len(v), f"{mn:.4f}", f"{q05:.4f}", f"{float(np.median(v)):.4f}", f"{q95:.4f}", f"{mx:.4f}"])
    with (out / "natref.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(map(str, r)))


def cmd_reader(P, PP, dl, out):
    same = all([[ws for _f, ws in pg] for pg in PP[r][L]] == P[r][0][L] for r in READINGS for L in ("A", "B"))
    rows = [["cell", "tokens", "pages", "lines", "lines_3plus", "paragraph_first_lines", "hapax_token_share", "parse_matches_T865"]]
    for i, name in enumerate(sorted(cell_pages(P))):
        c = Cell(cell_pages(P)[name]); r, L = name.split("-")
        npf = sum(f for pg in PP[r][L] for f, _ in pg)
        rows.append([name, c.n, c.P, sum(len(pg) for pg in cell_pages(P)[name]), c.lines, npf, f"{c.share:.3f}", same])
    with (out / "reader.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(map(str, r)))


def cmd_gates(P, dl, out, arg, copies=COPIES, quiet=False):
    name, c, ref, th = cell_setup(P, dl, arg); rows = gate_rows(name, c, th, copies, name[-1], PLANT[name[-1]])
    if quiet:
        for r in rows: print(",".join(map(str, r)))
        return
    with (out / f"gates_{name}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def cmd_controls(P, dl, out, arg):
    name, c, ref, th = cell_setup(P, dl, arg); rows = []
    for lang, i, E, tx in ref:
        nul = None
        for k, st in enumerate(STATS):
            mn, q05, q95, mx = thresholds([r for r in ref if r[0] != lang], k)[:4] if i % 2 == 0 else th[k]
            pl = ph = 1.0
            if E[k] < mn or E[k] > mx:
                if nul is None: nul = tx.nulls(nrng(f"{name}:{lang}:{i}"), SHUF)
                pl, ph = p_low(E[k], nul[k]), p_high(E[k], nul[k])
            rows.append([name, st, lang, i, f"{E[k]:.4f}", f"{mn:.4f}", f"{q05:.4f}", f"{q95:.4f}", f"{mx:.4f}", f"{pl:.4f}", f"{ph:.4f}", call(E[k], pl, ph, (mn, q05, q95, mx))])
    with (out / f"ctl_{name}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def merge_gates(out):
    rows = [r for p in sorted(out.glob("gates_*.csv")) for r in csv.reader(open(p))]
    with (out / "gates.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["cell", "stat", "gate", "count", "of", "bar", "result"]); w.writerows(rows)
    print(len(rows), "gate rows,", sum(r[-1] == "FAIL" for r in rows), "B FAIL,", sum(r[-1] == "info-FAIL" for r in rows), "A info-FAIL")
    [print(r) for r in rows if r[-1] in ("FAIL", "info-FAIL")]


def merge_controls(out):
    rows = [r for p in sorted(out.glob("ctl_*.csv")) for r in csv.reader(open(p))]
    with (out / "controls_stretches.csv").open("w", newline="") as f:
        w = csv.writer(f); w.writerow(["cell", "stat", "lang", "pos", "E", "other_langs_min", "q05", "q95", "max", "p_low", "p_high", "call"]); w.writerows(rows)
    ck = []
    for cell in sorted({r[0] for r in rows}):
        for st in STATS:
            rr = [r for r in rows if r[0] == cell and r[1] == st]; ref = [r for r in rr if int(r[3]) % 2 == 0]; held = [r for r in rr if int(r[3]) % 2 == 1]
            def res(ok): return "pass" if ok else ("FAIL" if cell.endswith("B") else "info-FAIL")
            def out_(x): return sum(r[11] in ("below natural", "above natural") for r in x)
            def nl(x): return sum(r[11] == "natural-like" for r in x)
            ck += [[cell, st, "reference stretches called outside natural (leave one language out)", len(ref), out_(ref), C_REF_OUT, res(out_(ref) <= C_REF_OUT)],
                   [cell, st, "reference stretches called natural-like (leave one language out)", len(ref), nl(ref), C_NAT_NL, res(nl(ref) >= C_NAT_NL)],
                   [cell, st, "held-out positions called outside natural", len(held), out_(held), C_HELD_OUT, res(out_(held) <= C_HELD_OUT)],
                   [cell, st, "held-out positions called natural-like", len(held), nl(held), C_HELD_NL, res(nl(held) >= C_HELD_NL)]]
    with (out / "controls.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["cell", "stat", "control", "units", "calls", "bar", "result"]); w.writerows(ck)
    for r in ck: print(",".join(map(str, r)))


def cmd_det(out, args):
    import filecmp
    rows = [["file", "identical"]] + [[nm, filecmp.cmp(out / nm, Path(args[0]) / nm, shallow=False)] for nm in args[1:]]
    with (out / "determinism.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(r)


def score_cell(c, th, label):
    E = c.E(); nul = c.nulls(nrng(label), SHUF); rows = []
    for k, st in enumerate(STATS):
        pl, ph = p_low(E[k], nul[k]), p_high(E[k], nul[k]); rows.append((st, E[k], float(nul[k].mean()), float(nul[k].std()), pl, ph, call(E[k], pl, ph, th[k])))
    return rows


def cmd_score(P, dl, out):
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest(): sys.exit("plan changed")
    for need in ("gates.csv", "controls.csv", "determinism.csv"):
        if not (out / need).exists(): sys.exit(f"missing {need}")
    bad = [r for r in csv.DictReader(open(out / "gates.csv")) if r["result"] == "FAIL"] + [r for r in csv.DictReader(open(out / "controls.csv")) if r["result"] == "FAIL"] + [r for r in csv.DictReader(open(out / "determinism.csv")) if r["identical"] != "True"]
    rows, calls = [["cell", "stat", "tokens", "lines_3plus", "E", "null_mean", "null_sd", "p_low", "p_high", "natural_min", "natural_q05", "natural_q95", "natural_max", "call"]], {}
    for i, name in enumerate(sorted(cell_pages(P))):
        n, c, ref, th = cell_setup(P, dl, i)
        for k, (st, E, nm, ns, pl, ph, cl) in enumerate(score_cell(c, th, f"score:{name}")):
            calls[(name, st)] = cl
            rows.append([name, st, c.n, c.lines, f"{E:.4f}", f"{nm:.4f}", f"{ns:.4f}", f"{pl:.4f}", f"{ph:.4f}"] + [f"{x:.4f}" for x in th[k]] + [cl]); print(",".join(map(str, rows[-1])), flush=True)
    with (out / "scores.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    same = [st for st in STATS if len({calls[(f"{r}-B", st)] for r in READINGS}) == 1 and calls[(f"{READINGS[0]}-B", st)] in ("below natural", "above natural")]
    v = "supported" if same else ("refuted" if all(calls[(f"{r}-B", st)] == "natural-like" for r in READINGS for st in STATS) else "undecided")
    if bad: v = f"control-failed (B reading, descriptive and outside the verdict: {v})"
    print("verdict", v, same); (out / "verdict.txt").write_text(f"{v}\n{ {f'{a}:{b}': c for (a, b), c in calls.items()} }\n")


def cmd_beside(P, PP, dl, out):
    rows = [["part", "cell", "stat", "lines_used", "E", "null_sd", "p_low", "p_high", "call_vs_main_natural_range"]]
    for i, name in enumerate(sorted(cell_pages(P))):
        n, c, ref, th = cell_setup(P, dl, i); r, L = name.split("-")
        skip = {(p, li) for p, pg in enumerate(PP[r][L]) for li, (f, _) in enumerate(pg) if f}
        c2 = Cell(cell_pages(P)[name], skip)
        for st, E, nm, ns, pl, ph, cl in score_cell(c2, th, f"beside:{name}"):
            rows.append(["paragraph-first lines removed", name, st, c2.lines, f"{E:.4f}", f"{ns:.4f}", f"{pl:.4f}", f"{ph:.4f}", cl]); print(",".join(map(str, rows[-1])), flush=True)
    with (out / "beside.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def main():
    repo, dl, out, step = sys.argv[1:5]; arg = sys.argv[5] if len(sys.argv) > 5 else None; out = Path(out); out.mkdir(parents=True, exist_ok=True)
    if step == "merge":
        if list(out.glob("gates_*.csv")): merge_gates(out)
        if list(out.glob("ctl_*.csv")): merge_controls(out)
        return
    if step == "det": return cmd_det(out, sys.argv[5:])
    P = T.load(repo)
    {"reader": lambda: cmd_reader(P, load_para(repo), dl, out), "natref": lambda: cmd_natref(P, dl, out), "dry": lambda: cmd_gates(P, dl, out, arg, 200, True), "gates": lambda: cmd_gates(P, dl, out, arg),
     "controls": lambda: cmd_controls(P, dl, out, arg), "score": lambda: cmd_score(P, dl, out), "beside": lambda: cmd_beside(P, load_para(repo), dl, out)}[step]()


if __name__ == "__main__": main()
