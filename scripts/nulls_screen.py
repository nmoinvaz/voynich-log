"""Null screen N1 (junction transparency of post-hoc null words) and N2 (unlinked left edge + constant page rate). Rules: results/nulls/RULES.md.
Usage: nulls_screen.py REPO BIBLES WORK DL OUT.jsonl   (then nulls_screen.py REPO BIBLES WORK DL --report OUT.jsonl)"""
import collections, json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t325_oddity_screen as T  # noqa: E402

RATES, SEEDS3 = (0.01, 0.03, 0.05, 0.10), (2, 3)
NMID, SE1, SE2, NPAGE, PAGEMIN = 20, 0.2, 0.15, 50, 20


def pick_nulls(paras, avoid=None, seed=4242):
    c = collections.Counter(w for p in paras for l in p["lines"] for w in l); avoid = avoid or {}
    pool = sorted(w for w, k in c.items() if 5 <= k <= 15 and 4 <= len(w) <= 6 and avoid.get(w, 0) <= 3)
    return random.Random(seed).sample(pool, 4)


def plant(paras, nulls, rate, seed):
    """Post-hoc insertion into distinct in-line gaps (never before the first or after the last word of a line)."""
    r = random.Random(seed); N = sum(len(l) for p in paras for l in p["lines"])
    gaps = [(pi, li, k) for pi, p in enumerate(paras) for li, l in enumerate(p["lines"]) for k in range(1, len(l))]
    m = min(round(rate * N / (1 - rate)), len(gaps)); pick = sorted(r.sample(gaps, m), reverse=True)
    out = [dict(p, lines=[list(l) for l in p["lines"]]) for p in paras]
    for pi, li, k in pick: out[pi]["lines"][li].insert(k, r.choice(nulls))
    return out


class Tab:
    """Conditional and marginal tables of the second slot given the first (or the reverse), with +0.5 smoothing."""
    def __init__(self, pairs, cond_on_second):
        self.c = collections.Counter((b, a) if cond_on_second else (a, b) for a, b in pairs)
        self.cond = collections.Counter(); self.marg = collections.Counter()
        for (g, v), k in self.c.items(): self.cond[g] += k; self.marg[v] += k
        self.vals = sorted(self.marg); self.n = sum(self.marg.values()); self.cache = {}

    def stats(self, g):
        """For conditioning glyph g: score per value, h_link, h_unl, var_unl."""
        if g in self.cache: return self.cache[g]
        K = len(self.vals); pm = {v: (self.marg[v] + .5) / (self.n + .5 * K) for v in self.vals}
        if self.cond[g] == 0: res = ({v: 0.0 for v in self.vals}, 0.0, 0.0, 0.0)
        else:
            pc = {v: (self.c[(g, v)] + .5) / (self.cond[g] + .5 * K) for v in self.vals}
            s = {v: math.log2(pc[v] / pm[v]) for v in self.vals}
            hl = sum(pc[v] * s[v] for v in self.vals); hu = sum(pm[v] * s[v] for v in self.vals)
            res = (s, hl, hu, sum(pm[v] * s[v] ** 2 for v in self.vals) - hu ** 2)
        self.cache[g] = res; return res


def tables(paras, fold):
    left, right, allp = [], [], []
    for pi, p in enumerate(paras):
        if pi % 2 != fold: continue
        for l in p["lines"]:
            n = len(l)
            for k in range(n - 1):
                a, b = l[k], l[k + 1]; allp.append((a[-1], b[0]))
                if 1 <= k + 1 <= n - 2: left.append((a[-1], b[0]))
                if 1 <= k <= n - 2: right.append((a[-1], b[0]))
    return dict(left=Tab(left, True), right=Tab(right, False), bridge=Tab(allp, False))


