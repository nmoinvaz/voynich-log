"""T669: score the manuscript once, ZL then IT2a, after checking that controls 1 to 3 pass. Plan: results/t669/plan.md.
Usage: python -I -B t669_score.py SCRIPTS DATA MAP_REPO T457_OUT OUTDIR"""
import json, sys
from pathlib import Path
SCRIPTS, DATA, REPO, _, OUT = map(Path, sys.argv[1:6])
sys.path.insert(0, str(SCRIPTS))
import t656_vocab as V  # noqa: E402

DRAWS, TOPIC = 10_000, ("S-H", "S-X")
load = lambda f: json.loads(f.read_text())
c1 = load(OUT / "controls/c1.json")
c2 = [load(OUT / f"controls/c2_{s:02d}.json") for s in range(20)]
c3 = [load(OUT / f"controls/c3_{k}.json") for k in range(1000, 1200)]
gate = {"1 T457 reproduced": c1["pass"], "2 planted section words, 20 of 20 at p < .01": sum(r["S-H"]["p"] < .01 for r in c2) == 20}
for t in TOPIC:
    n = sum(r[t]["p"] < .05 for r in c3)
    gate[f"3 labels shuffled, {t}: {n} of 200 at p < .05, at most 16"] = n <= 16
print(json.dumps(gate, indent=1))
if not all(gate.values()):
    V.save(OUT / "score.json", {"controls": gate, "verdict": "control-failed"})
    sys.exit("a control failed: the manuscript is not scored")


def verdict(p):
    if all(p[t] < .01 for t in TOPIC):
        return "topic"
    if all(p[t] > .05 for t in TOPIC):
        return "no topic effect"
    return "mixed"


out = {"controls": gate}
for variant in V.FILES:
    P = V.Pages(DATA, REPO, variant)
    C = V.cosines(P.words)
    r = {"means": V.means(P, C), "pairs": {k: v["pairs"] for k, v in P.counts().items()}}
    r.update(V.null(P, C, "section", DRAWS, 656))
    r.update(V.null(P, C, "hand", DRAWS, 657))
    r["H-U"]["note"] = "untestable by the rule; shown, not interpreted"
    r["verdict"] = verdict({t: r[t]["p"] for t in TOPIC})
    out[variant] = r
    print(variant, json.dumps(V.clean(r)), flush=True)
out["verdict"] = out["ZL"]["verdict"]
V.save(OUT / "score.json", out)
