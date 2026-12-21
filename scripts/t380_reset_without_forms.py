"""T380: is the line-break reset an artifact of positional forms? Structure item 4 says the junction (last glyph -> next first glyph)
stops at line breaks and plant stems, as a pen habit would. But T375/T377 found that ends before a pen jump are rewritten (r -> m)
and starts after one take other glyphs (y, s, d, t). Rewriting either side would hide a junction that the text itself carries across
the break. Test: the junction z across line breaks and stems using only pairs where neither side is a positional form (left not m,
right not y/s/d/t, fixed from T375), against in-line pairs on the same pages with the same restriction, matched in size (T328 method).
Control: Latin poured into the Voynich lines (the text runs on across breaks), plain and with line-final letters written M at rate .4.
Usage: t380_reset_without_forms.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [NREF]"""
import random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t328_gap_junction as J  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

TERM, START, NREF = {"m"}, {"y", "s", "d", "t"}, 100


def keep(p, term, start): return p[3] not in term and p[4] not in start


def compare(P, kind, term, start, r, nref):
    sel = [p for p in P if p[0] == kind and keep(p, term, start)]; pages = {p[1] for p in sel}
    pool = [p for p in P if p[0] == "space" and p[1] in pages and keep(p, term, start)]
    zk = J.z(sel, r); zs = sorted(J.z(J.matched(sel, pool, r), r) for _ in range(nref))
    return dict(n=len(sel), z=zk, s5=J.pct(zs, .05), s50=statistics.median(zs))


def measure(L, term, start, r, nref, kinds=("break", "gap")):
    P = J.pairs(L); out = {}
    for kind in kinds:
        if any(p[0] == kind for p in P):
            out[(kind, "all")] = compare(P, kind, set(), set(), r, nref); out[(kind, "unmarked")] = compare(P, kind, term, start, r, nref)
    return out


def call(m):
    a, u = m[("break", "all")], m[("break", "unmarked")]
    if u["s50"] < 4: return "undecided: in-line pairs of that size show no clear junction (no power)"
    if u["z"] >= 3 and u["z"] >= u["s5"]: return "supported: without positional forms the junction runs across line breaks; the reset was the forms"
    if u["z"] < 2: return "refuted: the junction stops at line breaks even where neither side is a positional form; the reset is the pen's"
    return "undecided"


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6])
    nref = int(sys.argv[7]) if len(sys.argv) > 7 else NREF; J.NPERM = 200; r = random.Random(380); L = J.lines(repo / src)
    B = pour(L, [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]); P = []
    for lg, pg, ws, gaps, st, en in B:
        ws = [list(w) for w in ws]
        if ws and r.random() < .4: ws[-1] = ws[-1][:-1] + ["M"]
        P.append((lg, pg, ws, gaps, st, en))
    rows = [("Latin in the Voynich's lines", "plain", measure(B, {"M"}, set(), r, nref, ("break",))),
            ("Latin, line-final letter written M", "planted", measure(P, {"M"}, set(), r, nref, ("break",)))]
    print(rows[0][0], {k: round(v["z"], 1) for k, v in rows[0][2].items()}, file=sys.stderr, flush=True)
    print(rows[1][0], {k: round(v["z"], 1) for k, v in rows[1][2].items()}, file=sys.stderr, flush=True)
    pl, pt = rows[0][2], rows[1][2]
    pa, pu = pt[("break", "all")], pt[("break", "unmarked")]
    ctl = pl[("break", "all")]["z"] >= 3 and pa["z"] < pa["s5"] and pu["z"] >= 3 and pu["z"] >= pu["s5"]
    rows += [("Voynich A+B", "v", measure(L, TERM, START, r, nref)), ("Voynich A", "x", measure([l for l in L if l[0] == "A"], TERM, START, r, nref)),
             ("Voynich B", "x", measure([l for l in L if l[0] == "B"], TERM, START, r, nref))]
    md = [f"## T380: is the line-break reset an artifact of positional forms? ({src})\n",
          f"Junction z (T328 method, {J.NPERM} permutations within page) across line breaks and stems; 'unmarked' keeps pairs whose left glyph is not "
          f"{sorted(TERM)} and right glyph not {sorted(START)} (Latin controls: not M). In-line pairs on the same pages with the same restriction, "
          f"matched in size, {nref} samples.\n", "| Text | Pairs | Kind | n | z | Matched in-line: 5th pct / median |", "|---|---|---|---:|---:|---:|"]
    for name, _, m in rows:
        for (kind, sel), v in m.items():
            md.append(f"| {name} | {sel} | {'line break' if kind == 'break' else 'plant stem'} | {v['n']} | {v['z']:.1f} | {v['s5']:.1f} / {v['s50']:.1f} |")
    v = rows[2][2]
    md += ["", "- Rule, fixed before the run: controls must show a plain Latin junction across breaks (z >= 3); with M planted, all pairs must fall "
           "below the matched in-line 5th percentile and the unmarked pairs must reach z >= 3 and that pair's own 5th percentile; else control-failed. Voynich A+B line breaks, unmarked pairs: undecided if matched in-line "
           "median z < 4; supported (the reset was the forms) if z >= 3 and >= the matched 5th percentile; refuted (the reset is the pen's) if z < 2; "
           "else undecided. Stems, A and B rows are descriptive.", f"- Verdict: {call(v) if ctl else 'control-failed'}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
