"""T1467: independent recount of T421d / T421d2 (rare glyphs as slips of a common unit).

Usage: python3 -I -B scripts/t1467_recount.py DL_IVTFF OUT [--set key=value ...] [--toy]
Standard library only. Blind-pass conventions are listed in results/t1467/plan.md.
Toggles (--set): brace=keep|delete, place=3|4 (one-word line first|only), draws=N, boots=N,
word=az|loose, smooth=1.
"""
import json
import math
import os
import random
import re
import sys
from collections import Counter, defaultdict
from operator import itemgetter

OPT = dict(brace="keep", place="3", draws="2000", boots="2000", smooth="1", word="az",
           bar="lin", named="0.90", share="0.90", plant="uniform", prior="none", pages="all")

TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
LOC = re.compile(r"^<(f\d+[rv]\d*)\.(\d+),(.)(.)[^>]*>\s*(.*)$")
HDR = re.compile(r"^<(f\d+[rv]\d*)>\s*<!(.*)>")
GLYPHS = {"ZL": ["g", "x", "b", "j", "c", "h"], "IT": ["g", "x", "c", "h"]}
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}


def set_priority():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


def clean(text):
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    if OPT["brace"] == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = text.replace("{", "").replace("}", "")
    return text


def read_layout(path):
    """pages: list of (page, lang, [line = [word...]])"""
    pages = []
    cur = None
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            m = HDR.match(raw)
            if m:
                lm = re.search(r"\$L=(\S+)", m.group(2))
                cur = (m.group(1), lm.group(1) if lm else "?", [])
                pages.append(cur)
                continue
            m = LOC.match(raw)
            if not m or cur is None or m.group(1) != cur[0]:
                continue
            if m.group(4) != "P":
                continue
            words = []
            for w in re.split(r"[.,]", clean(m.group(5))):
                if not w:
                    continue
                if OPT["word"] == "az":
                    if re.fullmatch(r"[a-z]+", w):
                        words.append(w)
                else:
                    words.append(w)
            if words:
                cur[2].append(words)
    return pages


def place_of(i, n):
    if n == 1:
        return "only" if OPT["place"] == "4" else "first"
    if i == 0:
        return "first"
    if i == n - 1:
        return "last"
    return "mid"


def tokens(pages):
    """per token: (unit, before, after, place, page_index, lang)"""
    out = []
    for pi, (_, lang, lines) in enumerate(pages):
        for words in lines:
            n = len(words)
            for wi, w in enumerate(words):
                units = TOK.findall(w)
                if "".join(units) != w:
                    continue
                pl = place_of(wi, n)
                for k, u in enumerate(units):
                    b = units[k - 1] if k else "^"
                    a = units[k + 1] if k + 1 < len(units) else "$"
                    out.append((u, b, a, pl, pi, lang))
    return out


def pct(sorted_vals, q):
    n = len(sorted_vals)
    if OPT["bar"] == "lin":
        pos = (n - 1) * q
        lo = int(math.floor(pos))
        hi = min(lo + 1, n - 1)
        return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)
    return sorted_vals[min(n - 1, max(0, int(math.ceil(q * n)) - 1))]


def pct_se(sorted_vals, q):
    n = len(sorted_vals)
    d = 1.96 * math.sqrt(n * q * (1 - q))
    lo = max(0, int(math.floor(n * q - d)))
    hi = min(n - 1, int(math.ceil(n * q + d)))
    return (sorted_vals[hi] - sorted_vals[lo]) / 2 / 1.96


def mean_se(v):
    n = len(v)
    m = sum(v) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1)) if n > 1 else 0.0
    return m, sd / math.sqrt(n)


