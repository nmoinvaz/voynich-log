"""T385a: recipe-list rhythm with i-stroke counts. Rules: nmoinvaz/voynich-log#29 pre-registration.
a1 separator: a short type (or the pooled <= 2-glyph class) recurring at regular short gaps inside paragraphs.
a2 i-runs as counts: run length k of the final i-run free of the stem and more varied in recipes (S-B) than in herbal B (H-B).
a3 counts next to the separator: the word after the unit is an i-word more than within-line shuffles give.
Usage: t385_a_lists.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t385_common as C  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t156_161 import apicius  # noqa: E402

NULL1, NSUB, NSH, NNULL3 = 500, 200, 500, 500
POOL = ("<=2 glyphs",)


def sect(P, sec, lang): return [p for p in P if p["sec"] == sec and p["lang"] == lang]


# ---------- a1 ----------
def units_of(paras, maxlen=3, mincount=40):
    c = collections.Counter(w for p in paras for l in p["lines"] for w in l)
    return sorted(w for w, k in c.items() if len(w) <= maxlen and k >= mincount)


def gap_stats(flat, units):
    """flat: list of paragraphs as word lists. Returns {unit: (n_gaps, cv, share_gap1, share_gap2_5)}."""
    S = {u: [0, 0.0, 0.0, 0, 0] for u in units + [POOL]}; uset = set(units)
    for ws in flat:
        last = {}
        for i, w in enumerate(ws):
            keys = ([w] if w in uset else []) + ([POOL] if len(w) <= 2 else [])
            for u in keys:
                if u in last:
                    gp = i - last[u]; s = S[u]; s[0] += 1; s[1] += gp; s[2] += gp * gp; s[3] += gp == 1; s[4] += 2 <= gp <= 5
                last[u] = i
    out = {}
    for u, (n, sg, sq, g1, g25) in S.items():
        if n < 2: out[u] = None; continue
        m = sg / n; sd = math.sqrt(max(sq / n - m * m, 0)); out[u] = (n, sd / m, g1 / n, g25 / n)
    return out


def a1(paras, r, nnull=NULL1):
    flat = [[w for l in p["lines"] for w in l] for p in paras]; units = units_of(paras); obs = gap_stats(flat, units)
    nul = collections.defaultdict(list)
    for _ in range(nnull):
        sh = [r.sample(ws, len(ws)) for ws in flat]
        for u, v in gap_stats(sh, units).items():
            if v: nul[u].append(v)
    rows = []
    for u in units + [POOL]:
        o = obs[u]
        if not o or len(nul[u]) < nnull // 2: continue
        zs = []
        for j in (1, 3):
            vals = [v[j] for v in nul[u]]; zs.append((o[j] - statistics.mean(vals)) / (statistics.pstdev(vals) or 1e-9))
        g1m = statistics.mean(v[2] for v in nul[u])
        listlike = zs[0] <= -3 and o[2] <= g1m and zs[1] >= 3
        rows.append(dict(unit=u if u == POOL else C.g(u), n=o[0], cv=o[1], cvz=zs[0], g1=o[2], g1null=g1m, g25=o[3], g25z=zs[1], listlike=listlike))
    return rows


def plant_list(paras, share, r):
    """Commonest <= 2-glyph type inserted after every 2 or 3 words over the first 60% of a share of the paragraphs."""
    c = collections.Counter(w for p in paras for l in p["lines"] for w in l if len(w) <= 2); sep = c.most_common(1)[0][0]
    out = []
    for p in paras:
        ws = [w for l in p["lines"] for w in l]
        if r.random() < share:
            cut = int(.6 * len(ws)); new, i = [], 0
            while i < cut:
                step = r.choice((2, 3)); new += ws[i:min(i + step, cut)]; i += step
                if i <= cut: new.append(sep)
            ws = new + ws[cut:]
        out.append(dict(p, lines=[ws]))
    return out, sep


def pour(paras, words):
    it = iter(words); out = []
    try:
        for p in paras: out.append(dict(p, lines=[[tuple(next(it)) for _ in l] for l in p["lines"]]))
    except StopIteration:
        pass
    return out


# ---------- a2 ----------
def iword(w):
    """(stem, k, final) or None; k = length of the i-run right before the last glyph, capped at 3."""
    if len(w) < 2 or w[-1] == "i" or w[-2] != "i": return None
    k = 0
    while k + 2 <= len(w) and w[-2 - k] == "i": k += 1
    return (w[:len(w) - 1 - k], min(k, 3), w[-1])


def itoks(paras): return [x for p in paras for l in p["lines"] for w in l for x in [iword(w)] if x]


def cond_mi(toks):
    """MI(stem; k | final) in bits and H(k | final); stems with < 3 tokens pooled."""
    sc = collections.Counter(s for s, _, _ in toks); n = len(toks); mi = hk = 0.0
    byf = collections.defaultdict(list)
    for s, k, f in toks: byf[f].append((s if sc[s] >= 3 else "<rare>", k))
    for f, xs in byf.items():
        m = len(xs); cs = collections.Counter(s for s, _ in xs); ck = collections.Counter(k for _, k in xs); cj = collections.Counter(xs)
        mi += m / n * sum(c / m * math.log2(c * m / (cs[s] * ck[k])) for (s, k), c in cj.items())
        hk += m / n * -sum(c / m * math.log2(c / m) for c in ck.values())
    return mi, hk


def dependence(toks, r, nsh=NSH):
    """Shuffling k within a final-glyph class keeps the stem and k margins, so only the joint counts are recounted."""
    mi, hk = cond_mi(toks); sc = collections.Counter(s for s, _, _ in toks); n = len(toks); byf = collections.defaultdict(lambda: ([], []))
    for s, k, f in toks: a, b = byf[f]; a.append(s if sc[s] >= 3 else "<rare>"); b.append(k)
    groups = [(st, list(ks), collections.Counter(st), collections.Counter(ks), len(st)) for st, ks in byf.values()]
    nul = []
    for _ in range(nsh):
        x = 0.0
        for st, ks, cs, ck, m in groups:
            r.shuffle(ks)
            x += sum(c * math.log2(c * m / (cs[s] * ck[k])) for (s, k), c in collections.Counter(zip(st, ks)).items()) / n
        nul.append(x)
    return (mi - statistics.mean(nul)) / hk if hk else float("nan"), hk


def a2_pair(rec, her, r, nsub=NSUB, nsh=NSH):
    """The larger side is subsampled to the smaller side's size (nsub draws, medians); roles are kept."""
    n = min(len(rec), len(her)); res = []
    for side in (rec, her):
        if len(side) == n: res.append(dependence(side, r, nsh)); continue
        ds, vs = [], []
        for _ in range(nsub):
            d, v = dependence(r.sample(side, n), r, nsh); ds.append(d); vs.append(v)
        res.append((statistics.median(ds), statistics.median(vs)))
    return res[0][0], res[0][1], res[1][0], res[1][1]


