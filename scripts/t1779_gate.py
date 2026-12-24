"""T1779 gate: T1776's edge G reproduces and the chosen interior G is stable over shuffle seeds."""
import json, sys
import t1779_lib as N

N.self_test()
chosen = json.loads((N.OUT / "count.json").read_text())["chosen"]
assert chosen, "count gate failed"
merge = N.MERGES[chosen][1]
vms = N.T.L.voynich()
rows = {}
for k, want in N.EDGE_T1776.items():
    edge = N.T.score(vms[k], N.T.runs)["G"]
    inner = [N.score(vms[k], merge, s)["G"] for s in N.T.SEEDS]
    defined = all(g is not None for g in inner) and edge is not None
    spread = max(inner) - min(inner) if defined else None
    rows[k] = dict(edge=edge, want=want, edge_ok=defined and abs(edge - want) <= N.TOL,
                   spread=spread, spread_ok=defined and spread < N.SPREAD)
ok = all(r["edge_ok"] and r["spread_ok"] for r in rows.values())
md = [f"# T1779 gate, interior merge {chosen}\n",
      "| Section | Edge G | T1776 | Within .02 | Interior G spread, seeds 1776 to 1780 | Below .15 |",
      "|---|---:|---:|---|---:|---|"]
for k, r in rows.items():
    md.append(f"| {k[-1]} | {r['edge']:.4f} | {r['want']:.3f} | {'pass' if r['edge_ok'] else 'fail'} "
              f"| {r['spread']:.4f} | {'pass' if r['spread_ok'] else 'fail'} |")
md.append(f"\nGate: **{'pass' if ok else 'FAIL (control-failed)'}**.")
N.write("gate", dict(chosen=chosen, rows=rows, ok=ok), md)
print("\n".join(md))
sys.exit(0 if ok else 2)
