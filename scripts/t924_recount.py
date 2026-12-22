"""T924: independent recount of T879 arm L (pooled lags 2 to 5). Written from results/t879/plan.md only.

python3 -I -B t924_recount.py parse            deterministic counts and d for all parse variants -> results/t924/variants.csv
python3 -I -B t924_recount.py mc CELL VARIANT  shuffle null and bootstrap for one cell and variant
"""
import csv
import os
import random
import re
import sys
from operator import itemgetter, mul

ROOT = os.path.expanduser("~/w527")
DATA = ROOT + "/dl/ivtff"
OUT = ROOT + "/results/t924"
FILES = {"ZL3b": DATA + "/ZL3b-n.txt", "IT2a": DATA + "/IT2a-n.txt"}
CELLS = ["ZL3b-A", "ZL3b-B", "IT2a-A", "IT2a-B"]
LAGS = (2, 3, 4, 5)

HEAD = re.compile(r"^<(f[^>\s.,]+)>\s+<!(.*)>\s*$")
LOCUS = re.compile(r"^<(f[^>\s,]+)\.[^>,]*,([^>]*)>\s*(.*)$")
LANG = re.compile(r"\$L=(\w)")
AZ = re.compile(r"[a-z]+\Z")

# variants: ros = keep fRos; comma = comma splits words; hole = a dropped token keeps its slot
VARIANTS = {
    "V0": dict(ros=True, comma=True, hole=False),
    "V1": dict(ros=False, comma=True, hole=False),
    "V2": dict(ros=False, comma=True, hole=True),
    "V3": dict(ros=False, comma=False, hole=False),
    # added after reading the reviewed parser (task notes): [a:b] -> first alternative, {x} -> x
    "V4": dict(ros=False, comma=True, hole=False, brack=True, brace=True),
    "V7": dict(ros=True, comma=True, hole=False, brack=True, brace=True),
    "V5": dict(ros=False, comma=True, hole=False, brack=True, brace=False),
    "V6": dict(ros=False, comma=True, hole=False, brack=False, brace=True),
}


def words(text, comma, brack=False, brace=False):
    text = text.replace("<->", " ").replace("<~>", " ")
    if brack:
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    text = re.sub(r"<[^>]*>", "", text)
    if brace:
        text = re.sub(r"\{([^}]*)\}", r"\1", text)
    seps = r"[.,\s]+" if comma else r"[.\s]+"
    return [w for w in re.split(seps, text) if w]


def parse(fname, var):
    """-> {cell_lang: [(page, [line tokens (None marks a dropped slot when hole)])]}"""
    cfg = VARIANTS[var]
    pages = {}
    order = []
    cur = None
    with open(fname, encoding="latin-1") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            if not raw or raw[0] == "#":
                continue
            m = HEAD.match(raw)
            if m:
                lm = LANG.search(m.group(2))
                cur = m.group(1)
                if cur == "fRos" and not cfg["ros"]:
                    cur = None
                    continue
                pages[cur] = dict(lang=lm.group(1) if lm else None, lines=[])
                order.append(cur)
                continue
            m = LOCUS.match(raw)
            if not m or cur is None or m.group(1) != cur:
                continue
            tag = m.group(2)
            if tag[1:2] != "P":
                continue
            ws = words(m.group(3), cfg["comma"], cfg.get("brack", False), cfg.get("brace", False))
            if cfg["hole"]:
                line = [w if AZ.match(w) else None for w in ws]
            else:
                line = [w for w in ws if AZ.match(w)]
            if line:
                pages[cur]["lines"].append(line)
    cells = {"A": [], "B": []}
    for p in order:
        if pages[p]["lang"] in cells:
            cells[pages[p]["lang"]].append((p, pages[p]["lines"]))
    return cells


class Cell:
    def __init__(self, pages):
        self.tok = []
        self.page_span = []
        self.pairs = {L: [] for L in LAGS}
        self.page_pairs = []
        self.nlines = 0
        for _, lines in pages:
            start = len(self.tok)
            cnt = {L: 0 for L in LAGS}
            for line in lines:
                self.nlines += 1
                base = len(self.tok)
                self.tok.extend(w for w in line)
                for L in LAGS:
                    for i in range(len(line) - L):
                        if line[i] is not None and line[i + L] is not None:
                            self.pairs[L].append((base + i, base + i + L))
                            cnt[L] += 1
            self.page_span.append((start, len(self.tok)))
            self.page_pairs.append(cnt)
        real = [w for w in self.tok if w is not None]
        self.n = len(real)
        c = {}
        for w in real:
            c[w] = c.get(w, 0) + 1
        self.types = len(c)
        byc = {}
        for w, k in c.items():
            byc[k] = byc.get(k, 0) + k
        cumby = {}
        run = 0
        for k in sorted(byc):
            cumby[k] = run + (byc[k] + 1) / 2
            run += byc[k]
        mean = (self.n + 1) / 2
        zc = {w: cumby[k] - mean for w, k in c.items()}
        self.z = [zc[w] if w is not None else 0.0 for w in self.tok]
        self.s2 = sum(x * x for w, x in zip(self.tok, self.z) if w is not None) / self.n
        self.pa = [a for L in LAGS for a, _ in self.pairs[L]]
        self.pb = [b for L in LAGS for _, b in self.pairs[L]]
        self.npairs = len(self.pa)

    def page_stats(self):
        """per page: observed sum, expected sum, pairs"""
        pair_page = []
        idx = {}
        for pi, (s, e) in enumerate(self.page_span):
            for i in range(s, e):
                idx[i] = pi
        obs = [0.0] * len(self.page_span)
        npr = [0] * len(self.page_span)
        for a, b in zip(self.pa, self.pb):
            pi = idx[a]
            obs[pi] += self.z[a] * self.z[b]
            npr[pi] += 1
        exp = []
        for pi, (s, e) in enumerate(self.page_span):
            zz = [self.z[i] for i in range(s, e) if self.tok[i] is not None]
            n = len(zz)
            if n < 2:
                exp.append(0.0)
                continue
            S = sum(zz)
            Q = sum(x * x for x in zz)
            exp.append(npr[pi] * (S * S - Q) / (n * (n - 1)))
        return obs, exp, npr

    def d(self):
        obs, exp, npr = self.page_stats()
        return (sum(obs) - sum(exp)) / (sum(npr) * self.s2), obs, exp, npr


