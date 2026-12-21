"""T385b exploratory: do label sets from other sections lean toward herbal B over the recipes like the pharma labels do? Same statistic as T385b.
Descriptive comparison, no rule. Usage: t385_bx_otherlabels.py REPO BIBLES WORK DL OUT.md"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t385_common as C  # noqa: E402
from t385_b_jars import evaluate, toks  # noqa: E402

if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5])
    md = ["# T385b exploratory: other label sets, S-B vs H-B\n", "Same statistic and baseline as T385b. Rest excludes S-B, H-B, the pharma pages and the label set's own pages.\n",
          "| Transcription | Label set | Label types | Eligible | Present in S-B sample | in H-B | Effect (points) | p (higher) | p (lower) |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name in ("ZL", "IT2a"):
        P = C.paragraphs(C.path_of(repo, name)); L = C.labels(C.path_of(repo, name)); pool = set(toks(P))
        SB = [p for p in P if p["sec"] == "S" and p["lang"] == "B"]; HB = [p for p in P if p["sec"] == "H" and p["lang"] == "B"]
        sets = [("pharma (Lc, Lf)", lambda x: x[1] == "P" and x[3] in ("Lc", "Lf")), ("zodiac (Z)", lambda x: x[1] == "Z"),
                ("astro and cosmo (A, C)", lambda x: x[1] in ("A", "C")), ("bath (B)", lambda x: x[1] == "B"), ("text pages (T)", lambda x: x[1] == "T")]
        for nm, sel in sets:
            r = random.Random(3855); lab = [x for x in L if sel(x)]; own = {x[0] for x in lab}; labels = {x[4] for x in lab}
            rest = [p for p in P if not ((p["sec"] in "SH" and p["lang"] == "B") or p["sec"] == "P" or p["page"] in own)]
            x = evaluate(SB, HB, rest, labels, pool, r)
            md.append(f"| {name} | {nm} | {len(labels)} | {x['n']} | {x['sl']:.3f} | {x['hl']:.3f} | {100 * x['eff']:+.1f} | {x['p']:.4f} | {x['plow']:.4f} |")
            print(md[-1], file=sys.stderr, flush=True)
    outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
