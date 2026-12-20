"""T358: vertical echo with controls. A non-first word against the upper word d words from the one covering its start (d = 0, +-1, +-2),
same first glyph, the T357 null (no self-matches; page, fifth of the line, class). Peak = O/E at d = 0 minus the mean O/E at d = +-2.
Controls without vertical contact: Bible words poured into the Voynich's own lines (Latin, Italian, German) and the T331 generator's
text (A and B, seeds 7-9), which writes each line left to right with no look at the line above except its first glyph.
Usage: t358_vertical_echo.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md"""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t357_null_audit import collect, oe  # noqa: E402

DS = (-2, -1, 0, 1, 2)


def from_t331(path):
    d = json.loads(path.read_text()); out = []
    for k, p in enumerate(d["base"]):
        ls = p["lines"]
        for i, l in enumerate(ls): out.append((d["layout"], f"{p['page']}#{k}", [tuple(w) for w in l], [False] * len(l), i == 0, i == len(ls) - 1))
    return out, d["seed"], d["layout"]


def measure(L, r):
    P = collect(L, r); res = {d: oe(P[f"d{d}"], r, lambda w: w[0]) for d in DS}
    return res, res[0][1] - (res[-2][1] + res[2][1]) / 2


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6]); r = random.Random(358)
    nd = Path(__file__).resolve().parent.parent / "results/nulls"
    L = lines(repo / src); texts = [("Voynich A+B", L, "v"), ("Voynich A", [l for l in L if l[0] == "A"], "x"), ("Voynich B", [l for l in L if l[0] == "B"], "x")]
    for lang in ("Latin", "Italian", "German"):
        texts.append((f"{lang} Bible in the Voynich's lines", pour(L, [w for w in (clean(x) for x in bible_u(bib, lang)) if w]), "c"))
    for f in sorted(nd.glob("t331_[AB]*.json")):
        TL, seed, lg = from_t331(f); texts.append((f"T331 generator {lg}, seed {seed}", TL, "c"))
    rows = []
    for name, TL, kind in texts:
        res, pk = measure(TL, r); rows.append((name, kind, res, pk)); print(name, f"{pk:+.3f}", file=sys.stderr, flush=True)
    v = next(x for x in rows if x[1] == "v"); ctl = [x for x in rows if x[1] == "c"]; vpk, vz = v[3], v[2][0][2]
    sup = vpk >= .05 and vz >= 4 and all(c[3] < vpk / 2 for c in ctl); ref = any(c[3] >= vpk for c in ctl)
    verdict = ("supported: the echo of the glyph straight above is a writing trait that layout and the generator lack" if sup else
               "refuted: a text without vertical contact echoes as much" if ref else "undecided")
    md = [f"## T358: vertical echo of the first glyph, with controls ({src})\n",
          "Same first glyph, non-first lower word vs the upper word d words from the one above its start; no-gap lines of one paragraph. "
          "Null as T357 (no self-matches; page, fifth of the line, class), 1000 permutations. Peak = O/E at d = 0 minus the mean at d = +-2.\n",
          "| Text | n (d = 0) | d = -2 | d = -1 | d = 0 | d = +1 | d = +2 | z at d = 0 | Peak |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, kind, res, pk in rows:
        md.append(f"| {name} | {res[0][0]} | " + " | ".join(f"{res[d][1]:.2f}" for d in DS) + f" | {res[0][2]:.1f} | {pk:+.3f} |")
    md += ["", "- Rule, fixed before the run: supported if the Voynich A+B peak is >= 0.05 with z >= 4 at d = 0 and every control's peak is under "
           "half of it; refuted if any control's peak reaches the Voynich's; else undecided. A and B rows are exploratory.", f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
