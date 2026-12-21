"""T414 part 4: Benjamini-Hochberg at q = .05 within two families of items at their bars.
Item 6: every Voynich look at the line-to-line first-glyph question (T343, T348, T355, T356, T357, T358, T371), z read from the logged
result files (listed below with their source), one-sided upper p (the echo direction).
Item 8, stem part: T375's end-side stem excess of every glyph, recomputed with T375's own seed and draws (ZL, IT2a), one-sided upper p
(does the glyph rise before stems); the two-sided version is shown as a check.
Usage: t414_bh.py REPO BIBLES WORK DL OUTDIR"""
import json, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t414_load as TL  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t374_end_knows import tokens  # noqa: E402
import t375_final_forms as F  # noqa: E402

ITEM6 = [  # (task, transcription, look, z, source)
    ("T343", "ZL", "post-gap opening link (MI)", -1.33, "results/t343.md"),
    ("T343", "IT2a", "post-gap opening link (MI)", -2.74, "results/t343_it2a.md"),
    ("T348", "ZL", "word straight above, same first glyph", 7.0, "results/t348_ZL3b-n.md"),
    ("T348", "IT2a", "word straight above, same first glyph", 7.4, "results/t348_IT2a-n.md"),
    ("T355", "ZL", "d = 0, position held", 2.1, "results/t355_ZL3b-n.md"),
    ("T355", "IT2a", "d = 0, position held", 2.4, "results/t355_IT2a-n.md"),
    ("T356", "ZL", "same whole word, line above", -10.5, "results/t356_ZL3b-n.md"),
    ("T356", "IT2a", "same whole word, line above", -11.1, "results/t356_IT2a-n.md"),
    ("T357", "ZL", "d = 0, no self-matches", 6.9, "results/t357_ZL3b-n.md"),
    ("T357", "IT2a", "d = 0, no self-matches", 7.5, "results/t357_IT2a-n.md"),
    ("T358", "ZL", "echo d = 0 (rule: z >= 4)", 7.1, "results/t358_ZL3b-n.md"),
    ("T358", "IT2a", "echo d = 0 (rule: z >= 4)", 7.1, "results/t358_IT2a-n.md"),
    ("T371", "ZL", "lower-word bend (direction test)", 2.2, "results/t371/t371_ZL3b-n.md"),
    ("T371", "IT2a", "lower-word bend (direction test)", 0.1, "results/t371/t371_IT2a-n.md"),
]


def p_up(z): return .5 * math.erfc(z / math.sqrt(2))
def p_two(z): return math.erfc(abs(z) / math.sqrt(2))


def bh(ps, q=.05):
    """Indices passing BH at q; also the adjusted p (step-up)."""
    m = len(ps); order = sorted(range(m), key=lambda i: ps[i]); k = 0
    for rank, i in enumerate(order, 1):
        if ps[i] <= q * rank / m: k = rank
    adj = [0.] * m; run = 1.
    for rank in range(m, 0, -1):
        i = order[rank - 1]; run = min(run, ps[i] * m / rank); adj[i] = run
    return {order[j] for j in range(k)}, adj


if __name__ == "__main__":
    repo, od = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); od.mkdir(parents=True, exist_ok=True); out = {}
    ps = [p_up(z) for *_, z, _ in ITEM6]; ok, adj = bh(ps)
    out["item6"] = [dict(task=t, trans=tr, look=lk, z=z, p=p, p_adj=a, bh_pass=i in ok, source=s) for i, ((t, tr, lk, z, s), p, a) in enumerate(zip(ITEM6, ps, adj))]
    out["item8"] = {}
    for var in ("ZL", "IT2a"):
        r = random.Random(375); L = lines(TL.path(repo, var)); R = F.side(tokens(L, "end"), r, F.NPERM); G = R["G"]
        rows = [dict(glyph=g, excess=R["ex"]["gap"][0][g], z=R["z"]["gap"][g], line_excess=R["ex"]["line"][0][g], line_z=R["z"]["line"][g]) for g in G]
        for kind, f in (("up", p_up), ("two", p_two)):
            pp = [f(x["z"]) for x in rows]; ok, adj = bh(pp)
            for i, x in enumerate(rows): x[f"p_{kind}"] = pp[i]; x[f"adj_{kind}"] = adj[i]; x[f"bh_{kind}"] = i in ok
        out["item8"][var] = dict(stem_tokens=R["ex"]["gap"][1], rows=rows)
        print(var, "m", next(x for x in rows if x["glyph"] == "m"), flush=True)
    (od / "bh.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out["item6"], indent=0)[:2000])