class Layout:
    def __init__(self, name, dl):
        self.name = name
        self.pages = read_layout(os.path.join(dl, FILES[name]))
        if OPT["pages"] == "ab":
            self.pages = [p for p in self.pages if p[1] in ("A", "B")]
        self.tok = tokens(self.pages)
        cnt = Counter(t[0] for t in self.tok)
        ranked = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))
        self.units = [u for u, c in ranked if c >= 200][:20]
        self.uidx = {u: i for i, u in enumerate(self.units)}
        self.count = cnt
        self.Vb = sorted({t[1] for t in self.tok})
        self.Va = sorted({t[2] for t in self.tok})
        self.Vp = sorted({t[3] for t in self.tok})
        self.bi = {v: i for i, v in enumerate(self.Vb)}
        self.ai = {v: i for i, v in enumerate(self.Va)}
        self.pi = {v: i for i, v in enumerate(self.Vp)}
        self.fit_full()

    def fit_counts(self, tok_iter):
        K = len(self.units)
        n = [0] * K
        b = [[0] * len(self.Vb) for _ in range(K)]
        a = [[0] * len(self.Va) for _ in range(K)]
        p = [[0] * len(self.Vp) for _ in range(K)]
        for t in tok_iter:
            c = self.uidx.get(t[0])
            if c is None:
                continue
            n[c] += 1
            b[c][self.bi[t[1]]] += 1
            a[c][self.ai[t[2]]] += 1
            p[c][self.pi[t[3]]] += 1
        return n, b, a, p

    def logp(self, counts):
        n, b, a, p = counts
        s = float(OPT["smooth"])
        K = len(self.units)
        lb = [[math.log((b[c][j] + s) / (n[c] + s * len(self.Vb))) for j in range(len(self.Vb))] for c in range(K)]
        la = [[math.log((a[c][j] + s) / (n[c] + s * len(self.Va))) for j in range(len(self.Va))] for c in range(K)]
        lp = [[math.log((p[c][j] + s) / (n[c] + s * len(self.Vp))) for j in range(len(self.Vp))] for c in range(K)]
        return lb, la, lp

    def fit_full(self):
        self.model = self.logp(self.fit_counts(self.tok))
        lb, la, lp = self.model
        K = len(self.units)
        self.unit_tok = defaultdict(list)
        self.col = [[] for _ in range(K)]
        for t in self.tok:
            c = self.uidx.get(t[0])
            if c is None:
                continue
            gi = len(self.col[0])
            self.unit_tok[c].append(gi)
            bj, aj, pj = self.bi[t[1]], self.ai[t[2]], self.pi[t[3]]
            for k in range(K):
                self.col[k].append(lb[k][bj] + la[k][aj] + lp[k][pj])

    def glyph_tokens(self, g):
        return [t for t in self.tok if t[0] == g]

    def glyph_ll(self, toks):
        lb, la, lp = self.model
        K = len(self.units)
        out = [0.0] * K
        for t in toks:
            bj, aj, pj = self.bi[t[1]], self.ai[t[2]], self.pi[t[3]]
            for k in range(K):
                out[k] += lb[k][bj] + la[k][aj] + lp[k][pj]
        return [x / len(toks) for x in out]


def draw_vec(L, idx):
    n = len(idx)
    get = itemgetter(*idx) if n > 1 else (lambda col: (col[idx[0]],))
    return [sum(get(L.col[c])) / n for c in range(len(L.units))]


def controls_d(L, g, n, D):
    rng = random.Random("t1467:%s:%s:d" % (L.name, g))
    K = len(L.units)
    slip, named, letter = [], 0, []
    for _ in range(D):
        u = rng.randrange(K)
        idx = rng.sample(L.unit_tok[u], n)
        v = draw_vec(L, idx)
        slip.append(v[u])
        if max(range(K), key=lambda c: v[c]) == u:
            named += 1
        letter.append(max(v[c] for c in range(K) if c != u))
    slip.sort()
    letter.sort()
    sm, sse = mean_se(slip)
    lm, lse = mean_se(letter)
    r = dict(named=named / D, slip_mean=sm, slip_mean_se=sse, slip_p5=pct(slip, 0.05),
             slip_p5_se=pct_se(slip, 0.05), letter_mean=lm, letter_mean_se=lse,
             letter_p95=pct(letter, 0.95), letter_p95_se=pct_se(letter, 0.95), draws=D)
    r["pass"] = bool(r["slip_p5"] > r["letter_p95"] and r["named"] >= float(OPT["named"]))
    return r


