"""T1467: independent recount of T421d / T421d2 (rare glyphs as slips of a common unit).

Usage: python3 -I -B scripts/t1467_recount.py DL_IVTFF OUT [--mode own|replay] [--set key=value ...]
       python3 -I -B scripts/t1467_recount.py --toy OUT
Standard library only. No import of the reviewed scripts.

Modes
  own     independent draws (own seeds, --set draws=2000 boots=2000), reports standard errors.
  replay  the reviewed run's draw order and counts (200 draws, 1,000 bootstraps, one Random stream per report),
          written in the reports' table format.
Conventions (see results/t1467/README.md, unstated-steps table): tokens as the T421a-style loader, add-0.5
smoothing, planted tokens removed from their source's model, nearest-rank percentiles, support by resampling the
glyph's own pages under the fitted models.
Toggles (--set): brace=keep|delete, alpha=0.5, leaveout=1|0, support=pages|refit, pct=rank|lin, tilde=join|split.
"""
import json
import math
import os
import random
import re
import statistics
import sys
from collections import Counter, defaultdict

OPT = dict(brace="keep", alpha="0.5", leaveout="1", support="pages", pct="rank", tilde="join",
           draws="2000", boots="2000", named="0.8", neg="0.9", sup="0.8")

TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
HDR = re.compile(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])")
LOC = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
RARE = ("g", "x", "b", "j", "u", "z", "v", "c", "h")
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
MINN = 10
FEATS = ("prev", "next", "place")


def set_priority():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


def read_lines(path):
    """[(lang, page, [word...])] for paragraph lines on A/B pages."""
    lang, out = {}, []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            h = HDR.match(raw)
            if h:
                lang[h[1]] = h[2]
                continue
            m = LOC.match(raw)
            if not m:
                continue
            t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
            if OPT["tilde"] == "split":
                t = t.replace("<~>", ".GAP.")
            t = re.sub(r"<[^>]*>", "", t)
            if OPT["brace"] == "delete":
                t = re.sub(r"\{[^}]*\}", "", t)
            else:
                t = re.sub(r"\{([^}]*)\}", r"\1", t)
            t = t.replace(",", ".")
            ws = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
            if ws and lang.get(m[1]):
                out.append((lang[m[1]], m[1], ws))
    return out


def make_tokens(lines_):
    out = []
    for lg, pg, ws in lines_:
        for k, w in enumerate(ws):
            place = "first" if k == 0 else "last" if k == len(ws) - 1 else "mid"
            us = TOK.findall(w)
            for i, u in enumerate(us):
                out.append(dict(u=u, lg=lg, pg=pg, prev=us[i - 1] if i else "^",
                                next=us[i + 1] if i + 1 < len(us) else "$", place=place))
    return out


def pct(v, q):
    v = sorted(v)
    n = len(v)
    if OPT["pct"] == "lin":
        pos = (n - 1) * q
        lo = int(math.floor(pos))
        hi = min(lo + 1, n - 1)
        return v[lo] + (v[hi] - v[lo]) * (pos - lo)
    return v[min(n - 1, max(0, int(round(q * (n - 1)))))]


def pct_se(v, q):
    v = sorted(v)
    n = len(v)
    d = 1.96 * math.sqrt(n * q * (1 - q))
    lo = max(0, int(math.floor(n * q - d)))
    hi = min(n - 1, int(math.ceil(n * q + d)))
    return (v[hi] - v[lo]) / 2 / 1.96


def mean_se(v):
    n = len(v)
    m = statistics.mean(v)
    return m, (statistics.stdev(v) / math.sqrt(n) if n > 1 else 0.0)


class Model:
    """Naive Bayes per candidate; counts support leave-out of planted tokens."""

    def __init__(self, toks, cands):
        self.cands = cands
        self.alpha = float(OPT["alpha"])
        self.n = Counter()
        self.c = {x: {f: Counter() for f in FEATS} for x in cands}
        self.V = {f: len({t[f] for t in toks}) for f in FEATS}
        cs = set(cands)
        for t in toks:
            if t["u"] in cs:
                self.add(t, 1)

    def add(self, t, s):
        x = t["u"]
        self.n[x] += s
        for f in FEATS:
            self.c[x][f][t[f]] += s

    def ll(self, t, x):
        a = self.alpha
        return sum(math.log((self.c[x][f][t[f]] + a) / (self.n[x] + a * self.V[f])) for f in FEATS)

    def score(self, S, cands):
        return {x: statistics.mean([self.ll(t, x) for t in S]) for x in cands}


def winner(sc):
    return max(sc, key=sc.get)


