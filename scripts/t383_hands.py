"""T383b: is the mark a scribe's habit? Lisa Fagin Davis's hands 2, 3 and 5 all write Currier B. If a mark is a flourish left to the
hand, scribes copying the same word mark it at different rates; if it is spelled by the word (or by a key), they agree.
Per class (as T383a): I(mark; hand | frame) over B slot tokens, z against permuting hand labels among pages (whole pages move, so
each page's mix stays together). Also on herbal B pages alone (section held fixed).
Drift control: hand 2's pages split into two halves in book order, labelled as two hands; the same for its herbal pages.
Positive control: in the Voynich, ch written sh at rate .15 on hand-3 pages. Negative control: Latin Bible poured into the same
lines with u written V at random.
Usage: t383_hands.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md OUT.json [NPERM]"""
import collections, json, math, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t383_context import CLASSES, LATIN  # noqa: E402

NPERM, ZBAR, ZHERB = 1000, 5., 3.


def headers(path):
    out = {}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*<!(.*)>", raw)
        if h: out[h[1]] = dict(re.findall(r"\$(\w)=(\S+)", h[2]))
    return out


def slots(L, cmap):
    """(frame, mark, page) per slot."""
    T = []
    for lg, pg, ws, gaps, st, en in L:
        for w in ws:
            norm = tuple(cmap[g][0] if g in cmap else g for g in w)
            T += [((norm, s), cmap[g][1], pg) for s, g in enumerate(w) if g in cmap]
    return T


def cmi(T, lab):
    n = collections.Counter(); nf = collections.Counter(); nfc = collections.Counter(); nfm = collections.Counter(); N = 0
    for f, m, pg in T:
        c = lab.get(pg)
        if c is None: continue
        N += 1; n[(f, c, m)] += 1; nf[f] += 1; nfc[(f, c)] += 1; nfm[(f, m)] += 1
    return sum(k / N * math.log(k * nf[f] / (nfc[(f, c)] * nfm[(f, m)])) for (f, c, m), k in n.items()) if N else 0.


def rates(T, lab):
    """Per label: marked / expected from the frame's rate over all labelled pages."""
    fr = collections.defaultdict(lambda: [0, 0])
    for f, m, pg in T:
        if pg in lab: fr[f][0] += m; fr[f][1] += 1
    o, e, n = collections.Counter(), collections.Counter(), collections.Counter()
    for f, m, pg in T:
        if pg in lab and 0 < fr[f][0] < fr[f][1]: c = lab[pg]; o[c] += m; e[c] += fr[f][0] / fr[f][1]; n[c] += 1
    return {c: dict(n=n[c], oe=o[c] / e[c] if e[c] else float("nan")) for c in n}


def test(T, lab, r, nperm):
    mixed = {f for f, m, _ in T if m} & {f for f, m, _ in T if not m}
    T = [t for t in T if t[0] in mixed and t[2] in lab]
    o = cmi(T, lab); pages = sorted(lab); vals = [lab[p] for p in pages]; null = []
    for _ in range(nperm):
        v = vals[:]; r.shuffle(v); null.append(cmi(T, dict(zip(pages, v))))
    return dict(z=(o - statistics.mean(null)) / (statistics.pstdev(null) or 1e-9), tokens=len(T), pages=len(pages), rates=rates(T, lab))


def halves(pages, order):
    p = sorted(pages, key=order); k = len(p) // 2
    return {x: ("early" if i < k else "late") for i, x in enumerate(p)}


def folio_key(pg):
    m = re.match(r"f(\d+)([rv])(\d?)", pg); return (int(m[1]), m[2] == "v", int(m[3] or 0))