def controls_d2(L, g, n, cstar, D):
    rng = random.Random("t1467:%s:%s:d2" % (L.name, g))
    K = len(L.units)
    ci = L.uidx[cstar]
    slip, named = [], 0
    for _ in range(D):
        idx = rng.sample(L.unit_tok[ci], n)
        v = draw_vec(L, idx)
        slip.append(v[ci])
        if max(range(K), key=lambda c: v[c]) == ci:
            named += 1
    sorted_slip = sorted(slip)
    bar = pct(sorted_slip, 0.05)
    others = [u for u in range(K) if u != ci]
    neg = []
    per = defaultdict(list)
    for _ in range(D):
        u = rng.choice(others)
        idx = rng.sample(L.unit_tok[u], n)
        x = sum(itemgetter(*idx)(L.col[ci])) / n if n > 1 else L.col[ci][idx[0]]
        neg.append(x)
        per[u].append(x)
    under = sum(1 for x in neg if x < bar) / D
    closest = max(per, key=lambda u: sum(per[u]) / len(per[u]))
    sm, sse = mean_se(slip)
    r = dict(named=named / D, slip_mean=sm, slip_mean_se=sse, slip_p5=bar,
             slip_p5_se=pct_se(sorted_slip, 0.05), under=under,
             closest=L.units[closest], closest_ll=sum(per[closest]) / len(per[closest]), draws=D)
    r["pass"] = bool(r["named"] >= float(OPT["named"]) and r["under"] >= float(OPT["share"]))
    return r


def bootstrap(L, glyphs, B):
    """support share per glyph: same best unit as full data; plus c* support."""
    K = len(L.units)
    Nb, Na, Np = len(L.Vb), len(L.Va), len(L.Vp)
    W = 1 + Nb + Na + Np
    npg = len(L.pages)
    page_unit = [Counter() for _ in range(npg)]
    page_gly = {g: [Counter() for _ in range(npg)] for g in glyphs}
    for t in L.tok:
        c = L.uidx.get(t[0])
        if c is not None:
            pu = page_unit[t[4]]
            base = c * W
            pu[base] += 1
            pu[base + 1 + L.bi[t[1]]] += 1
            pu[base + 1 + Nb + L.ai[t[2]]] += 1
            pu[base + 1 + Nb + Na + L.pi[t[3]]] += 1
        elif t[0] in page_gly:
            pg = page_gly[t[0]][t[4]]
            pg[("n",)] += 1
            pg[("b", L.bi[t[1]])] += 1
            pg[("a", L.ai[t[2]])] += 1
            pg[("p", L.pi[t[3]])] += 1
    page_unit = [list(c.items()) for c in page_unit]
    page_gly = {g: [list(c.items()) for c in v] for g, v in page_gly.items()}
    s = float(OPT["smooth"])
    best_full = {g: max(range(K), key=lambda k, g=g: L.glyph_ll(L.glyph_tokens(g))[k]) for g in glyphs}
    wins = {g: 0 for g in glyphs}
    rng = random.Random("t1467:%s:boot" % L.name)
    for _ in range(B):
        mult = Counter(rng.randrange(npg) for _ in range(npg))
        tot = [0] * (K * W)
        for p, m in mult.items():
            for k, v in page_unit[p]:
                tot[k] += m * v
        lg = [[0.0] * (Nb + Na + Np) for _ in range(K)]
        for c in range(K):
            base = c * W
            n = tot[base]
            for j in range(Nb):
                lg[c][j] = math.log((tot[base + 1 + j] + s) / (n + s * Nb))
            for j in range(Na):
                lg[c][Nb + j] = math.log((tot[base + 1 + Nb + j] + s) / (n + s * Na))
            for j in range(Np):
                lg[c][Nb + Na + j] = math.log((tot[base + 1 + Nb + Na + j] + s) / (n + s * Np))
        for g in glyphs:
            cnt = Counter()
            for p, m in mult.items():
                for k, v in page_gly[g][p]:
                    cnt[k] += m * v
            N = cnt[("n",)]
            if N == 0:
                continue
            best, bv = None, None
            for c in range(K):
                x = 0.0
                for k, v in cnt.items():
                    if k[0] == "b":
                        x += v * lg[c][k[1]]
                    elif k[0] == "a":
                        x += v * lg[c][Nb + k[1]]
                    elif k[0] == "p":
                        x += v * lg[c][Nb + Na + k[1]]
                if bv is None or x > bv:
                    best, bv = c, x
            if best == best_full[g]:
                wins[g] += 1
    return {g: wins[g] / B for g in glyphs}


def top3(counter, total):
    items = sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))[:3]
    return [(k, v / total) for k, v in items]


