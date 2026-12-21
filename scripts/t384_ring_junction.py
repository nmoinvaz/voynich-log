"""T384c: does the junction hold in text written around a circle? Hand 4 wrote rings (Cc loci); turning the sheet at word gaps
would lift the pen and break the junction, as drawing gaps do (T328).
Per pair, PMI(e, f) from a junction table fitted on paragraph text of other hands; excess = mean PMI minus its exact within-page
shuffle expectation; ratio = excess(ring) / excess(straight, P and R lines of the same hand), page bootstrap interval.
Controls: hand-1 paragraph pages split into ring- and straight-sized sets (table fitted without hand 1); positive = 50% of the
ring-sized set's right glyphs shuffled within page.
Usage: t384_ring_junction.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [explore]  (explore scores the Voynich even if controls fail)"""
import collections, math, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

NBOOT, NCTL, K = 1000, 10, 5.


def loci(path):
    """(hand, type, page, [(e, f)]) per locus: in-line pairs with no <-> between the two words."""
    hdr, out = {}, []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h: hdr[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])); continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)([A-Z])(\w?)>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[6]).replace("<->", ".GAP.")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        prs, prev, gap = [], None, False
        for x in t.split("."):
            if x == "GAP": gap = True; continue
            if re.fullmatch(r"[a-z]+", x):
                g = vx.glyphs(x)
                if prev and not gap: prs.append((prev[-1], g[0]))
                prev, gap = g, False
            else: prev, gap = None, False
        out.append((hdr.get(m[1], {}).get("H"), m[4], m[1], prs))
    return out


def table(prs):
    ce = collections.Counter(e for e, _ in prs); cf = collections.Counter(f for _, f in prs); cef = collections.Counter(prs); n = len(prs); G = len(cf) + 1
    pf = lambda f: (cf[f] + 1) / (n + G)
    return lambda e, f: math.log(((cef[(e, f)] + K * pf(f)) / (ce[e] + K)) / pf(f))


def page_sums(by_page, pmi):
    """Per page: (sum of observed PMI - its within-page shuffle expectation, number of pairs)."""
    out = {}
    for pg, prs in by_page.items():
        if len(prs) < 2: continue
        E = [e for e, _ in prs]; F = collections.Counter(f for _, f in prs); n = len(prs)
        exp = sum(pmi(e, f) * c for e in E for f, c in F.items()) / n
        out[pg] = (sum(pmi(e, f) for e, f in prs) - exp, n)
    return out


def ratio(a, b, r, nboot=NBOOT):
    ex = lambda s, pgs: sum(s[p][0] for p in pgs) / max(sum(s[p][1] for p in pgs), 1)
    pa, pb = list(a), list(b); va, vb = ex(a, pa), ex(b, pb)
    bs = sorted(ex(a, [r.choice(pa) for _ in pa]) / (ex(b, [r.choice(pb) for _ in pb]) or 1e-9) for _ in range(nboot))
    return va, vb, va / (vb or 1e-9), bs[int(.025 * nboot)], bs[int(.975 * nboot) - 1], sum(s[1] for s in a.values()), sum(s[1] for s in b.values())


def group(rows):
    d = collections.defaultdict(list)
    for h, ty, pg, prs in rows: d[pg] += prs
    return d


def broken(by_page, share, r):
    out = {}
    for pg, prs in by_page.items():
        idx = [i for i in range(len(prs)) if r.random() < share]; fs = [prs[i][1] for i in idx]; r.shuffle(fs); new = list(prs)
        for i, f in zip(idx, fs): new[i] = (prs[i][0], f)
        out[pg] = new
    return out