def screen(paras):
    tb = [tables(paras, 0), tables(paras, 1)]
    acc = collections.defaultdict(lambda: {s: [0.0, 0.0, 0.0, 0.0] for s in ("left", "right", "bridge")}); nmid = collections.Counter()
    for pi, p in enumerate(paras):
        t = tb[1 - pi % 2]
        for l in p["lines"]:
            for k in range(1, len(l) - 1):
                w, a, b = l[k], l[k - 1], l[k + 1]; nmid[w] += 1
                for side, g, v in (("left", w[0], a[-1]), ("right", w[-1], b[0]), ("bridge", a[-1], b[0])):
                    s, hl, hu, var = t[side].stats(g); x = acc[w][side]
                    x[0] += s.get(v, 0.0); x[1] += hl; x[2] += hu; x[3] += var
    pg = collections.defaultdict(collections.Counter)
    for p in paras:
        for l in p["lines"]: pg[p["page"]].update(l)
    pages = {k: c for k, c in pg.items() if sum(c.values()) >= PAGEMIN}; size = {k: sum(c.values()) for k, c in pages.items()}; Ntot = sum(size.values())
    res = []
    for w, n in nmid.items():
        if n < NMID: continue
        rec = dict(w="".join(w), glyphs=list(w), n_mid=n)
        for side in ("left", "right", "bridge"):
            o, hl, hu, var = acc[w][side]; den = hl - hu
            rec["rho_" + side[0].upper()] = (o - hu) / den if den > 0 else float("nan")
            rec["se_" + side[0].upper()] = math.sqrt(max(var, 0)) / den if den > 0 else float("inf")
        nt = sum(c[w] for c in pages.values()); rec["n_pages"] = nt
        if nt and len(pages) > 1:
            chi = sum((c[w] - nt * size[k] / Ntot) ** 2 / (nt * size[k] / Ntot) for k, c in pages.items()); rec["D"] = chi / (len(pages) - 1)
        else: rec["D"] = float("nan")
        se_ok = all(rec["se_" + s] <= SE1 for s in "LRB")
        rec["n1_test"] = se_ok
        rec["n1_flag"] = se_ok and rec["rho_B"] >= .5 and rec["rho_B"] / rec["se_B"] >= 3 and rec["rho_L"] <= .3 and rec["rho_R"] <= .3
        rec["n2_test"] = nt >= NPAGE and rec["se_L"] <= SE2
        rec["n2_unl"] = rec["n2_test"] and rec["rho_L"] <= .3
        rec["n2_const"] = rec["n2_test"] and rec["D"] <= 1.5
        rec["n2_flag"] = rec["n2_unl"] and rec["n2_const"]
        res.append(rec)
    return res, sum(len(l) for p in paras for l in p["lines"])


def tup(P): return [dict(page=p["page"], sec=p.get("sec"), lines=[[tuple(w) for w in l] for l in p["lines"]]) for p in P]


def texts(repo, dl, rd):
    rows = T.zl_lines(repo); hdr = T.headers(repo); pl = T.pliny(dl, range(20, 28))
    for lg in "AB":
        V = T.build(rows, lg, hdr); nulls = pick_nulls(V)
        yield lg, "voynich", V, []
        yield lg, "latin", T.latin(V, pl, 0 if lg == "A" else 60000), []
        for r in RATES: yield lg, f"voynich+posthoc {r:.0%} s1", plant(V, nulls, r, 1), nulls
        for s in SEEDS3: yield lg, f"voynich+posthoc 3% s{s}", plant(V, nulls, .03, s), nulls
        f = rd / f"t331_{lg}.json"
        if f.exists():
            d = json.loads(f.read_text()); mn = [tuple(w) for w in d["nulls"]]
            yield lg, "t331", tup(d["base"]), []
            yield lg, f"t331+onthefly {d['rate']:.0%}", tup(d["with_nulls"]), mn
            yield lg, "t331+posthoc 5% s1", plant(tup(d["base"]), mn, .05, 1), mn


