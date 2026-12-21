"""T376: first-line display forms. Paragraph first lines use the gallows p and f (and pedestalled cph, cfh) far more than other lines.
If they are display shapes of ordinary glyphs, as decorated letters were in the period, swapping one back turns first-line words into
words used in the body lines, and one partner beats all others.
Per display glyph g: for first-line words containing g, the share attested in body lines as written and after replacing every g by x,
for every other glyph x. Rule: g is a display form of x* if the share after the swap to x* is >= .5, beats the second-best partner by
>= .15 and the written form by >= .15. Control: Latin poured into the Voynich lines with c written K in paragraph first lines (rate .8).
Usage: t376_display_forms.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

DISPLAY, SHARE, LEAD = ("p", "f", "cph", "cfh"), .5, .15


def split(L):
    first, body = [], collections.Counter()
    for lg, pg, ws, gaps, st, en in L:
        ws = [tuple(w) for w in ws]
        if st: first += ws
        else: body.update(ws)
    return first, body


def swaps(L, g):
    first, body = split(L); W = [w for w in first if g in w]; G = sorted({x for w in body for x in w} - {g})
    sw = lambda w, x: tuple(x if y == g else y for y in w)
    res = sorted(((sum(1 for w in W if body[sw(w, x)]) / max(len(W), 1), x) for x in G), reverse=True)
    return len(W), sum(1 for w in W if body[w]) / max(len(W), 1), res


def call(n, written, res):
    (s1, x1), (s2, _) = res[0], res[1]
    return x1 if n >= 30 and s1 >= SHARE and s1 - s2 >= LEAD and s1 - written >= LEAD else None


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6]); r = random.Random(376)
    L = lines(repo / src); B = pour(L, [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]); P = []
    for lg, pg, ws, gaps, st, en in B:
        ws = [tuple(w) for w in ws]
        if st: ws = [tuple("K" if y == "c" and r.random() < .8 else y for y in w) for w in ws]
        P.append((lg, pg, ws, gaps, st, en))
    n, wr, res = swaps(P, "K"); ctl = call(n, wr, res) == "c"
    md = [f"## T376: first-line display forms ({src})\n", "| Text | Glyph | First-line words with it | In body lines as written | Best swap (share) | Second | Display form of |",
          "|---|---|---:|---:|---|---|---|", f"| Latin, c planted as K | `K` | {n} | {wr:.0%} | `{res[0][1]}` ({res[0][0]:.0%}) | `{res[1][1]}` ({res[1][0]:.0%}) | {call(n, wr, res) or '—'} |"]
    found = {}
    for layout, LL in (("A+B", L), ("A", [l for l in L if l[0] == "A"]), ("B", [l for l in L if l[0] == "B"])):
        for g in DISPLAY:
            n, wr, res = swaps(LL, g); x = call(n, wr, res)
            if layout == "A+B": found[g] = x
            md.append(f"| Voynich {layout} | `{g}` | {n} | {wr:.0%} | `{res[0][1]}` ({res[0][0]:.0%}) | `{res[1][1]}` ({res[1][0]:.0%}) | {('`' + x + '`') if x else '—'} |")
    hits = {g: x for g, x in found.items() if x}
    verdict = ("control-failed: the planted K is not recovered" if not ctl else
               f"supported: display forms {', '.join(f'{g} = {x}' for g, x in hits.items())}" if hits else "refuted: no display glyph swaps back to one partner")
    md += ["", f"- Rule, fixed before the run: g is a display form of x if, over first-line words containing g (>= 30), the share attested in body "
           f"lines after replacing g by x is >= {SHARE}, beats the next partner by >= {LEAD} and the written form by >= {LEAD}; the planted control "
           "must recover K = c. Voynich A+B decides; A and B rows are descriptive.", f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
