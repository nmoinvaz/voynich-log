"""T419d2 (exploratory, written after seeing T419d): does T419d's length trade-off survive when the word's start is held fixed?
Worry: in T419d's M1 the stratum fixes the body's last glyph but not whether that glyph also opens the word, and a word's first
glyph behaves apart from the rest (STRUCTURE item 3): word-first d takes -aiin (daiin) while a d after a body takes -y (chedy). The
trade-off could then be a position rule, not a budget. Checks, same Delta and z as T419d (200 shuffles):
 M1a: bodies of 2+ units only, stratum (page, body's last glyph).
 M1b: stratum (page, body's first glyph, body's last glyph), all bodies with 2+ units.
 M2b: i-runs and e-runs with stratum (page, word's first glyph, glyph before the run, glyph after the run), runs not at the word's
 start.
Natural texts poured into the same lines, as in T419d.
Usage: t419d2_budget_checks.py REPO BIBLES WORK DL OUT.md"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t392_cv_language import norm  # noqa: E402
from t412b_run_lengths import runs  # noqa: E402
from t419b_paradigms import FILES, G, split_nat, split_voy  # noqa: E402
from t419d_length_budget import corr, nat_double, test  # noqa: E402

SEED = 41942


def m1(L, split, units, first):
    out = []
    for lg, pg, ws, gaps, st, en in L:
        for w in ws:
            b, c = split(w)
            if c == "-": continue
            bu, cu = units(b), units(c)
            if len(bu) < 2: continue
            out.append((pg, (bu[0], bu[-1]) if first else bu[-1], len(bu), len(cu)))
    return out


def m2(L, g):
    out = []
    for pg, fr, ln, *_ in runs(L, g):
        i = fr.index("#")
        if i == 0: continue
        out.append((pg, (fr[0], fr[i - 1], fr[i + 1] if i + 1 < len(fr) else "$"), len(fr) - 1, ln))
    return out


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    LS = {k: lines(repo / f) for k, f in FILES.items()}
    nat = {lang: [w for w in (norm(x) for x in bible_u(bib, lang)) if w] for lang in ("Latin", "Italian", "German")}
    md = ["## T419d2 (exploratory): the length trade-off with the word's start held fixed\n",
          "| Cell | Measure | Text | Tokens | Raw r | Delta | z |", "|---|---|---|---:|---:|---:|---:|"]
    for lg in "AB":
        LZ = [l for l in LS["ZL"] if l[0] == lg]; texts = []
        for lang, W in nat.items():
            P = pour(LZ, W); d = nat_double(P)
            texts.append((lang, [("M1a closer vs body, body 2+", m1(P, split_nat, list, False)), ("M1b same, first and last glyph fixed", m1(P, split_nat, list, True)),
                                 (f"M2b runs of {d} vs frame, word start fixed", m2(P, d))]))
        for k in FILES:
            L = [l for l in LS[k] if l[0] == lg]
            texts.append((f"Voynich {k}", [("M1a closer vs body, body 2+", m1(L, split_voy, G.findall, False)), ("M1b same, first and last glyph fixed", m1(L, split_voy, G.findall, True)),
                                           ("M2b e-run vs frame, word start fixed", m2(L, "e")), ("M2b i-run vs frame, word start fixed", m2(L, "i"))]))
        for name, ms in texts:
            for meas, T in ms:
                d, z = test(T, r); md.append(f"| {lg} | {meas} | {name} | {len(T)} | {corr(T):+.3f} | {d:+.3f} | {z:+.1f} |")
            print(lg, name, file=sys.stderr, flush=True)
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
