"""T1780 gate: T1776's edge G reproduces and the thinned interior G is stable over the pick seeds."""
import json, sys
import t1780_lib as M

M.self_test()
assert json.loads((M.OUT / "count.json").read_text())["ok"], "count step failed"
vms = M.T.L.voynich()
rows = {}
for k, want in M.N.EDGE_T1776.items():
    edge = M.T.score(vms[k], M.T.runs)["G"]
    inner = [M.N.score(vms[k], M.thinned(M.pick(vms[k], s)["chosen"]))["G"] for s in M.PICKS]
    defined = edge is not None and all(g is not None for g in inner)
    spread = max(inner) - min(inner) if defined else None
    rows[k] = dict(edge=edge, want=want, edge_ok=defined and abs(edge - want) <= M.N.TOL,
                   spread=spread, spread_ok=defined and spread < M.SPREAD)
ok = all(r["edge_ok"] and r["spread_ok"] for r in rows.values())
md = ["# T1780 gate\n",
      "| Section | Edge G | T1776 | Within .02 | Interior G spread, pick seeds 1780 to 1784 | Below .3 |",
      "|---|---:|---:|---|---:|---|"]
for k, r in rows.items():
    md.append(f"| {k[-1]} | {r['edge']:.4f} | {r['want']:.3f} | {'pass' if r['edge_ok'] else 'fail'} "
              f"| {r['spread']:.4f} | {'pass' if r['spread_ok'] else 'fail'} |")
md.append(f"\nGate: **{'pass' if ok else 'FAIL (control-failed)'}**.")
M.write("gate", dict(rows=rows, ok=ok), md)
print("\n".join(md))
sys.exit(0 if ok else 2)