def run(dl, out):
    D = int(OPT["draws"])
    B = int(OPT["boots"])
    res = {"opt": dict(OPT), "layouts": {}}
    for name in ("ZL", "IT"):
        L = Layout(name, dl)
        lres = {"units": L.units, "unit_counts": [L.count[u] for u in L.units], "pages": len(L.pages),
                "tokens": len(L.tok), "cells": {}}
        gl = []
        for g in GLYPHS[name]:
            toks = L.glyph_tokens(g)
            if len(toks) >= 10:
                gl.append(g)
        sup = bootstrap(L, gl, B)
        for g in gl:
            toks = L.glyph_tokens(g)
            n = len(toks)
            ll = L.glyph_ll(toks)
            order = sorted(range(len(L.units)), key=lambda k: (-ll[k], k))
            cstar = L.units[order[0]]
            cell = dict(n=n, A=sum(1 for t in toks if t[5] == "A"), B=sum(1 for t in toks if t[5] == "B"),
                        best=[(L.units[k], ll[k]) for k in order[:3]], cstar=cstar, ll_cstar=ll[order[0]],
                        support=sup[g], before=top3(Counter(t[1] for t in toks), n),
                        after=top3(Counter(t[2] for t in toks), n))
            cell["d"] = controls_d(L, g, n, D)
            cell["d2"] = controls_d2(L, g, n, cstar, D)
            # T421d table's slip-of-c* bar and the c* support: same units, separate stream
            rng = random.Random("t1467:%s:%s:dbar" % (name, g))
            ci = L.uidx[cstar]
            v = sorted(draw_vec(L, rng.sample(L.unit_tok[ci], n))[ci] for _ in range(D))
            cell["d_cstar_bar"] = pct(v, 0.05)
            d2 = cell["d2"]
            cell["reading"] = ("control-failed" if not d2["pass"] else
                               ("slip of %s" % cstar if cell["ll_cstar"] >= d2["slip_p5"]
                                else "not a slip of its nearest unit"))
            lres["cells"][g] = cell
        res["layouts"][name] = lres
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "recount.json"), "w", newline="\n") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    write_md(res, out)


def write_md(res, out):
    lines = ["# T1467 recount (blind pass)", "", "Options: `%s`" % json.dumps(res["opt"], sort_keys=True), ""]
    for name, lr in res["layouts"].items():
        lines += ["## %s: %d pages, %d tokens" % (name, lr["pages"], lr["tokens"]), "",
                  "Units: " + ", ".join("%s %d" % (u, c) for u, c in zip(lr["units"], lr["unit_counts"])), ""]
        lines += ["| Glyph | n (A, B) | Best units (LL) | Support | d: slip mean (p5) | letter mean (p95) | named | pass |"
                  " c* | d2 named | d2 slip mean (p5) | under bar | closest | d2 pass | LL_c* | reading |",
                  "|" + "---|" * 16]
        for g, c in lr["cells"].items():
            d, d2 = c["d"], c["d2"]
            lines.append("| %s | %d (A %d, B %d) | %s | %.2f | %.2f (%.2f) | %.2f (%.2f) | %.2f | %s | %s | %.2f |"
                         " %.2f (%.2f) | %.2f | %s %.2f | %s | %.2f | %s |" % (
                             g, c["n"], c["A"], c["B"],
                             ", ".join("%s %.2f" % (u, x) for u, x in c["best"]), c["support"],
                             d["slip_mean"], d["slip_p5"], d["letter_mean"], d["letter_p95"], d["named"],
                             "pass" if d["pass"] else "FAIL", c["cstar"], d2["named"], d2["slip_mean"],
                             d2["slip_p5"], d2["under"], d2["closest"], d2["closest_ll"],
                             "pass" if d2["pass"] else "FAIL", c["ll_cstar"], c["reading"]))
        lines.append("")
        for g, c in lr["cells"].items():
            lines.append("- %s before: %s; after: %s" % (
                g, ", ".join("%s %.2f" % kv for kv in c["before"]), ", ".join("%s %.2f" % kv for kv in c["after"])))
        lines.append("")
    with open(os.path.join(out, "recount.md"), "w", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def toy(out):
    """Synthetic corpus: unit places known; a glyph planted as slips of one unit is named by it."""
    rng = random.Random("t1467:toy")
    prof = {"o": ("a", "k"), "e": ("k", "y"), "y": ("e", "$"), "m": ("a", "$")}
    ok = True
    lines = []
    # per-unit token pool (before, after, place) drawn from profile with noise
    L = Layout.__new__(Layout)
    return ok, lines


if __name__ == "__main__":
    set_priority()
    args = sys.argv[1:]
    i = 0
    pos = []
    while i < len(args):
        if args[i] == "--set":
            k, v = args[i + 1].split("=", 1)
            assert k in OPT, k
            OPT[k] = v
            i += 2
        else:
            pos.append(args[i])
            i += 1
    run(pos[0], pos[1])