def report(f):
    R = [json.loads(x) for x in Path(f).read_text().splitlines()]
    print("## Null screen N1 and N2\n\nRules fixed in RULES.md before running. rho: 1 = linked like an average adjacent pair, 0 = unlinked. "
          "N1 flag: rho_B >= .5, z_B >= 3, rho_L and rho_R <= .3 (se <= .2 each). N2 flag: rho_L <= .3 (se_L <= .15) and page dispersion D <= 1.5.\n")
    print("| Layout | Text | Tokens | Null share | N1 testable | N1 flagged (planted / other) | N2 testable | Left-unlinked | Constant-rate | N2 flagged (planted / other) |")
    print("|---|---|---:|---:|---:|---|---:|---:|---:|---|")
    for d in R:
        pl = {tuple(w) for w in d["nulls"]}; ty = d["types"]
        f1 = [t for t in ty if t["n1_flag"]]; f2 = [t for t in ty if t["n2_flag"]]
        cnt = lambda fl: f"{sum(tuple(t['glyphs']) in pl for t in fl)}/{len(pl)} / {sum(tuple(t['glyphs']) not in pl for t in fl)}" if pl else f"- / {len(fl)}"
        print(f"| {d['layout']} | {d['text']} | {d['tokens']} | {d['null_share']:.3f} | {sum(t['n1_test'] for t in ty)} | {cnt(f1)} | "
              f"{sum(t['n2_test'] for t in ty)} | {sum(t['n2_unl'] for t in ty)} | {sum(t['n2_const'] for t in ty)} | {cnt(f2)} |")
    print("\n### Planted types (per text)\n\n| Layout | Text | Type | Mid-line tokens | rho_L (se) | rho_R (se) | rho_B (se) | D | N1 | N2 |\n|---|---|---|---:|---:|---:|---:|---:|---|---|")
    for d in R:
        pl = {tuple(w) for w in d["nulls"]}
        for t in d["types"]:
            if tuple(t["glyphs"]) in pl:
                print(f"| {d['layout']} | {d['text']} | {t['w']} | {t['n_mid']} | {t['rho_L']:.2f} ({t['se_L']:.2f}) | {t['rho_R']:.2f} ({t['se_R']:.2f}) | "
                      f"{t['rho_B']:.2f} ({t['se_B']:.2f}) | {t['D']:.2f} | {'flag' if t['n1_flag'] else 'test' if t['n1_test'] else '-'} | "
                      f"{'flag' if t['n2_flag'] else 'test' if t['n2_test'] else '-'} |")
    print("\n### Flagged or near-flagged types in unplanted texts\n\n| Layout | Text | Type | Mid-line tokens | rho_L (se) | rho_R (se) | rho_B (se) | D | N1 | N2 |\n|---|---|---|---:|---:|---:|---:|---:|---|---|")
    for d in R:
        if d["nulls"]: continue
        for t in sorted(d["types"], key=lambda t: -(t["rho_B"] - (t["rho_L"] + t["rho_R"]) / 2 if t["n1_test"] else -9)):
            if t["n1_flag"] or t["n2_flag"] or (t["n1_test"] and t["rho_B"] - (t["rho_L"] + t["rho_R"]) / 2 >= .3) or (t["n2_unl"]):
                print(f"| {d['layout']} | {d['text']} | {t['w']} | {t['n_mid']} | {t['rho_L']:.2f} ({t['se_L']:.2f}) | {t['rho_R']:.2f} ({t['se_R']:.2f}) | "
                      f"{t['rho_B']:.2f} ({t['se_B']:.2f}) | {t['D']:.2f} | {'flag' if t['n1_flag'] else 'test' if t['n1_test'] else '-'} | "
                      f"{'flag' if t['n2_flag'] else 'unl' if t['n2_unl'] else 'test' if t['n2_test'] else '-'} |")
    print("\n### Distribution over testable types (median and 10th-90th percentile)\n\n| Layout | Text | N1 testable | rho_L | rho_R | rho_B | N2 testable | D |\n|---|---|---:|---|---|---|---:|---|")
    q = lambda v: f"{statistics.median(v):.2f} ({sorted(v)[len(v) // 10]:.2f}-{sorted(v)[(9 * len(v)) // 10]:.2f})" if v else "-"
    for d in R:
        if d["nulls"] and "s1" not in d["text"] and "onthefly" not in d["text"]: continue
        a = [t for t in d["types"] if t["n1_test"]]; b = [t for t in d["types"] if t["n2_test"]]
        print(f"| {d['layout']} | {d['text']} | {len(a)} | {q([t['rho_L'] for t in a])} | {q([t['rho_R'] for t in a])} | {q([t['rho_B'] for t in a])} | {len(b)} | {q([t['D'] for t in b])} |")


if __name__ == "__main__":
    if sys.argv[5] == "--report": report(sys.argv[6]); sys.exit()
    T.mx.setup(sys.argv[1], sys.argv[4]); repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results" / "nulls"
    with open(sys.argv[5], "w") as fo:
        for lg, name, P, nulls in texts(repo, dl, rd):
            res, ntok = screen(P); pl = set(nulls)
            share = sum(w in pl for p in P for l in p["lines"] for w in l) / ntok if pl else 0.0
            fo.write(json.dumps(dict(layout=lg, text=name, tokens=ntok, null_share=share, nulls=[list(w) for w in nulls], types=res)) + "\n"); fo.flush()
            print(lg, name, ntok, f"{share:.3f}", "N1 flagged", sum(t["n1_flag"] for t in res), "N2 flagged", sum(t["n2_flag"] for t in res), file=sys.stderr, flush=True)