def a2_verdict(ds, vs, dh, vh):
    if ds <= .5 * dh and vs >= vh + .10: return "count-like"
    if ds >= .8 * dh or vs - vh < .03: return "refuted"
    return "undecided"


def plant_counts(toks, share, r):
    return [(s, r.choices((1, 2, 3), (.4, .4, .2))[0], f) if r.random() < share else (s, k, f) for s, k, f in toks]


# ---------- a3 ----------
def a3(paras, unit, r, nnull=NNULL3):
    is_u = (lambda w: len(w) <= 2) if unit == POOL else (lambda w: w == unit)
    lines = [l for p in paras for l in p["lines"]]

    def count(ls): return sum(1 for l in ls for a, b in zip(l, l[1:]) if is_u(a) and iword(b))
    o = count(lines); nul = [count([r.sample(l, len(l)) for l in lines]) for _ in range(nnull)]; e = statistics.mean(nul)
    return o, e, o / e if e else float("nan"), (1 + sum(x >= o for x in nul)) / (nnull + 1)


def run(repo, bib, dl, name, md, verdicts):
    r = random.Random(385); P = C.paragraphs(C.path_of(repo, name))
    SB, HB, BB = sect(P, "S", "B"), sect(P, "H", "B"), sect(P, "B", "B")
    md += [f"## {name}\n", f"S-B {len(SB)} paragraphs, {sum(len(l) for p in SB for l in p['lines']):,} tokens; H-B {len(HB)}, "
           f"{sum(len(l) for p in HB for l in p['lines']):,}; B-B {len(BB)}, {sum(len(l) for p in BB for l in p['lines']):,}.\n"]
    # a1 controls first
    lat = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]
    api = [w for p in apicius(dl) for w in p]
    pl50, sep = plant_list(SB, .5, random.Random(1)); pl25, _ = plant_list(SB, .25, random.Random(2))
    texts = [("Control +: S-B with planted list, 50% of paragraphs", pl50, "pos"), ("Control +: planted list, 25% (power)", pl25, "info"),
             ("Control -: Latin Bible poured into S-B", pour(SB, lat[5000:]), "neg"), ("Exploratory: Apicius poured into S-B", pour(SB, api), "info"),
             ("Voynich S-B (recipes)", SB, "v"), ("Exploratory: Voynich H-B", HB, "info"), ("Exploratory: Voynich B-B", BB, "info")]
    md += [f"### a1: separator rhythm (planted separator `{C.g(sep)}`)\n",
           "| Text | Units tested | List-like units (gaps, CV z, gap-1 share vs null, gaps 2-5 z) |", "|---|---:|---|"]
    res = {}
    for nm, ps, role in texts:
        rows = a1(ps, r); ll = [x for x in rows if x["listlike"]]; res[role if role != "info" else nm] = (rows, ll)
        cell = "; ".join(f"`{x['unit']}` {x['n']}, {x['cvz']:+.1f}, {x['g1']:.2f}/{x['g1null']:.2f}, {x['g25z']:+.1f}" for x in ll) or "none"
        md.append(f"| {nm} | {len(rows)} | {cell} |"); print(md[-1], file=sys.stderr, flush=True)
    pos_ok = any(x["unit"] == C.g(sep) for x in res["pos"][1]); neg_ok = not res["neg"][1]
    md += ["", f"- Positive control (planted separator flagged): {'pass' if pos_ok else 'FAIL'}. Negative control (Latin flags nothing): {'pass' if neg_ok else 'FAIL'}."]
    vr = res["v"]; md.append("- Voynich S-B, closest units by CV z: " + ", ".join(
        f"`{x['unit']}` (CV z {x['cvz']:+.1f}, gaps 2-5 z {x['g25z']:+.1f}, gap-1 {x['g1']:.2f} vs {x['g1null']:.2f})" for x in sorted(vr[0], key=lambda x: x["cvz"])[:4]) + "\n")
    verdicts["a1"].append((name, pos_ok and neg_ok, bool(vr[1]), [x["unit"] for x in vr[1]]))
    # a2
    ts, th = itoks(SB), itoks(HB)
    md += ["### a2: i-runs as counts\n", f"i-tokens: S-B {len(ts):,}, H-B {len(th):,}, B-B {len(itoks(BB)):,}. k distribution S-B "
           + ", ".join(f"{k}: {v / len(ts):.2f}" for k, v in sorted(collections.Counter(k for _, k, _ in ts).items())) + "; H-B "
           + ", ".join(f"{k}: {v / len(th):.2f}" for k, v in sorted(collections.Counter(k for _, k, _ in th).items())) + ".\n",
           "| Comparison | 'Recipe' dependence | 'Herbal' dependence | Ratio | 'Recipe' H(k given final) | 'Herbal' H(k given final) | Gain (bits) | Outcome |",
           "|---|---:|---:|---:|---:|---:|---:|---|"]
    pages = sorted({p["page"] for p in SB}, key=lambda x: (int(''.join(c for c in x[1:] if c.isdigit())), x))
    half = {pg: i % 2 for i, pg in enumerate(pages)}
    h0 = itoks([p for p in SB if half[p["page"]] == 0]); h1 = itoks([p for p in SB if half[p["page"]] == 1])
    rec_neg, her_neg = (h0, h1) if len(h0) >= len(h1) else (h1, h0)
    cases = [("Control +: S-B with 30% of k redrawn vs H-B", plant_counts(ts, .3, random.Random(3)), th, "pos"),
             ("Control -: S-B alternate pages vs the other half", rec_neg, her_neg, "neg"), ("Voynich S-B vs H-B", ts, th, "v"),
             ("Exploratory: S-B vs B-B", ts, itoks(BB), "info")]
    out2 = {}
    for nm, a, b, role in cases:
        ds, vs, dh, vh = a2_pair(a, b, r); oc = a2_verdict(ds, vs, dh, vh); out2[role] = oc
        md.append(f"| {nm} | {ds:.3f} | {dh:.3f} | {ds / dh if dh else float('nan'):.2f} | {vs:.3f} | {vh:.3f} | {vs - vh:+.3f} | {oc} |")
        print(md[-1], file=sys.stderr, flush=True)
    md += ["", f"- Positive control count-like: {'pass' if out2['pos'] == 'count-like' else 'FAIL'}; negative control not count-like: "
           f"{'pass' if out2['neg'] != 'count-like' else 'FAIL'}.\n"]
    verdicts["a2"].append((name, out2["pos"] == "count-like" and out2["neg"] != "count-like", out2["v"]))
    # a3
    unit = next((x["unit"] for x in sorted(vr[1], key=lambda x: x["cvz"])), None)
    u = POOL if unit in (None, POOL) else tuple(C.vx.glyphs(unit)); expl = unit is None
    md += ["### a3: i-word right after the unit" + (" (exploratory: a1 flagged nothing, pooled <= 2-glyph class)" if expl else f" (`{unit}`)") + "\n",
           "| Section | Unit then i-word | Expected (within-line shuffles) | O/E | p |", "|---|---:|---:|---:|---:|"]
    o3 = {}
    for nm, ps in (("S-B", SB), ("H-B", HB), ("B-B (exploratory)", BB)):
        o, e, oe, p = a3(ps, u, r); o3[nm] = (oe, p); md.append(f"| {nm} | {o} | {e:.1f} | {oe:.2f} | {p:.4f} |")
    sup3 = o3["S-B"][0] >= 1.3 and o3["S-B"][1] < .01 and o3["S-B"][0] > o3["H-B"][0]
    verdicts["a3"].append((name, expl, sup3, o3["S-B"], o3["H-B"])); md.append("")