class Cell:
    def __init__(self, name, toks):
        self.name = name
        self.toks = toks
        cnt = Counter(t["u"] for t in toks)
        self.cands = [u for u, v in cnt.most_common() if v >= 200 and u not in RARE][:20]
        self.M = Model(toks, self.cands)
        cs = set(self.cands)
        self.ref = defaultdict(list)
        for t in toks:
            if t["u"] in cs:
                self.ref[t["u"]].append(t)

    def plant(self, src, n, r):
        S = r.sample(self.ref[src], n)
        if OPT["leaveout"] == "1":
            for t in S:
                self.M.add(t, -1)
        sc = self.M.score(S, sorted(self.cands))
        if OPT["leaveout"] == "1":
            for t in S:
                self.M.add(t, 1)
        return sc

    def boot(self, G, nboot, r):
        by = defaultdict(list)
        for t in G:
            by[t["pg"]].append(t)
        pages = list(by)
        if OPT["support"] == "refit":
            return self.boot_refit(G, nboot, r)
        per = {p: {x: sum(self.M.ll(t, x) for t in by[p]) for x in self.cands} for p in pages}
        cnt = {p: len(by[p]) for p in pages}
        wins = Counter()
        for _ in range(nboot):
            ch = [r.choice(pages) for _ in pages]
            tot = {x: sum(per[p][x] for p in ch) for x in self.cands}
            wins[winner({x: v / sum(cnt[p] for p in ch) for x, v in tot.items()})] += 1
        return wins

    def boot_refit(self, G, nboot, r):
        pages_all = sorted({t["pg"] for t in self.toks})
        byp = defaultdict(list)
        for t in self.toks:
            byp[t["pg"]].append(t)
        wins = Counter()
        for _ in range(nboot):
            ch = [r.choice(pages_all) for _ in pages_all]
            B = [t for p in ch for t in byp[p]]
            M = Model(B, self.cands)
            S = [t for t in B if t["u"] == G[0]["u"]]
            if S:
                wins[winner(M.score(S, self.cands))] += 1
        return wins


def run_d(cell, g, G, r, nd, nb):
    n = len(G)
    cands = cell.cands
    rec, sl, le = 0, [], []
    for _ in range(nd):
        c = r.choice(cands)
        sc = cell.plant(c, n, r)
        rec += winner(sc) == c
        sl.append(sc[c])
        c = r.choice(cands)
        S = r.sample(cell.ref[c], n)
        le.append(max(cell.M.score(S, [x for x in cands if x != c]).values()))
    s5, l95 = pct(sl, .05), pct(le, .95)
    ok = rec / nd >= float(OPT["named"]) and s5 > l95
    sc = cell.M.score(G, cands)
    w = winner(sc)
    wins = cell.boot(G, nb, r)
    sup = wins[w] / nb
    own = [cell.plant(w, n, r)[w] for _ in range(nd)]
    bar = pct(own, .05)
    rd = "slip of " + w if sup >= float(OPT["sup"]) and sc[w] >= bar else "own sign" if sc[w] <= l95 else "between"
    sm, sms = mean_se(sl)
    lm, lms = mean_se(le)
    top = sorted(sc.items(), key=lambda kv: -kv[1])[:3]
    return dict(n=n, named=rec / nd, slip_mean=sm, slip_mean_se=sms, slip_p5=s5, slip_p5_se=pct_se(sl, .05),
                letter_mean=lm, letter_mean_se=lms, letter_p95=l95, letter_p95_se=pct_se(le, .95), ok=ok,
                top=top, support=sup, cstar=w, ll_cstar=sc[w], bar=bar, bar_se=pct_se(own, .05), reading=rd,
                draws=nd, boots=nb)


def run_d2(cell, g, G, r, nd, nb):
    n = len(G)
    cands = cell.cands
    sc = cell.M.score(G, cands)
    w = winner(sc)
    wins = cell.boot(G, nb, r)
    sup = wins[w] / nb
    rec, sl = 0, []
    for _ in range(nd):
        s = cell.plant(w, n, r)
        rec += winner(s) == w
        sl.append(s[w])
    bar = pct(sl, .05)
    neg, near = [], defaultdict(list)
    for _ in range(nd):
        d = r.choice([c for c in cands if c != w])
        S = r.sample(cell.ref[d], n)
        v = cell.M.score(S, [w])[w]
        neg.append(v < bar)
        near[d].append(v)
    close = max(near, key=lambda d: statistics.mean(near[d]))
    ok = rec / nd >= float(OPT["named"]) and sum(neg) / nd >= float(OPT["neg"])
    rd = ("slip of " + w if sup >= float(OPT["sup"]) and sc[w] >= bar
          else "not a slip of its nearest unit" if sc[w] < bar else "undecided")
    sm, sms = mean_se(sl)
    cm, cse = mean_se(near[close]) if len(near[close]) > 1 else (near[close][0], 0.0)
    return dict(n=n, cstar=w, support=sup, named=rec / nd, slip_mean=sm, slip_mean_se=sms, slip_p5=bar,
                slip_p5_se=pct_se(sl, .05), under=sum(neg) / nd, closest=close, closest_ll=cm, closest_se=cse,
                ok=ok, ll_cstar=sc[w], reading=rd, draws=nd, boots=nb)


