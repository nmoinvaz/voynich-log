"""T385b' (exploratory): is the pharma labels' lean toward herbal B (T385b) label-specific, or do herbal-A words in general lean that way?
Matching adds the share of each type's rest tokens that fall in herbal A (bands 0, (0, .5], (.5, 1]). Rule (nmoinvaz/voynich-log#29):
label-specific herbal lean if the effect is <= -10 points with p (lower) < .01 in both transcriptions.
Usage: t385_bp_jars.py REPO BIBLES WORK DL OUT.md"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t385_common as C  # noqa: E402
from t385_b_jars import evaluate, toks  # noqa: E402

if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5])
    md = ["# T385b': is the labels' herbal lean label-specific? (exploratory)\n", "Same statistic as T385b; baseline types also matched on the share of their rest tokens in herbal A.\n",
          "| Transcription | Matching | Eligible labels | Present in S-B sample | in H-B | d label | d baseline | Effect (points) | p (labels lower) | Labels' mean herbal-A share | Baseline pool mean |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    V = []
    for name in ("ZL", "IT2a"):
        r = random.Random(3854); P = C.paragraphs(C.path_of(repo, name)); L = C.labels(C.path_of(repo, name))
        SB = [p for p in P if p["sec"] == "S" and p["lang"] == "B"]; HB = [p for p in P if p["sec"] == "H" and p["lang"] == "B"]
        rest = [p for p in P if not ((p["sec"] in "SH" and p["lang"] == "B") or p["sec"] == "P")]
        labels = {w for pg, sec, lg, t, w in L if sec == "P" and t in ("Lc", "Lf")}; pool = set(toks(P))
        rc = collections.Counter(toks(rest)); ha = collections.Counter(toks([p for p in rest if p["sec"] == "H" and p["lang"] == "A"]))
        share = lambda w: ha[w] / rc[w] if rc[w] else 0.0
        hb = lambda w: 0 if share(w) == 0 else 1 if share(w) <= .5 else 2
        elig = [w for w in labels if rc[w]]; base = [w for w in pool if rc[w] and w not in labels]
        for nm, ex in (("count x length (as T385b)", None), ("count x length x herbal-A share", hb)):
            x = evaluate(SB, HB, rest, labels, pool, r, extra=ex)
            md.append(f"| {name} | {nm} | {x['n']} | {x['sl']:.3f} | {x['hl']:.3f} | {x['d']:+.3f} | {x['med']:+.3f} | {100 * x['eff']:+.1f} | {x['plow']:.4f} | "
                      f"{sum(map(share, elig)) / len(elig):.2f} | {sum(map(share, base)) / len(base):.2f} |")
        V.append((name, x["eff"] <= -.10 and x["plow"] < .01, x))
    md += ["", "- Rule: label-specific herbal lean if the effect under the extended matching is <= -10 points with p (lower) < .01 in both transcriptions.",
           f"- Outcome (exploratory): {'label-specific lean' if all(v[1] for v in V) else 'not label-specific in both'} ("
           + "; ".join(f"{n}: {100 * x['eff']:+.1f} points, p {x['plow']:.4f}" for n, _, x in V) + ")\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
