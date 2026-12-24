"""T1780 score: thinned interior merge against the edge merge. Runs only after a passed gate."""
import json
import t1780_lib as M

M.self_test()
assert json.loads((M.OUT / "gate.json").read_text())["ok"], "gate failed"
vms = M.T.L.voynich()


def cell(lines, merge):
    s = M.N.score(lines, merge)
    s["share"] = 1 - s["types_after"] / s["types_before"]
    return s


texts = (*M.SECTIONS, "ZL A", "ZL B")
edge, inner, pair = {}, {}, {}
for k in texts:
    edge[k] = cell(vms[k], M.edge)
    assert edge[k]["G"] == M.T.score(vms[k], M.T.runs)["G"]
    picks = {s: M.pick(vms[k], s) for s in M.PICKS}
    inner[k] = {s: None if p is None else dict(cell(vms[k], M.thinned(p["chosen"])), s=p["s"])
                for s, p in picks.items()}
    pair[k] = {name: cell(vms[k], merge) for name, (_, merge) in M.PAIR.items()}
result = M.verdict({k: [v["G"] for v in inner[k].values()] for k in M.SECTIONS},
                   {k: edge[k]["G"] for k in M.SECTIONS})


def fmt(g):
    return "undefined" if g is None else f"{g:.4f}"


md = ["# T1780 scores\n", f"Verdict under the plan: **{result}**.\n", "## Deciding: IT2a\n",
      "| Section | Pick seed | Edge G | Interior G | Below 1.3 | Edge minus interior | At least .3 below "
      "| Within .1 or above |", "|---|---:|---:|---:|---|---:|---|---|"]
for k in M.SECTIONS:
    for s, v in inner[k].items():
        e, g = edge[k]["G"], v["G"]
        md.append(f"| {k[-1]} | {s} | {e:.4f} | {g:.4f} | {'yes' if g < M.N.BAR else 'no'} | {e - g:+.4f} "
                  f"| {'yes' if e - g >= M.N.BELOW else 'no'} | {'yes' if g >= e - M.N.NEAR else 'no'} |")
md += ["\n## Every merge (ZL3b and the unthinned pair are not deciding)\n",
       "| Text | Merge | Types removed | One-off after | Link before | Link after | G |",
       "|---|---|---:|---:|---:|---:|---:|"]
for k in texts:
    rows = [("edge and twin (T1776)", edge[k])]
    rows += [(f"thinned interior, seed {s}", v) for s, v in inner[k].items() if v]
    rows += [(M.PAIR[name][0], v) for name, v in pair[k].items()]
    md += [f"| {k} | {label} | {v['share']:.2%} | {v['one_off_after']:.1%} | {v['before']:.4f} | {v['after']:.4f} "
           f"| {fmt(v['G'])} |" for label, v in rows]
M.write("score", dict(verdict=result, edge=edge, inner=inner, pair=pair), md)
print("\n".join(md))