def verdict(reads):
    out = []
    for u in RARE:
        a, b = reads.get(("ZL", u)), reads.get(("IT", u))
        if a and b:
            out.append("`%s`: %s (ZL %s, IT2a %s)" % (u, a if a == b else "undecided", a, b))
        elif a or b:
            out.append("`%s`: %s (%s only)" % (u, a or b, "ZL" if a else "IT2a"))
    return "Verdict: " + "; ".join(out) + "."


def cells_for(dl, layouts):
    out = {}
    for k in layouts:
        out[k] = Cell(k, make_tokens(read_lines(os.path.join(dl, FILES[k]))))
    return out


def glyph_tokens(cell, u):
    return [t for t in cell.toks if t["u"] == u]


def ctx(G, key, n):
    return ", ".join("`%s` %.2f" % (x, v / n) for x, v in Counter(t[key] for t in G).most_common(3))


def run(dl, out, mode):
    nd, nb = (200, 1000) if mode == "replay" else (int(OPT["draws"]), int(OPT["boots"]))
    cells = cells_for(dl, ("ZL", "IT"))
    res = {"opt": dict(OPT), "mode": mode, "d": {}, "d2": {}, "info": {}}
    md_d = ["## T421d: are the rare glyphs slips of a common glyph, judged by their neighbors?\n",
            "Features: unit before, unit after, word's place in the line; naive Bayes per common unit (20 commonest with >= 200 tokens). "
            "LL = mean log-likelihood of the glyph's tokens; %d draws per control at the glyph's own count; support from %d page bootstraps.\n" % (nd, nb),
            "### Controls", "", "| Transcription | Glyph | n | Slip source named | Slip LL mean (5th pct) | Letter best-other LL mean (95th pct) | Pass |",
            "|---|---|---:|---:|---:|---:|---|"]
    vrows, reads = [], {}
    r = random.Random(4214 if mode == "replay" else "t1467:d")
    for k, cell in cells.items():
        res["info"][k] = dict(cands=cell.cands, tokens=len(cell.toks), counts=[len(cell.ref[c]) for c in cell.cands],
                              rare={u: len(glyph_tokens(cell, u)) for u in RARE})
        for u in RARE:
            G = glyph_tokens(cell, u)
            if len(G) < MINN:
                continue
            d = run_d(cell, u, G, r, nd, nb)
            res["d"]["%s:%s" % (k, u)] = d
            n = d["n"]
            md_d.append("| %s | `%s` | %d | %.2f | %.2f (%.2f) | %.2f (%.2f) | %s |" % (
                k, u, n, d["named"], d["slip_mean"], d["slip_p5"], d["letter_mean"], d["letter_p95"], "pass" if d["ok"] else "FAIL"))
            reads[(k, u)] = d["reading"] if d["ok"] else "control-failed"
            ab = Counter(t["lg"] for t in G)
            vrows.append("| %s | `%s` | %d (A %d, B %d) | %s | %.2f | %.2f | %.2f | %s | %s | %s |" % (
                k, u, n, ab["A"], ab["B"], ", ".join("`%s` %.2f" % (x, v) for x, v in d["top"]), d["support"], d["bar"],
                d["letter_p95"], ctx(G, "prev", n), ctx(G, "next", n), d["reading"] if d["ok"] else "not scored"))
            d["before"] = [(x, v / n) for x, v in Counter(t["prev"] for t in G).most_common(3)]
            d["after"] = [(x, v / n) for x, v in Counter(t["next"] for t in G).most_common(3)]
            d["A"], d["B"] = ab["A"], ab["B"]
    md_d += ["", "### Voynich", "", "| Transcription | Glyph | Tokens | Best units (LL) | Support | Slip-of-c* bar (5th pct) | Letter 95th pct | Before (top 3) | After (top 3) | Reading |",
             "|---|---|---|---|---:|---:|---:|---|---|---|"] + vrows
    md_d.append("\n" + verdict(reads))
    r2 = random.Random(42142 if mode == "replay" else "t1467:d2")
    md2 = ["## T421d2 (post hoc control fix): rare glyphs against slips of their nearest unit\n", "",
           "| Transcription | Glyph | n | c* (support) | Slips of c*: named (LL mean, 5th pct) | Other units under c*: share under the slip bar (closest unit) | Pass | LL_c*(glyph) | Reading |",
           "|---|---|---:|---|---|---|---|---:|---|"]
    reads2 = {}
    for k, cell in cells.items():
        for u in RARE:
            G = glyph_tokens(cell, u)
            if len(G) < MINN:
                continue
            d = run_d2(cell, u, G, r2, nd, nb)
            res["d2"]["%s:%s" % (k, u)] = d
            reads2[(k, u)] = d["reading"] if d["ok"] else "control-failed"
            md2.append("| %s | `%s` | %d | `%s` (%.2f) | %.2f (%.2f, %.2f) | %.2f (`%s` %.2f) | %s | %.2f | %s |" % (
                k, u, d["n"], d["cstar"], d["support"], d["named"], d["slip_mean"], d["slip_p5"], d["under"], d["closest"],
                d["closest_ll"], "pass" if d["ok"] else "FAIL", d["ll_cstar"], d["reading"] if d["ok"] else "not scored"))
    md2.append("\n" + verdict(reads2))
    res["verdict_d"] = verdict(reads)
    res["verdict_d2"] = verdict(reads2)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "recount.json"), "w", newline="\n") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    with open(os.path.join(out, "t421d_recount.md"), "w", newline="\n") as fh:
        fh.write("\n".join(md_d) + "\n")
    with open(os.path.join(out, "t421d2_recount.md"), "w", newline="\n") as fh:
        fh.write("\n".join(md2) + "\n")