if __name__ == "__main__":
    repo, bib, dl, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    md = ["# T385a: recipe-list rhythm with i-stroke counts\n", "Rules fixed in nmoinvaz/voynich-log#29 before the run.\n"]
    V = {"a1": [], "a2": [], "a3": []}
    for name in ("ZL", "IT2a"): run(repo, bib, dl, name, md, V)
    md.append("## Verdicts\n")
    c1 = all(v[1] for v in V["a1"]); s1 = [v[2] for v in V["a1"]]
    md.append("- a1: " + ("control-failed" if not c1 else "supported" if all(s1) else "refuted" if not any(s1) else "undecided")
              + " (" + "; ".join(f"{n}: controls {'pass' if ok else 'FAIL'}, list-like units {u or 'none'}" for n, ok, _, u in V["a1"]) + ")")
    c2 = all(v[1] for v in V["a2"]); o2 = [v[2] for v in V["a2"]]
    md.append("- a2: " + ("control-failed" if not c2 else "supported" if all(o == "count-like" for o in o2) else "refuted" if all(o == "refuted" for o in o2) else "undecided")
              + " (" + "; ".join(f"{n}: {o}" for n, _, o in V["a2"]) + ")")
    md.append("- a3: " + ("exploratory, " if any(v[1] for v in V["a3"]) else "") + ("supported" if all(v[2] for v in V["a3"]) else "not supported")
              + " (" + "; ".join(f"{n}: S-B O/E {s[0]:.2f} p {s[1]:.4f}, H-B {h[0]:.2f}" for n, _, _, s, h in V["a3"]) + ")\n")
    outp.write_text("\n".join(md)); print("\n".join(md))
