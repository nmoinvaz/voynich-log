"""T385a1' (post hoc, exploratory): separator rhythm by type only. A type is list-like if its gap-1 share <= the shuffle mean, its share of
gaps 2-5 >= .40, and the gaps 2-5 z >= +5 (500 within-paragraph shuffles). Controls replaced after T385a1 failed (nmoinvaz/voynich-log#29).
Usage: t385_a1p_lists.py REPO BIBLES WORK DL OUT.md"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t385_a_lists as A  # noqa: E402
import t385_common as C  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t156_161 import apicius  # noqa: E402


def flag(rows): return [x for x in rows if x["unit"] != A.POOL and x["g1"] <= x["g1null"] and x["g25"] >= .40 and x["g25z"] >= 5]


def cell(x): return f"`{x['unit']}` {x['n']} gaps, 2-5 share {x['g25']:.2f} (z {x['g25z']:+.1f}), gap-1 {x['g1']:.2f} vs {x['g1null']:.2f}"


if __name__ == "__main__":
    repo, bib, dl, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    lat = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]; ger = [w for w in (clean(x) for x in bible_u(bib, "German")) if w]
    api = [w for p in apicius(dl) for w in p]
    md = ["# T385a1': separator rhythm by type (post hoc, exploratory)\n", "Controls replaced after T385a1 failed; rule posted in nmoinvaz/voynich-log#29 before this run. "
          "Types of <= 3 glyphs (letters) with >= 40 tokens. List-like: gap-1 share <= shuffle mean, gaps 2-5 share >= .40, gaps 2-5 z >= +5; 500 within-paragraph shuffles.\n"]
    V = []
    for name in ("ZL", "IT2a"):
        r = random.Random(3851); P = C.paragraphs(C.path_of(repo, name)); SB = A.sect(P, "S", "B")
        pl = {s: A.plant_list(SB, s, random.Random(int(100 * s))) for s in (.5, .25, .1)}; sep = C.g(pl[.5][1])
        texts = [("Control +: planted list, 50% of paragraphs", pl[.5][0], "pos"), ("Power: planted list, 25%", pl[.25][0], "p25"),
                 ("Power: planted list, 10%", pl[.1][0], "p10"), ("Control -: Latin Bible poured into S-B", A.pour(SB, lat[5000:]), "neg"),
                 ("Control -: German Bible poured into S-B", A.pour(SB, ger[5000:]), "neg2"), ("Control -: Apicius poured into S-B", A.pour(SB, api), "neg3"),
                 ("Voynich S-B (recipes)", SB, "v"), ("Exploratory: Voynich H-B", A.sect(P, "H", "B"), "hb"), ("Exploratory: Voynich B-B", A.sect(P, "B", "B"), "bb")]
        md += [f"## {name} (planted separator `{sep}`)\n", "| Text | Types tested | List-like types | Strongest type by gaps 2-5 z |", "|---|---:|---|---|"]
        res = {}
        for nm, ps, role in texts:
            rows = A.a1(ps, r); f = flag(rows); res[role] = f; best = max((x for x in rows if x["unit"] != A.POOL), key=lambda x: x["g25z"])
            md.append(f"| {nm} | {sum(1 for x in rows if x['unit'] != A.POOL)} | {'; '.join(cell(x) for x in f) or 'none'} | {cell(best)} |")
            print(md[-1], file=sys.stderr, flush=True)
        pos = any(x["unit"] == sep for x in res["pos"]); neg = not (res["neg"] or res["neg2"] or res["neg3"])
        md += ["", f"- Controls: positive {'pass' if pos else 'FAIL'}; negatives {'pass' if neg else 'FAIL'}. Power: 25% {'flagged' if any(x['unit'] == sep for x in res['p25']) else 'missed'}, "
               f"10% {'flagged' if any(x['unit'] == sep for x in res['p10']) else 'missed'}.\n"]
        V.append((name, pos and neg, [x["unit"] for x in res["v"]]))
    ctl = all(v[1] for v in V); hits = [bool(v[2]) for v in V]
    verdict = "control-failed" if not ctl else "supported" if all(hits) else "refuted" if not any(hits) else "undecided"
    md += ["## Verdict (exploratory)\n", f"- {verdict} (" + "; ".join(f"{n}: controls {'pass' if ok else 'FAIL'}, list-like {u or 'none'}" for n, ok, u in V) + ")\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