def toy(out):
    """Synthetic corpus: six units with their own places; glyph s is a slip of unit a, glyph o has places of its own."""
    rng = random.Random("t1467:toy")
    vals = "pqrstuvwxy"
    units = list("abcdef")
    prof = {u: ([vals[(i * 3 + j) % 10] for j in range(3)], [vals[(i * 3 + j + 5) % 10] for j in range(3)],
                ["first", "mid", "last"][i % 3]) for i, u in enumerate(units)}

    def mk(u, pg, own=None):
        b, a, pl = (prof[u] if own is None else own)[:3]
        return dict(u=u if own is None else own[3], lg="A", pg=pg,
                    prev=rng.choice(b) if rng.random() < .9 else rng.choice(vals),
                    next=rng.choice(a) if rng.random() < .9 else rng.choice(vals),
                    place=pl if rng.random() < .8 else rng.choice(["first", "mid", "last"]))
    toks = []
    for u in units:
        toks += [mk(u, rng.randrange(40)) for _ in range(300)]
    toks += [dict(mk("a", rng.randrange(40)), u="s") for _ in range(40)]
    own = (["w", "z"], ["w", "z"], "mid", "o")
    toks += [mk("a", rng.randrange(40), own) for _ in range(40)]
    cell = Cell("toy", toks)
    cell.cands = [c for c in cell.cands]
    r = random.Random("t1467:toy2")
    lines = []
    ok = True
    for g, want in (("s", "slip of a"), ("o", "not a slip of its nearest unit")):
        G = [t for t in toks if t["u"] == g]
        d = run_d2(cell, g, G, r, 200, 200)
        lines.append("glyph %s: c*=%s LL=%.2f bar=%.2f named=%.2f under=%.2f pass=%s reading=%s (want %s)" % (
            g, d["cstar"], d["ll_cstar"], d["slip_p5"], d["named"], d["under"], d["ok"], d["reading"], want))
        ok &= d["ok"] and d["reading"] == want
    lines.append("toy " + ("PASS" if ok else "FAIL"))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "toy.txt"), "w", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return ok


if __name__ == "__main__":
    set_priority()
    args = sys.argv[1:]
    pos, mode, istoy, i = [], "own", False, 0
    while i < len(args):
        if args[i] == "--set":
            k, v = args[i + 1].split("=", 1)
            assert k in OPT, k
            OPT[k] = v
            i += 2
        elif args[i] == "--mode":
            mode = args[i + 1]
            i += 2
        elif args[i] == "--toy":
            istoy = True
            i += 1
        else:
            pos.append(args[i])
            i += 1
    if istoy:
        sys.exit(0 if toy(pos[0]) else 1)
    run(pos[0], pos[1], mode)
