"""T385b: are pharma-page label words (jar and fragment labels, loci Lc/Lf) named again in the recipe paragraphs (S-B) more than in
herbal B paragraphs (H-B), against non-label types matched by count in the rest of the text and glyph length? Rules: nmoinvaz/voynich-log#29.
Usage: t385_b_jars.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t385_common as C  # noqa: E402

NDRAW, NSET, NPSEUDO = 200, 2000, 200


def band(n, ln):
    a = 0 if n == 1 else 1 if n <= 3 else 2 if n <= 9 else 3 if n <= 29 else 4
    return a, min(max(ln, 3), 7)


def toks(ps): return [w for p in ps for l in p["lines"] for w in l]


def presence(S, size, r, ndraw=NDRAW):
    """Fraction of random S paragraph samples (drawn until >= size tokens) that contain each type."""
    f = collections.Counter()
    for _ in range(ndraw):
        order = r.sample(range(len(S)), len(S)); seen, n = set(), 0
        for i in order:
            for l in S[i]["lines"]: seen.update(l); n += len(l)
            if n >= size: break
        f.update(seen)
    return {w: c / ndraw for w, c in f.items()}


def score(W, fs, h): return sum(fs.get(w, 0) - (w in h) for w in W) / len(W)


def matched_sets(W, strata, key, r, nset):
    out = []
    for _ in range(nset):
        out.append([r.choice(strata[key[w]]) for w in W if strata.get(key[w])])
    return out


def evaluate(S, T, rest, labels, pool_types, r, pseudo_pool=None, extra=None):
    """Returns dict with d_label, baseline median, effect, p, n eligible, and pseudo-label results."""
    rc = collections.Counter(toks(rest)); allt = collections.Counter(toks(S) + toks(T) + toks(rest))
    elig = sorted(w for w in labels if rc[w] >= 1); key = {w: band(rc[w], len(w)) + ((extra(w),) if extra else ()) for w in set(elig) | set(pool_types) | set(pseudo_pool or [])}
    strata = collections.defaultdict(list)
    for w in sorted(pool_types):
        if rc[w] >= 1 and w not in labels: strata[key[w]].append(w)
    fs = presence(S, len(toks(T)), r); h = set(toks(T))
    dl = score(elig, fs, h); base = [score(s, fs, h) for s in matched_sets(elig, strata, key, r, NSET)]; med = statistics.median(base)
    out = dict(n=len(elig), d=dl, med=med, eff=dl - med, p=sum(b >= dl for b in base) / len(base), plow=sum(b <= dl for b in base) / len(base),
               sl=sum(fs.get(w, 0) for w in elig) / len(elig), hl=sum(w in h for w in elig) / len(elig))
    if pseudo_pool is not None:
        ps = collections.defaultdict(list)
        for w in sorted(pseudo_pool):
            if rc[w] >= 1 and w not in labels: ps[key[w]].append(w)
        effs, ds = [], []
        for s in matched_sets(elig, ps, key, r, NPSEUDO):
            d = score(s, fs, h); ds.append(d); effs.append((d - med, sum(b >= d for b in base) / len(base)))
        effs.sort(); m = effs[len(effs) // 2]
        out.update(pseudo_eff=m[0], pseudo_p=m[1], pseudo_bar=sum(e >= .10 and p < .01 for e, p in effs) / len(effs),
                   label_vs_pseudo_p=sum(d >= dl for d in ds) / len(ds), pseudo_n=statistics.mean(len(s) for s in matched_sets(elig, ps, key, r, 20)))
    return out


def verdict(x):
    if x["eff"] >= .10 and x["p"] < .01: return "supported"
    if x["eff"] < .03 or x["p"] >= .2: return "refuted"
    return "undecided"


def run(repo, name, md, V):
    r = random.Random(3852); P = C.paragraphs(C.path_of(repo, name)); L = C.labels(C.path_of(repo, name))
    SB = [p for p in P if p["sec"] == "S" and p["lang"] == "B"]; HB = [p for p in P if p["sec"] == "H" and p["lang"] == "B"]
    BB = [p for p in P if p["sec"] == "B" and p["lang"] == "B"]; PP = [p for p in P if p["sec"] == "P"]
    rest = [p for p in P if not ((p["sec"] in "SH" and p["lang"] == "B") or p["sec"] == "P")]
    labels = {w for pg, sec, lg, t, w in L if sec == "P" and t in ("Lc", "Lf")}
    pool = set(toks(P)); pseudo = set(toks(PP))
    rc = collections.Counter(toks(rest)); elig = [w for w in labels if rc[w] >= 1]
    # positive control: half the eligible label types inserted once into a random S-B paragraph
    rp = random.Random(7); SBp = [dict(p, lines=[list(l) for l in p["lines"]]) for p in SB]
    for w in sorted(elig):
        if rp.random() < .5:
            p = rp.choice(SBp); l = rp.choice(p["lines"]); l.insert(rp.randrange(len(l) + 1), w)
    def dosed(k, seed):
        q = random.Random(seed); out = [dict(p, lines=[list(l) for l in p["lines"]]) for p in SB]
        for w in sorted(elig):
            for _ in range(k):
                p = q.choice(out); l = q.choice(p["lines"]); l.insert(q.randrange(len(l) + 1), w)
        return out
    lc = {w for pg, sec, lg, t, w in L if sec == "P" and t == "Lc"}; lf = {w for pg, sec, lg, t, w in L if sec == "P" and t == "Lf"}
    rows = [("Control +: S-B with half the label types inserted once, vs H-B", evaluate(SBp, HB, rest, labels, pool, r), "pos"),
            ("Post hoc power row: every label type inserted once", evaluate(dosed(1, 8), HB, rest, labels, pool, r), "info"),
            ("Post hoc power row: every label type inserted twice", evaluate(dosed(2, 9), HB, rest, labels, pool, r), "info"),
            ("Voynich S-B vs H-B (with negative control: pharma-paragraph pseudo-labels)", evaluate(SB, HB, rest, labels, pool, r, pseudo), "v"),
            ("Exploratory: S-B vs B-B", evaluate(SB, BB, rest, labels, pool, r), "info"),
            ("Exploratory: container labels (Lc) only, S-B vs H-B", evaluate(SB, HB, rest, lc, pool, r), "info"),
            ("Exploratory: fragment labels (Lf) only, S-B vs H-B", evaluate(SB, HB, rest, lf, pool, r), "info")]
    md += [f"## {name}\n", f"Pharma label types {len(labels)} (Lc + Lf), eligible (>= 1 token in the rest) {len(elig)}. Tokens: S-B {len(toks(SB)):,}, "
           f"H-B {len(toks(HB)):,}, B-B {len(toks(BB)):,}, rest {len(toks(rest)):,}, pharma paragraphs {len(toks(PP)):,}.\n",
           "| Comparison | Eligible labels | Labels present in S-B sample | in H-B | d label | d baseline (median) | Effect (points) | p (labels higher) | p (labels lower) | Outcome |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    out = {}
    for nm, x, role in rows:
        out[role] = x; md.append(f"| {nm} | {x['n']} | {x['sl']:.3f} | {x['hl']:.3f} | {x['d']:+.3f} | {x['med']:+.3f} | {100 * x['eff']:+.1f} | {x['p']:.4f} | {x['plow']:.4f} | {verdict(x)} |")
    v = out["v"]
    md += ["", f"- Negative control (pharma-paragraph pseudo-labels, {NPSEUDO} matched sets, mean {v['pseudo_n']:.0f} types): median effect {100 * v['pseudo_eff']:+.1f} points "
           f"(p {v['pseudo_p']:.4f}); share of sets reaching the bar {v['pseudo_bar']:.2f}. Labels vs pseudo-labels: p {v['label_vs_pseudo_p']:.3f} (exploratory).",
           f"- Positive control: {'pass' if verdict(out['pos']) == 'supported' else 'FAIL'}. Negative control below the bar: {'pass' if v['pseudo_bar'] < .5 else 'FAIL (baseline confounded)'}.\n"]
    V.append((name, verdict(out["pos"]) == "supported", v["pseudo_bar"] < .5, verdict(v), v))


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); md = ["# T385b: jar labels named again in recipes\n",
        "Rules fixed in nmoinvaz/voynich-log#29 before the run. d = share of eligible types present in an S-B sample of the comparison's size "
        f"({NDRAW} paragraph draws) minus the share present in the comparison section. Baseline: {NSET} sets of non-label paragraph types matched by "
        "rest count (1, 2-3, 4-9, 10-29, 30+) and glyph length (<= 3, 4, 5, 6, 7+). p = share of baseline sets with d >= the label d.\n"]; V = []
    for name in ("ZL", "IT2a"): run(repo, name, md, V)
    ctl = all(v[1] for v in V); neg = all(v[2] for v in V); vs = [v[3] for v in V]
    verdict_all = ("control-failed" if not ctl else "supported" if all(x == "supported" for x in vs) and neg else
                   "refuted" if all(x == "refuted" for x in vs) else "undecided")
    md += ["## Verdict\n", f"- {verdict_all} (" + "; ".join(f"{n}: {o}, effect {100 * v['eff']:+.1f} points, p {v['p']:.4f}" for n, _, _, o, v in V) + ")\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
