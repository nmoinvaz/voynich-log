"""T412d2 (exploratory, written after seeing T412d): T412d's context null shuffles a switch's values within its frame across all
pages, so page drift (page z 5-17 for several switches) can leak into the neighbor variables. Here the null shuffles values
within (frame, page): page drift is held fixed, and strata of one token cannot move, so the test is conservative. Same tokens
(common frames >= 10) and switches as T412d; natural controls are the same pairs. No rule; T412d's readings stand. A context z
that stays >= 4 here is a neighbor tie beyond page drift.
Usage: t412d2_switch_context_page.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t412b_run_lengths as b  # noqa: E402
import t412d_switch_map as d  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t392_cv_language import norm  # noqa: E402

NSH = 100


def ctx(T, rnd):
    """Excess I(value; X | frame) and z for X in previous last glyph, next first glyph; null shuffles values within (frame, page)."""
    Ls = [t[2] for t in T]; Fs = [t[1] for t in T]; by = collections.defaultdict(list)
    for i, t in enumerate(T): by[(t[1], t[0])].append(i)
    out = {}
    for name, j in (("prev last", 5), ("next first", 4)):
        X = [t[j] for t in T]; o = b.cmi(Ls, X, Fs); nul = []
        for _ in range(NSH):
            nl = Ls[:]
            for idx in by.values():
                if len(idx) < 2: continue
                v = [Ls[i] for i in idx]; rnd.shuffle(v)
                for i, x in zip(idx, v): nl[i] = x
            nul.append(b.cmi(nl, X, Fs))
        m, s = statistics.mean(nul), statistics.pstdev(nul) or 1e-9; out[name] = (o - m, (o - m) / s)
    mov = sum(len(v) for v in by.values() if len(v) >= 2) / len(T)
    return out, mov


def line(name, T, rnd):
    C = d.common(T); a, mov = ctx(C, rnd)
    return f"| {name} | {len(C)} | {mov:.2f} | {a['prev last'][0]:+.4f} ({a['prev last'][1]:.1f}) | {a['next first'][0]:+.4f} ({a['next first'][1]:.1f}) |"


HEAD = ["| Switch | Tokens | Share in movable strata | Prev last glyph: bits (z) | Next first glyph: bits (z) |", "|---|---:|---:|---|---|"]

if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); rnd = random.Random(41242)
    LZ = lines(repo / b.FILES["ZL"])
    md = ["## T412d2: switch context with page held fixed (exploratory)\n",
          f"Null: values shuffled within (frame, page), {NSH}x; tokens in strata of one cannot move (share shown).\n", "### Natural (Bible words in ZL lines)\n"] + HEAD
    for lang in ("Latin", "Italian", "German"):
        P = pour(LZ, [w for w in (norm(x) for x in bible_u(bib, lang)) if w])
        for final, k in ((True, 3), (False, 2)):
            for x, y in d.top_pairs(P, final, k): md.append(line(f"{lang} {'final' if final else 'inside'} {x}/{y}", d.tok(P, d.pair_fn(x, y, final)), rnd))
        print(lang, file=sys.stderr, flush=True)
    for kk, f in b.FILES.items():
        L = LZ if kk == "ZL" else lines(repo / f)
        for lg in "AB":
            md += ["", f"### {kk} {lg}", ""] + HEAD; S = [l for l in L if l[0] == lg]
            for name, fn in d.VOY.items(): md.append(line(name, fn(S), rnd))
            print(kk, lg, file=sys.stderr, flush=True)
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
