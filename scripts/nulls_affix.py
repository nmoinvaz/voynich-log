"""Null screen N3: is a word-initial (or word-final) glyph a null glued on after the junction was fitted?
Rules: results/nulls/RULES.md (N3 and N3 suffix mirror). Usage: nulls_affix.py REPO BIBLES WORK DL OUT.md"""
import collections, json, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import nulls_screen as NS  # noqa: E402

T = NS.T
MIN_TOK, SE_MAX = 100, 0.2


def tabs(paras, fold):
    """All in-line adjacent pairs of one fold: prefix side conditions x = L(first) on F(second); suffix side y = F(second) on L(first)."""
    pr = [(l[k][-1], l[k + 1][0]) for pi, p in enumerate(paras) if pi % 2 == fold for l in p["lines"] for k in range(len(l) - 1)]
    return dict(pre=NS.Tab(pr, True), suf=NS.Tab(pr, False))


def cond(tab, g):
    K = len(tab.vals); return {v: (tab.c[(g, v)] + .5) / (tab.cond[g] + .5 * K) for v in tab.vals}


def eligible(paras, side, g=None):
    """(paragraph index, line index, k, rest glyph, observed neighbor glyph, g) for tokens whose rest exists as a word."""
    seen = collections.Counter()
    for p in paras:
        for l in p["lines"]:
            for k, w in enumerate(l):
                if (side == "pre" and k >= 1) or (side == "suf" and k <= len(l) - 2): seen[w] += 1
    out = []
    for pi, p in enumerate(paras):
        for li, l in enumerate(p["lines"]):
            for k, w in enumerate(l):
                if len(w) < 2 or (g is not None and (w[0] if side == "pre" else w[-1]) != g): continue
                if side == "pre" and k >= 1 and seen[w[1:]] >= 2: out.append((pi, w[0], w[1], l[k - 1][-1]))
                if side == "suf" and k <= len(l) - 2 and seen[w[:-1]] >= 2: out.append((pi, w[-1], w[-2], l[k + 1][0]))
    return out


def psi(paras, toks):
    """toks: (paragraph, g, rest edge glyph, observed neighbor glyph). Returns psi, se, n."""
    tb = [tabs(paras, 0), tabs(paras, 1)]; side = SIDE[0]; o = hf = hn = var = 0.0; cache = {}
    for pi, g, r, v in toks:
        f = 1 - pi % 2; t = tb[f][side]
        for key in (g, r):
            if (f, key) not in cache: cache[(f, key)] = cond(t, key)
        pg, pr = cache[(f, g)], cache[(f, r)]
        d = {u: math.log2(pr[u] / pg[u]) for u in pg}
        o += d.get(v, 0.0); a = sum(pg[u] * d[u] for u in d); b = sum(pr[u] * d[u] for u in d)
        hf += a; hn += b; var += sum(pg[u] * d[u] ** 2 for u in d) - a * a
    den = hn - hf
    return ((o - hf) / den if den > 0 else float("nan")), (math.sqrt(max(var, 0)) / den if den > 0 else float("inf")), len(toks)


SIDE = ["pre"]


def plant(paras, side, g, n, seed):
    """Glue g onto n random in-line words (prefix: k >= 1; suffix: k <= n-2) whose own edge glyph is not g and that occur twice."""
    seen = collections.Counter(w for p in paras for l in p["lines"] for k, w in enumerate(l) if (k >= 1 if side == "pre" else k <= len(l) - 2))
    slots = [(pi, li, k) for pi, p in enumerate(paras) for li, l in enumerate(p["lines"]) for k, w in enumerate(l)
             if (k >= 1 if side == "pre" else k <= len(l) - 2) and (w[0] if side == "pre" else w[-1]) != g and seen[w] >= 2]
    pick = random.Random(seed).sample(slots, min(n, len(slots))); out = [dict(p, lines=[list(l) for l in p["lines"]]) for p in paras]; toks = []
    for pi, li, k in pick:
        w = out[pi]["lines"][li][k]; out[pi]["lines"][li][k] = (g,) + w if side == "pre" else w + (g,)
    for pi, li, k in pick:
        l = out[pi]["lines"][li]; w = l[k]
        toks.append((pi, g, w[1], l[k - 1][-1]) if side == "pre" else (pi, g, w[-2], l[k + 1][0]))
    return out, toks


def run(name, lg, P, out, plant_ctl):
    res = {}
    for side in ("pre", "suf"):
        SIDE[0] = side; el = eligible(P, side); cnt = collections.Counter(t[1] for t in el)
        for g, n in sorted(cnt.items(), key=lambda x: -x[1]):
            if n < MIN_TOK: continue
            s, se, _ = psi(P, [t for t in el if t[1] == g]); row = [lg, name, side, "".join(g), n, s, se]
            if plant_ctl:
                Q, toks = plant(P, side, g, n, 31 + len(g)); ps, pse, _ = psi(Q, toks); row += [ps, pse]
            res[(side, g)] = row
            out.append(row); print(row, file=sys.stderr, flush=True)
    return res


if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results" / "nulls"
    rows = T.zl_lines(repo); hdr = T.headers(repo); pl = T.pliny(dl, range(20, 28)); out = []
    for lg in "AB":
        V = T.build(rows, lg, hdr)
        run("voynich", lg, V, out, True)
        run("latin (fresh offset)", lg, T.latin(V, pl, 20000 if lg == "A" else 40000), out, False)
        run("t331 s9", lg, NS.tup(json.loads((rd / f"t331_{lg}_s9.json").read_text())["base"]), out, False)
    fl = lambda s, se: s >= .5 and se <= SE_MAX
    md = ["## N3: null glyph glued on a word (prefix and suffix)\n",
          "Rules fixed in RULES.md before running. psi: 0 = the neighbor across the space was fitted to the word with g, 1 = fitted to the word without g "
          "(g transparent, as a post-hoc null). Testable: se <= 0.2. Flag: psi >= 0.5. Positive control (Voynich only): g glued onto the same number of random in-line words.\n",
          "| Layout | Text | Side | Glyph g | Tokens | psi | se | Flag | Planted psi | Planted se | Control |", "|---|---|---|---|---:|---:|---:|---|---:|---:|---|"]
    for r in out:
        lg, name, side, g, n, s, se = r[:7]; f = "flag" if fl(s, se) else "test" if se <= SE_MAX else "-"
        c = (f"{r[7]:.2f} | {r[8]:.2f} | {'pass' if fl(r[7], r[8]) else 'FAIL'}") if len(r) > 7 else "- | - | -"
        md.append(f"| {lg} | {name} | {'prefix' if side == 'pre' else 'suffix'} | {g} | {n} | {s:.2f} | {se:.2f} | {f} | {c} |")
    Path(sys.argv[5]).write_text("\n".join(md) + "\n")
