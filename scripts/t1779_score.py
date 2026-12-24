"""T1779 score: the chosen interior merge against the edge merge. Runs only after a passed gate."""
import json
import t1779_lib as N

N.self_test()
gate = json.loads((N.OUT / "gate.json").read_text())
assert gate["ok"], "gate failed"
chosen = gate["chosen"]
merge = N.MERGES[chosen][1]
vms = N.T.L.voynich()

texts = {k: vms[k] for k in ("IT A", "IT B", "ZL A", "ZL B")}
texts.update({n: N.T.nine(N.T.words_of(n)) for n in ("Latin", "Italian")})
inner = {k: N.score(lines, merge) for k, lines in texts.items()}
edge = {k: N.T.score(lines, N.T.runs if k in vms else N.T.runs_letters) for k, lines in texts.items()}
spread = {k: [N.score(vms[k], merge, s)["G"] for s in N.T.SEEDS] for k in N.EDGE_T1776}
result = N.verdict({k: inner[k]["G"] for k in N.EDGE_T1776}, {k: edge[k]["G"] for k in N.EDGE_T1776})

md = ["# T1779 scores\n", f"Interior merge {chosen}: {N.MERGES[chosen][0]}. Verdict under the plan: **{result}**.\n",
      "## Deciding: IT2a\n",
      "| Section | Edge G | Interior G | Interior below 1.3 | Edge minus interior | At least .3 below | Within .1 or above |",
      "|---|---:|---:|---|---:|---|---|"]
for k in N.EDGE_T1776:
    e, i = edge[k]["G"], inner[k]["G"]
    md.append(f"| {k[-1]} | {e:.4f} | {i:.4f} | {'yes' if i < N.BAR else 'no'} | {e - i:+.4f} "
              f"| {'yes' if e - i >= N.BELOW else 'no'} | {'yes' if i >= e - N.NEAR else 'no'} |")
md += ["\n## Interior G by shuffle seed (not deciding)\n", "| Section | " + " | ".join(map(str, N.T.SEEDS)) + " |",
       "|---|" + "---:|" * 5]
md += [f"| {k[-1]} | " + " | ".join(f"{g:.4f}" for g in v) + " |" for k, v in spread.items()]
md += ["\n## Every text under both merges\n",
       "| Text | Merge | Types before | Types after | Removed | One-off after | Link before | Link after | G |",
       "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
for k in texts:
    for label, s in (("edge", edge[k]), ("interior", inner[k])):
        g = "undefined" if s["G"] is None else f"{s['G']:.4f}"
        md.append(f"| {k} | {label} | {s['types_before']} | {s['types_after']} "
                  f"| {1 - s['types_after'] / s['types_before']:.1%} | {s['one_off_after']:.1%} | {s['before']:.4f} "
                  f"| {s['after']:.4f} | {g} |")
N.write("score", dict(chosen=chosen, verdict=result, inner=inner, edge=edge, spread=spread), md)
print("\n".join(md))
