"""T379: lead-in strokes. After a pen jump, words start with y, s, d, t far more often than mid-line (T375), but swapping that glyph
for another does not make ordinary words. A scribe may instead add a lead-in stroke where the pen lands, so deleting the first glyph
would. Per glyph g: share of line-initial (not paragraph-initial) words starting with g whose rest (g deleted) is a word used mid-line,
against the same share for mid-line words starting with g (nested words are common, so this is the baseline); z against shuffling
line-initial and mid-line labels among g-initial tokens. End side for comparison: deleting the last glyph of line-final words.
Control: Latin poured into the Voynich lines, plain and with e (a letter that also starts mid-line words) prepended to line-initial words
at rate .5.
Usage: t379_lead_in.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [NPERM]"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

NPERM, DELTA, ZBAR, MINN = 1000, .10, 5., 30


def collect(L, side):
    """(glyph, rest after deletion, label): label 'edge' for line-initial (start) or line-final (end) words, 'mid' for words inside the line."""
    mid = collections.Counter(); T = []
    for lg, pg, ws, gaps, st, en in L:
        ws = [tuple(w) for w in ws]
        if len(ws) > 2: mid.update(ws[1:-1])
        for j, w in enumerate(ws):
            if len(w) < 2: continue
            g, rest = (w[0], w[1:]) if side == "start" else (w[-1], w[:-1])
            edge = (j == 0 and not st) if side == "start" else (j == len(ws) - 1 and not en)
            inner = 0 < j < len(ws) - 1 and not gaps[j] and (j + 1 >= len(ws) or not gaps[j + 1])
            if edge: T.append((g, rest, "edge"))
            elif inner: T.append((g, rest, "mid"))
    return T, mid


def test(T, mid, g, r, nperm):
    S = [(rest, lab) for x, rest, lab in T if x == g]; hit = [1 if mid[rest] else 0 for rest, _ in S]; lab = [l for _, l in S]
    ne = lab.count("edge")
    if ne < MINN or lab.count("mid") < MINN: return None
    f = lambda lb: statistics.mean(h for h, l in zip(hit, lb) if l == "edge") - statistics.mean(h for h, l in zip(hit, lb) if l == "mid")
    o = f(lab); null = []
    for _ in range(nperm):
        lb = lab[:]; r.shuffle(lb); null.append(f(lb))
    ae = statistics.mean(h for h, l in zip(hit, lab) if l == "edge")
    return dict(n=ne, edge=ae, mid=ae - o, d=o, z=(o - statistics.mean(null)) / (statistics.pstdev(null) or 1e-9))


def measure(L, r, nperm, side="start"):
    T, mid = collect(L, side); G = collections.Counter(x for x, _, lab in T if lab == "edge")
    return {g: m for g in sorted(G, key=lambda g: -G[g])[:12] if (m := test(T, mid, g, r, nperm))}


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6])
    nperm = int(sys.argv[7]) if len(sys.argv) > 7 else NPERM; r = random.Random(379); L = lines(repo / src)
    B = pour(L, [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]); P = []
    for lg, pg, ws, gaps, st, en in B:
        ws = [tuple(w) for w in ws]
        if ws and not st and r.random() < .5: ws[0] = ("e",) + ws[0]
        P.append((lg, pg, ws, gaps, st, en))
    rows = [("Latin in the Voynich's lines", "start", measure(B, r, nperm)), ("Latin, e added at line starts", "start", measure(P, r, nperm)),
            ("Voynich A+B", "start", measure(L, r, nperm)), ("Voynich A", "start", measure([l for l in L if l[0] == "A"], r, nperm)),
            ("Voynich B", "start", measure([l for l in L if l[0] == "B"], r, nperm)), ("Voynich A+B", "end", measure(L, r, nperm, "end"))]
    lead = lambda m: [g for g, v in m.items() if v["d"] >= DELTA and v["z"] >= ZBAR]
    ctl = not lead(rows[0][2]) and lead(rows[1][2]) == ["e"]
    md = [f"## T379: lead-in strokes at line starts ({src})\n", "Per glyph: words at the line edge starting (ending) with it whose rest, the glyph deleted, is a "
          f"word used mid-line, against mid-line words with the same glyph; z against shuffling the labels ({nperm} draws). Paragraph edges left out.\n",
          "| Text | Side | Glyph | Edge words | Rest is a mid-line word: edge | mid-line | Difference | z |", "|---|---|---|---:|---:|---:|---:|---:|"]
    for name, sd, m in rows:
        for g, v in m.items():
            md.append(f"| {name} | {sd} | `{g}` | {v['n']} | {v['edge']:.0%} | {v['mid']:.0%} | {v['d']:+.2f} | {v['z']:.1f} |")
    vl = lead(rows[2][2])
    verdict = ("control-failed: plain Latin shows a lead-in, or the planted e is not the only one" if not ctl else
               f"supported: lead-in glyphs {' '.join(vl)}" if vl else "refuted: no glyph at line starts deletes into ordinary words more than mid-line")
    md += ["", f"- Rule, fixed before the run: a lead-in glyph has >= {MINN} line-initial words, a difference >= {DELTA} and z >= {ZBAR}. Control: plain "
           "Latin shows none and the planted e is the only one. Voynich A+B start side decides; A, B and the end side are descriptive.", f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