if __name__ == "__main__":
    repo, src, outp = Path(sys.argv[1]).resolve(), sys.argv[5], Path(sys.argv[6]); r = random.Random(384)
    R = loci(repo / src); para = lambda hs: [x for x in R if x[0] in hs and x[1] == "P"]
    md = [f"## T384c: junction in ring text ({src})\n",
          "PMI from a junction table fitted on paragraph text of other hands; excess = mean PMI minus the exact within-page shuffle "
          f"expectation (nats per pair); ratio = ring / straight, {NBOOT} page bootstraps.\n", "### Controls: hand-1 paragraph pages\n",
          "| Split | Plain ratio (95%) | 50% broken ratio (95%) |", "|---|---|---|"]
    pmi1 = table([p for x in para({"2", "3", "5"}) for p in x[3]]); h1 = group(para({"1"})); n4r = sum(len(x[3]) for x in R if x[0] == "4" and x[1] == "C")
    n4s = sum(len(x[3]) for x in R if x[0] == "4" and x[1] in "PR"); pos = neg = 0
    for i in range(NCTL):
        pgs = sorted(h1); r.shuffle(pgs); A, B, na = {}, {}, 0
        for pg in pgs:
            if na < n4r: A[pg] = h1[pg]; na += len(h1[pg])
            elif sum(len(v) for v in B.values()) < n4s: B[pg] = h1[pg]
        sb = page_sums(B, pmi1); p0 = ratio(page_sums(A, pmi1), sb, r); p1 = ratio(page_sums(broken(A, .5, r), pmi1), sb, r)
        neg += not (p0[3] <= 1 <= p0[4]); pos += p1[4] < 1
        md.append(f"| {i + 1} | {p0[2]:.2f} ({p0[3]:.2f} to {p0[4]:.2f}) | {p1[2]:.2f} ({p1[3]:.2f} to {p1[4]:.2f}) |")
    ctl = pos >= 8 and neg <= 2
    md += ["", f"- Positive (broken upper bound < 1): {pos}/10; negative (plain interval excludes 1): {neg}/10. Controls {'pass' if ctl else 'FAIL'}.\n"]
    explore = len(sys.argv) > 7 and sys.argv[7] == "explore"
    if ctl or explore:
        if not ctl: md.append("**Exploratory: controls failed; scored for the record only.**\n")
        pmi = table([p for x in para({"1", "2", "3", "5"}) for p in x[3]])
        ring = page_sums(group([x for x in R if x[0] == "4" and x[1] == "C"]), pmi); st = page_sums(group([x for x in R if x[0] == "4" and x[1] in "PR"]), pmi)
        v = ratio(ring, st, r)
        pmi2 = table([p for x in para({"1", "3", "5"}) for p in x[3]])
        ring2 = page_sums(group([x for x in R if x[0] == "2" and x[1] == "C"]), pmi2)
        st2 = page_sums(group([x for x in R if x[0] == "2" and x[1] == "P" and x[2] in {y[2] for y in R if y[0] == "2" and y[1] == "C"}]), pmi2)
        w = ratio(ring2, st2, r) if ring2 and st2 else None
        md += ["### Voynich\n", "| Hand | Ring pairs | Straight pairs | Ring excess | Straight excess | Ratio (95%) |", "|---|---:|---:|---:|---:|---|",
               f"| 4 | {v[5]} | {v[6]} | {v[0]:.4f} | {v[1]:.4f} | {v[2]:.2f} ({v[3]:.2f} to {v[4]:.2f}) |"]
        if w: md.append(f"| 2 (descriptive, same pages) | {w[5]} | {w[6]} | {w[0]:.4f} | {w[1]:.4f} | {w[2]:.2f} ({w[3]:.2f} to {w[4]:.2f}) |")
        verdict = ("weaker in rings (this transcription)" if v[2] <= .6 and v[4] < .9 else "holds (this transcription)" if v[3] > .6 else "undecided")
        md += ["", "- Rule (posted on #28 before the run): weaker if ZL ratio <= .6 with upper bound < .9 and IT2a upper bound < 1; holds if "
               f"the lower bound > .6 in both; else undecided.", f"- This transcription: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
