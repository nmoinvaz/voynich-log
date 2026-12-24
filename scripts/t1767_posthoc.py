"""T1767, after the score and not deciding: words end only at spaces and full stops, so an apostrophe or hyphen no longer cuts a word.
Usage: t1767_posthoc.py RESULTSDIR OUTFILE"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1767 as t  # noqa: E402


def sentences(name):
    vs = t.verses(name)
    stops = {c for c in set("".join(vs)) if t.is_stop(c)}
    parts = vs if not stops else t.re.split("[" + t.re.escape("".join(sorted(stops))) + "]", " ".join(vs))
    return [ws for ws in ([w for w in (t.norm(x) for x in t.clean(s).split()) if w] for s in parts) if ws]


if __name__ == "__main__":
    res, outp = Path(t.ARGV[1]), Path(t.ARGV[2])
    d = json.loads((res / "score.json").read_text(encoding="utf-8")); names, main = d["counted"], d["languages"]
    new = {}
    for s in main:
        sents = sentences(s)
        new[s] = (t.junction(t.first_pairs(sents)), t.start_share(t.tokens(sents))[0])
        print(s, file=sys.stderr, flush=True)
    rho, p = t.perm_test([new[s][1] for s in names], [new[s][0] for s in names])
    md = ["## T1767 post-hoc reading: words end only at spaces and full stops (not deciding)\n",
          f"{len(names)} counted languages: rho {rho:+.3f}, one-sided p {p:.4f}.\n"]
    for k in t.VOY:
        v = d["voynich"][k]["J"]
        higher = sorted((s for s in new if new[s][0] > v), key=lambda s: -new[s][0])
        md.append(f"Languages with J above {k}'s ({v:+.4f}): " + (", ".join(
            f"{s} {new[s][0]:+.4f}{'' if s in names else ' (not counted)'}" for s in higher) or "none") + ".\n")
    md += ["Languages whose J moves by .02 or more:\n", "| Language | J (plan) | J (spaces) | F (plan) | F (spaces) |", "|---|---:|---:|---:|---:|"]
    md += [f"| {s} | {main[s]['J']:+.4f} | {new[s][0]:+.4f} | {main[s]['F']:.4f} | {new[s][1]:.4f} |"
           for s in sorted(new, key=lambda s: new[s][0] - main[s]["J"]) if abs(new[s][0] - main[s]["J"]) >= .02]
    t.write(outp, md)
