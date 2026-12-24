"""Post hoc, Latin only: the planted control under the full matched merge, to find why the gate failed."""
import t1781_lib as C

C.self_test()
T = C.T
words = T.words_of("Latin")
rows = []
for s in C.PICKS:
    planted, raw = C.planted_latin(words, s), T.nine(words)
    full = C.N.score(planted, C.language_merge)
    p = C.pick(planted, C.language_merge, s)
    taken = [w for l in T.take(planted) for w in l if w[0] in T.ALTERNATES]
    rows.append(dict(seed=s, G=full["G"], removed=1 - full["types_after"] / full["types_before"],
                     planted_tokens=len(taken), planted_merged=sum(w in p["chosen"] for w in taken) / len(taken),
                     raw_G=C.N.score(raw, C.language_merge)["G"]))
md = ["# T1781 post hoc: planted Latin under the full merge (not deciding, no Voynich file read)\n",
      "| Seed | Planted tokens | Planted tokens the thinned merge reaches | Full merge removes | Planted G, full merge "
      "| Raw G, full merge |", "|---:|---:|---:|---:|---:|---:|"]
md += [f"| {r['seed']} | {r['planted_tokens']} | {r['planted_merged']:.1%} | {r['removed']:.2%} | {r['G']:.4f} "
       f"| {r['raw_G']:.4f} |" for r in rows]
C.write("posthoc", dict(rows=rows), md)
print("\n".join(md))
