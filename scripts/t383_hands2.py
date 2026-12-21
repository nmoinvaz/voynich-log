"""T383b rerun, exploratory (decided after T383b's controls failed). T383b's I(mark; hand | frame) is biased under page-label shuffles:
the hands use different words, so in the real labelling each frame sits mostly with one hand, while shuffled labels spread frames over
hands and raise the small-sample MI. The random-u Latin control came out at z -4.8 / -5.2 for that reason. Here: each slot's residual
(mark minus its frame's marked rate over the labelled pages) is summed per page. The statistic is sum over hands of (residual sum)^2 /
slots, and the null shuffles hand labels among pages. The positive control is planted on marks first shuffled within each frame
across the labelled pages; T383b planted on the real marks, where hand 3 is already low.
Usage: t383_hands2.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [NPERM]"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t383_context import CLASSES, LATIN  # noqa: E402
from t383_hands import folio_key, halves, headers, slots  # noqa: E402

NPERM = 2000


def test(T, lab, r, nperm):
    T = [t for t in T if t[2] in lab]; fr = collections.defaultdict(lambda: [0, 0])
    for f, m, pg in T: fr[f][0] += m; fr[f][1] += 1
    T = [t for t in T if 0 < fr[t[0]][0] < fr[t[0]][1]]
    res = collections.Counter(); n = collections.Counter(); exp = collections.Counter(); obs = collections.Counter()
    for f, m, pg in T: p = fr[f][0] / fr[f][1]; res[pg] += m - p; n[pg] += 1; exp[pg] += p; obs[pg] += m
    pages = sorted(n)

    def stat(lb):
        s, k = collections.Counter(), collections.Counter()
        for pg in pages: s[lb[pg]] += res[pg]; k[lb[pg]] += n[pg]
        return sum(s[h] ** 2 / k[h] for h in k if k[h])
    o = stat(lab); vals = [lab[p] for p in pages]; null = []
    for _ in range(nperm):
        v = vals[:]; r.shuffle(v); null.append(stat(dict(zip(pages, v))))
    oe = {}
    for h in sorted(set(vals)):
        e = sum(exp[p] for p in pages if lab[p] == h); oe[h] = sum(obs[p] for p in pages if lab[p] == h) / e if e else float("nan")
    return dict(z=(o - statistics.mean(null)) / (statistics.pstdev(null) or 1e-9), slots=len(T), pages=len(pages), oe=oe)


def shuffle_within_frame(T, pages, r):
    by = collections.defaultdict(list)
    for i, (f, m, pg) in enumerate(T):
        if pg in pages: by[f].append(i)
    out = list(T)
    for idx in by.values():
        ms = [T[i][1] for i in idx]; r.shuffle(ms)
        for i, m in zip(idx, ms): out[i] = (T[i][0], m, T[i][2])
    return out


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6])
    nperm = int(sys.argv[7]) if len(sys.argv) > 7 else NPERM; r = random.Random(38322)
    L = [l for l in lines(repo / src) if l[0] == "B"]; H = headers(repo / src)
    hand = {pg: H[pg].get("H") for pg in {l[1] for l in L} if H[pg].get("H") in ("2", "3", "5")}
    herb = {pg: h for pg, h in hand.items() if H[pg].get("I") == "H"}
    h2 = [pg for pg, h in hand.items() if h == "2"]; drift_all, drift_herb = halves(h2, folio_key), halves([p for p in h2 if p in herb], folio_key)
    B = pour(L, [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w])
    Bl = [(lg, pg, [tuple("V" if (g == "u" and r.random() < .5) else g for g in w) for w in ws], gaps, st, en) for lg, pg, ws, gaps, st, en in B]
    rows = []
    P = shuffle_within_frame(slots(L, CLASSES["plume"]), hand, r); rows.append(("control: plume shuffled within frame", "hands", test(P, hand, r, nperm)))
    P = [(f, 1 if (m == 0 and hand.get(pg) == "3" and r.random() < .15) else m, pg) for f, m, pg in P]
    rows.append(("control: shuffled, then +15% sh on hand 3", "hands", test(P, hand, r, nperm)))
    rows.append(("control: Latin, u/V at random", "hands", test(slots(Bl, LATIN["u"]), hand, r, nperm)))
    for cls, cm in CLASSES.items():
        T = slots(L, cm)
        for nm, lab in (("all B", hand), ("herbal B", herb), ("drift: hand 2 halves", drift_all), ("drift: hand 2 herbal halves", drift_herb)):
            rows.append((f"Voynich B {cls}", nm, test(T, lab, r, nperm)))
    md = [f"## T383b rerun, exploratory: residual sums per hand ({src})\n", "Statistic: sum over labels of (frame-residual sum)^2 / slots; null: "
          f"{nperm} shuffles of page labels. O/E: marked slots over the frame-rate expectation.\n",
          "| Text | Labels | Pages | Slots | z | O/E per label |", "|---|---|---:|---:|---:|---|"]
    for name, nm, v in rows:
        md.append(f"| {name} | {nm} | {v['pages']} | {v['slots']} | {v['z']:.1f} | " + " ".join(f"{h}:{x:.2f}" for h, x in v["oe"].items()) + " |")
    outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
