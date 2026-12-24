"""T1779 count gate: types removed by each merge. Computes no link value."""
import sys
import t1779_lib as N

N.self_test()
vms = N.T.L.voynich()


def edge(w):
    return N.T.cut(w, 9, 9)


rows = {m: {k: N.removed(vms[k], merge) for k in ("IT A", "IT B")} for m, (_, merge) in N.MERGES.items()}
rows["edge"] = {k: N.removed(vms[k], edge) for k in ("IT A", "IT B")}
chosen = N.choose(rows)
names = {**{m: n for m, (n, _) in N.MERGES.items()}, "edge": "T1776 edge and twin merge (reference)"}
md = ["# T1779 count gate: types removed, IT2a\n",
      "| Merge | Section | Tokens | Types before | Types after | Removed | In 60 to 65% |",
      "|---|---|---:|---:|---:|---:|---|"]
for m, sections in rows.items():
    for k, c in sections.items():
        md.append(f"| {m}: {names[m]} | {k[-1]} | {c['tokens']} | {c['before']} | {c['after']} | {c['share']:.2%} "
                  f"| {'yes' if N.LOW <= c['share'] <= N.HIGH else 'no'} |")
md.append(f"\nChosen: **{chosen or 'none (control-failed)'}**.")
N.write("count", dict(rows=rows, chosen=chosen), md)
print("\n".join(md))
sys.exit(0 if chosen else 2)
