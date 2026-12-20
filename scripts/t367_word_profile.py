"""T367: is a Voynich word like a natural word split into a beginning and an ending (domin-us), rather than a pair of letters? Same blind
EM split and top-40 table as T362, on the Voynich and on Latin, Italian and German Bible words poured into the same lines (three offsets
each). Excess MI (minus 20 partner shuffles) of: within (row part, column part), end-start (word end, next word start), end-end (word
end, next word end: agreement), start-start; each as a ratio to within.
Usage: t367_word_profile.py REPO BIBLES WORK DL"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t362_square as Q  # noqa: E402
from t346_decode import bible_u, clean  # noqa: E402

LANGS, OFFSETS = ("Latin", "Italian", "German"), (0, 40000, 80000)


def profile(units, rnd):
    sp, rows, cols, cov, _, _ = Q.symbols(units); rs, cs = set(rows), set(cols)
    cr = lambda p: p if p in rs else "OTHER"; cc = lambda s: s if s in cs else ("EMPTY" if not s else "OTHER"); pr = {k: [] for k in ("within", "es", "ee", "ss")}
    for u in units:
        for l in u["lines"]:
            ps = [(cr(sp[w][0]), cc(sp[w][1])) for w in l]; pr["within"] += ps
            for a, b in zip(ps, ps[1:]): pr["es"].append((a[1], b[0])); pr["ee"].append((a[1], b[1])); pr["ss"].append((a[0], b[0]))
    m = {k: Q.excess_mi(v, rnd) for k, v in pr.items()}
    return dict(m, cov=cov, **{f"R_{k}": m[k] / m["within"] for k in ("es", "ee", "ss")})


def pour(units, words):
    it = iter(words); out = []
    for u in units: out.append(dict(u, lines=[[tuple(next(it)) for _ in l] for l in u["lines"]]))
    return out


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); rnd = random.Random(367)
    md = ["## T367: Voynich words against natural words split the same blind way\n",
          "| Text | Layout | Table covers | Within | End-start | End-end | Start-start | R end-start | R end-end | R start-start |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    verdict = []
    for layout in "AB":
        units = Q.layout_units(repo, layout); v = profile(units, rnd); nat = []
        row = lambda name, p: f"| {name} | {layout} | {p['cov']:.0%} | {p['within']:.3f} | {p['es']:.3f} | {p['ee']:.3f} | {p['ss']:.3f} | {p['R_es']:.2f} | {p['R_ee']:.2f} | {p['R_ss']:.2f} |"
        md.append(row("Voynich", v))
        for lang in LANGS:
            ws = [x for x in (clean(w) for w in bible_u(bib, lang)) if x]
            for o in OFFSETS: p = profile(pour(units, ws[o:]), rnd); nat.append(p); md.append(row(f"{lang} +{o}", p))
        out = []
        for k in ("R_es", "R_ee", "R_ss"):
            lo, hi = min(p[k] for p in nat), max(p[k] for p in nat)
            out.append("out" if v[k] < lo / 2 or v[k] > hi * 2 else "in" if lo / 1.5 <= v[k] <= hi * 1.5 else "edge")
            md.append(f"| **{layout} natural {k} range** | | | | | | | {lo:.2f}–{hi:.2f} | | |" if k == "R_es" else
                      f"| **{layout} natural {k} range** | | | | | | | | {lo:.2f}–{hi:.2f} | |" if k == "R_ee" else f"| **{layout} natural {k} range** | | | | | | | | | {lo:.2f}–{hi:.2f} |")
        verdict.append(f"{layout} " + ("not word-like" if "out" in out else "word-like" if all(x == "in" for x in out) else "undecided") + f" ({', '.join(out)})")
    md += ["", "- Rule, fixed before the run: per layout, word-like if each ratio lies within the natural range widened by 1.5x each way; "
           "not word-like if any ratio lies outside it by more than 2x; else undecided.", f"- Verdict: {'; '.join(verdict)}\n"]
    print("\n".join(md))
