"""T1768 scores: every selected text and the Voynich. Runs only on gates that passed."""
import json, sys
import t1768_lib as T

T.self_test()
gate = json.loads((T.OUT / "gate.json").read_text())
assert gate["ok"]
texts = {}
for name, g in gate["texts"].items():
    sents = T.sentences(name)
    C = T.cells(*T.count(sents))
    assert len(C) == g["pairs"], name
    if len(C) >= T.MINQ:
        texts[name] = dict(pairs=len(C), rho=T.rho(C), F=T.start_share(sents))
    print(name, file=sys.stderr, flush=True)
voy = {}
for name, sents in T.voynich().items():
    C = T.cells(*T.count(sents))
    voy[name] = dict(pairs=len(C), rho=T.rho(C), F=T.start_share(sents))

counted = gate["counted"]
reach = sorted((n for n in counted if texts[n]["rho"] >= T.BAR), key=lambda n: (-texts[n]["rho"], n))
verdict = "supported" if len(reach) <= 2 else "refuted" if len(reach) >= 8 else "mixed"
rs, fs = [texts[n]["rho"] for n in counted], [texts[n]["F"] for n in counted]
vals = sorted(rs); m = len(vals)
summary = dict(counted=len(counted), reach=reach, verdict=verdict, median=(vals[(m - 1) // 2] + vals[m // 2]) / 2,
               low=vals[0], high=vals[-1], rho_F=T.spearman(fs, rs))
(T.OUT / "score.json").write_text(json.dumps(dict(summary=summary, texts=texts, voynich=voy), indent=1, ensure_ascii=False) + "\n")

md = ["# T1768 scores\n", f"Counted languages: {m}. At or above .40: **{len(reach)}**. Verdict under the plan: **{verdict}**.\n",
      f"Counted rho: median {summary['median']:+.3f}, lowest {vals[0]:+.3f}, highest {vals[-1]:+.3f}. "
      f"Spearman of rho with start share F over counted languages: {summary['rho_F']:+.3f} (not deciding).\n",
      "## Voynich (not deciding)\n", "| Text | Qualifying pairs | rho | F |", "|---|---:|---:|---:|"]
md += [f"| {n} | {v['pairs']} | {v['rho']:+.3f} | {v['F']:.3f} |" for n, v in voy.items()]
md += ["\n## All texts, ranked\n", "| Rank | Text | Qualifying pairs | rho | F | Counted |", "|---:|---|---:|---:|---:|---|"]
md += [f"| {i} | {n} | {t['pairs']} | {t['rho']:+.3f} | {t['F']:.3f} | {'yes' if n in counted else 'no'} |"
       for i, (n, t) in enumerate(sorted(texts.items(), key=lambda x: (-x[1]["rho"], x[0])), 1)]
(T.OUT / "score.md").write_text("\n".join(md) + "\n")
print("\n".join(md[:11]))