if __name__ == "__main__":
    repo, bib, src, outp, outj = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6]), Path(sys.argv[7])
    nperm = int(sys.argv[8]) if len(sys.argv) > 8 else NPERM; r = random.Random(3832)
    L = [l for l in lines(repo / src) if l[0] == "B"]; H = headers(repo / src)
    hand = {pg: H[pg].get("H") for pg in {l[1] for l in L} if H[pg].get("H") in ("2", "3", "5")}
    herb = {pg: h for pg, h in hand.items() if H[pg].get("I") == "H"}
    h2 = [pg for pg, h in hand.items() if h == "2"]; h2h = [pg for pg in h2 if pg in herb]
    drift_all, drift_herb = halves(h2, folio_key), halves(h2h, folio_key)
    Lp = []
    for lg, pg, ws, gaps, st, en in L:
        ws = [tuple("sh" if (g == "ch" and hand.get(pg) == "3" and r.random() < .15) else g for g in w) for w in ws]; Lp.append((lg, pg, ws, gaps, st, en))
    B = pour(L, [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]); Bl = []
    for lg, pg, ws, gaps, st, en in B:
        Bl.append((lg, pg, [tuple("V" if (g == "u" and r.random() < .5) else g for g in w) for w in ws], gaps, st, en))
    R = {"controls": {}, "voynich": {}}
    R["controls"]["planted_hand3_plume"] = test(slots(Lp, CLASSES["plume"]), hand, r, nperm)
    R["controls"]["latin_random_u"] = test(slots(Bl, LATIN["u"]), hand, r, nperm)
    for cls, cm in CLASSES.items():
        T = slots(L, cm)
        R["voynich"][cls] = dict(all=test(T, hand, r, nperm), herbal=test(T, herb, r, nperm),
                                 drift_all=test(T, drift_all, r, nperm), drift_herbal=test(T, drift_herb, r, nperm))
        print("done", cls, flush=True)
    ok = R["controls"]["planted_hand3_plume"]["z"] >= ZBAR and R["controls"]["latin_random_u"]["z"] < ZBAR
    R["ok"] = ok; outj.write_text(json.dumps(R, indent=1))
    f = lambda d: " ".join(f"{h}:{v['oe']:.2f}" for h, v in sorted(d["rates"].items()))
    md = [f"## T383b: marks by scribe within Currier B ({src})\n",
          f"Hands 2, 3, 5 (Davis, $H) on B pages: {sum(1 for h in hand.values() if h == '2')}/{sum(1 for h in hand.values() if h == '3')}/"
          f"{sum(1 for h in hand.values() if h == '5')} pages; herbal B: {sum(1 for h in herb.values() if h == '2')}/{sum(1 for h in herb.values() if h == '3')}/"
          f"{sum(1 for h in herb.values() if h == '5')}. z of I(mark; hand | frame), mixed frames only, against {nperm} permutations of page labels. "
          "O/E: marked slots over the frame-rate expectation per label.\n",
          "| Text | Class | Labels | Pages | Slots | z | O/E per label |", "|---|---|---|---:|---:|---:|---|"]
    for k, v in R["controls"].items(): md.append(f"| control: {k} | {'plume' if 'plume' in k else 'u'} | hands | {v['pages']} | {v['tokens']} | {v['z']:.1f} | {f(v)} |")
    for cls, d in R["voynich"].items():
        for k, v in d.items(): md.append(f"| Voynich B | {cls} | {k} | {v['pages']} | {v['tokens']} | {v['z']:.1f} | {f(v)} |")
    md += ["", f"- Controls pass: {ok} (planted hand-3 plume z >= {ZBAR:.0f}; random Latin u/V z < {ZBAR:.0f}).",
           f"- Rule, fixed before the run: a class is marked by scribe habit if z >= {ZBAR:.0f} on all B pages and z >= {ZHERB:.0f} on herbal B pages, "
           f"in both transcriptions, while the drift split of hand 2's pages (all, herbal) stays under {ZBAR:.0f}. If the drift split also reaches "
           f"{ZBAR:.0f}, the class is undecided (book order alone does it). Cross-transcription verdict in t383b.md.\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