def load(cell, var):
    f, lang = cell.split("-")
    return Cell(parse(FILES[f], var)[lang])


def lag_d(c, L):
    """single-lag d with the exact within-page expectation"""
    obs = 0.0
    for a, b in c.pairs[L]:
        obs += c.z[a] * c.z[b]
    idx = {}
    for pi, (s, e) in enumerate(c.page_span):
        for i in range(s, e):
            idx[i] = pi
    exp = 0.0
    for pi, (s, e) in enumerate(c.page_span):
        zz = [c.z[i] for i in range(s, e) if c.tok[i] is not None]
        n = len(zz)
        if n >= 2:
            S = sum(zz)
            Q = sum(x * x for x in zz)
            exp += c.page_pairs[pi][L] * (S * S - Q) / (n * (n - 1))
    return (obs - exp) / (len(c.pairs[L]) * c.s2)


def do_parse():
    rows = []
    for var in VARIANTS:
        for cell in CELLS:
            c = load(cell, var)
            d, _, _, _ = c.d()
            row = dict(variant=var, cell=cell, tokens=c.n, types=c.types, pages=len(c.page_span), lines=c.nlines,
                       pooled_pairs=c.npairs, d25=round(d, 6))
            for L in LAGS:
                row[f"pairs_lag{L}"] = len(c.pairs[L])
                row[f"d_lag{L}"] = round(lag_d(c, L), 6)
            rows.append(row)
            print(row, flush=True)
    with open(OUT + "/variants.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def do_mc(cell, var, ndraw=10000):
    c = load(cell, var)
    d_obs, obs, exp, npr = c.d()
    rnd = random.Random(f"924:{cell}:{var}")
    ga, gb = itemgetter(*c.pa), itemgetter(*c.pb)
    denom = c.npairs * c.s2
    exp_tot = sum(exp)
    spans = [(s, e) for s, e in c.page_span if e - s >= 2]
    z = c.z[:]
    nd = []
    for _ in range(ndraw):
        zs = z[:]
        for s, e in spans:
            seg = zs[s:e]
            rnd.shuffle(seg)
            zs[s:e] = seg
        nd.append((sum(map(mul, ga(zs), gb(zs))) - exp_tot) / denom)
    ge = sum(1 for x in nd if x >= d_obs - 1e-12)
    le = sum(1 for x in nd if x <= d_obs + 1e-12)
    m = sum(nd) / ndraw
    sd = (sum((x - m) ** 2 for x in nd) / (ndraw - 1)) ** 0.5
    p_pos = (1 + ge) / (ndraw + 1)
    p_neg = (1 + le) / (ndraw + 1)
    # page bootstrap, cell z and s2 fixed
    P = len(c.page_span)
    diff = [o - e for o, e in zip(obs, exp)]
    bs = []
    for _ in range(ndraw):
        sel = [rnd.randrange(P) for _ in range(P)]
        pr = sum(npr[i] for i in sel)
        bs.append(sum(diff[i] for i in sel) / (pr * c.s2) if pr else 0.0)
    bs.sort()
    lo, hi = bs[int(0.025 * ndraw)], bs[int(0.975 * ndraw) - 1]
    row = dict(cell=cell, variant=var, tokens=c.n, pairs=c.npairs, d25=round(d_obs, 6), null_mean=round(m, 6),
               null_sd=round(sd, 6), p_pos=round(p_pos, 5), p_neg=round(p_neg, 5), n_ge=ge, draws=ndraw,
               boot_lo=round(lo, 4), boot_hi=round(hi, 4))
    print(row, flush=True)
    with open(f"{OUT}/mc_{cell}_{var}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(row))
        w.writeheader()
        w.writerow(row)


if __name__ == "__main__":
    if sys.argv[1] == "parse":
        do_parse()
    else:
        do_mc(sys.argv[2], sys.argv[3])
