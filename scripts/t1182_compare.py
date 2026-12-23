"""T1182: recompute the hand-written numbers of results/t777 and F869 from the replayed gate files."""
import json
from pathlib import Path
from statistics import NormalDist

out = Path(__file__).resolve().parents[1] / "results/t1182/replay"
gates = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
rows = [(n, k, gates[n]["needs"][k]) for n in gates for k in ("1", "5")]
TRUTHS = ("forward only", "both ends")


def pooled(glyph, column, reading):
    """Share of used pairs whose second word starts with the glyph, A and B together."""
    fit = gates[reading]["needs"]["1"]["fit"].values()
    return 100 * sum(f["used"] * f["starts"][glyph][column] for f in fit) / sum(f["used"] for f in fit)


def span(values, digits=2):
    values = list(values)
    return f"{min(values):.{digits}f} to {max(values):.{digits}f}"


se = [v for *_, g in rows for v in g["se"].values()]
best = [v for *_, g in rows for v in g["best_se"].values()]
need = 1 / (NormalDist().inv_cdf(.995) + NormalDist().inv_cdf(.8))
checks = [
    ("Largest predicted ending shift, points", "README.md, F869", ".21",
     f"{max(abs(v) for *_, g in rows for v in g['shift'].values()):.2f}"),
    ("Most copies told apart, of 20", "README.md, F869", "1", str(max(v for *_, g in rows for v in g["told"].values()))),
    ("SE of s", "F869", "1.6 to 2.6", span(se, 1)),
    ("Best reachable SE", "README.md, F869", "0.58 to 0.83", span(best)),
    ("SE the gate needs", "README.md, F869", "about .29", f"{need:.2f}"),
    ("Times as many pairs needed", "README.md", "4 to 8", f"{(min(best) / need) ** 2:.1f} to {(max(best) / need) ** 2:.1f}"),
    ("Filed statistic under forward only", "README.md, plan.md", "0.54 to 0.82 (.5-.8)",
     span(g["filed_forward"] for *_, g in rows)),
    ("Pairs with unseen body, ZL3b", "README.md", "1,697",
     f"{gates['ZL3b']['first_pairs'] - gates['ZL3b']['needs']['1']['units']:,}"),
    ("ch fall in A and B, points", "README.md", "7",
     span((100 * (b - a) for g in gates.values() for f in g["needs"]["1"]["fit"].values()
           for a, b in [f["starts"]["ch"]]), 1)),
    ("ch, later to first lines, %", "F869", "19 to 12",
     ", ".join(f"{n} {pooled('ch', 1, n):.1f} to {pooled('ch', 0, n):.1f}" for n in gates)),
    ("p, later to first lines, %", "F869", ".2 to 2",
     ", ".join(f"{n} {pooled('p', 1, n):.1f} to {pooled('p', 0, n):.1f}" for n in gates)),
    ("Usable pairs", "F869", "3,000-4,000", span((g["units"] for *_, g in rows), 0)),
]
for n, g in gates.items():
    checks += [(f"{n} first-line / later-line pairs", "plan.md",
                {"ZL3b": "5,745 / 22,908", "IT2a": "5,881 / 22,785"}[n], f"{g['first_pairs']:,} / {g['later_pairs']:,}")]
logged = {("ZL3b", "1"): "4,048; 2.56; 0.73-0.83; 1, 0", ("ZL3b", "5"): "3,229; 1.98; 0.71-0.78; 1, 0",
          ("IT2a", "1"): "4,203; 2.16; 0.61-0.68; 0, 0", ("IT2a", "5"): "3,337; 1.59; 0.58-0.64; 0, 0"}
for n, k, g in rows:
    lo, hi = sorted(g["best_se"].values())
    checks.append((f"{n} body {k}+: pairs; SE; best SE; told", "README.md, plan.md", logged[n, k],
                   f"{g['units']:,}; {g['se']['forward only']:.2f}; {lo:.2f}-{hi:.2f}; "
                   + ", ".join(str(g["told"][t]) for t in TRUTHS)))

print("| Number | Logged in | Logged | Replayed |\n|---|---|---|---|")
for c in checks:
    print("| " + " | ".join(c) + " |")
