"""T1780 count step: the share s per section and seed, from type counts alone. Computes no link value."""
import sys
import t1780_lib as M

M.self_test()
vms = M.T.L.voynich()

rows = {}
for k in (*M.SECTIONS, "ZL A", "ZL B"):
    rows[k] = {}
    for seed in M.PICKS:
        p = M.pick(vms[k], seed)
        rows[k][seed] = None if p is None else {x: v for x, v in p.items() if x != "chosen"}
ok = all(M.in_range(p) for k in M.SECTIONS for p in rows[k].values())

md = ["# T1780 count step: thinned interior merge, type counts only\n",
      "| Text | Seed | Types | Edge merge removes | Types merged (k) | s | Interior removes | Share | In 60 to 65% |",
      "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
for k, seeds in rows.items():
    for seed, p in seeds.items():
        if p is None:
            md.append(f"| {k} | {seed} | | | | | unreachable | | no |")
        else:
            md.append(f"| {k} | {seed} | {p['types']} | {p['target']} | {p['k']} | {p['s']:.4f} | {p['removed']} "
                      f"| {p['share']:.2%} | {'yes' if M.in_range(p) else 'no'} |")
md.append(f"\nAn s exists for every seed in IT2a A and B: **{'yes' if ok else 'no (control-failed)'}**.")
M.write("count", dict(rows=rows, ok=ok), md)
print("\n".join(md))
sys.exit(0 if ok else 2)
