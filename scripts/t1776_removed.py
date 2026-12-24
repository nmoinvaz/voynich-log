"""Post hoc, not deciding: G against the share of types the merge removes, from score.json alone."""
import json, sys
import t1776_lib as T

d = json.loads((T.OUT / "score.json").read_text())


def removed(s):
    return 1 - s["types_after"] / s["types_before"]


L = {n: s for n, s in d["languages"].items() if s["G"] is not None}
share = {n: removed(s) for n, s in L.items()}
names = sorted(L, key=lambda n: -share[n])
rho = T.L.spearman([share[n] for n in names], [L[n]["G"] for n in names])
low = min(removed(d["voynich"][k]) for k in ("IT A", "IT B"))
md = ["# T1776 post hoc: types removed by the merge (not deciding)\n",
      f"Share of types removed: IT A {removed(d['voynich']['IT A']):.1%}, IT B {removed(d['voynich']['IT B']):.1%}. "
      f"Languages: highest {max(share.values()):.1%}, median {sorted(share.values())[len(share) // 2]:.1%}. "
      f"Languages that remove at least {low:.1%}: {sum(v >= low for v in share.values())} of {len(L)}.",
      f"Spearman of G with share removed over the languages: {rho:+.3f}.",
      f"Link after the merge: languages lowest {min(s['after'] for s in L.values()):.4f}, median "
      f"{sorted(s['after'] for s in L.values())[len(L) // 2]:.4f}; IT A {d['voynich']['IT A']['after']:.4f}, "
      f"IT B {d['voynich']['IT B']['after']:.4f}.\n",
      "## Ten languages that lose the most types\n", "| Language | Types removed | Link before | Link after | G |",
      "|---|---:|---:|---:|---:|"]
md += [f"| {n} | {share[n]:.1%} | {L[n]['before']:.4f} | {L[n]['after']:.4f} | {L[n]['G']:.4f} |" for n in names[:10]]
md += ["\n## Ten languages with the highest G\n", "| Language | Types removed | Link before | Link after | G |",
       "|---|---:|---:|---:|---:|"]
md += [f"| {n} | {share[n]:.1%} | {L[n]['before']:.4f} | {L[n]['after']:.4f} | {L[n]['G']:.4f} |"
       for n in sorted(L, key=lambda n: -L[n]["G"])[:10]]
(T.OUT / "removed.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
