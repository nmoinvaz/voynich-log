"""T1776 score: the 77 languages and the Voynich. Runs only after a passed gate."""
import json, statistics, sys
import t1776_lib as T

T.self_test()
assert json.loads((T.OUT / "gate.json").read_text())["ok"], "gate failed"
counted = json.loads((T.ROOT / "results/t1768/gate.json").read_text())["counted"]
assert len(counted) == 78 and set(T.L.names()) - set(T.L.SEEN) == set(counted)

langs = {}
for name in [n for n in counted if n != "Italian"]:
    langs[name] = T.score(T.nine(T.words_of(name)), T.runs_letters)
    print(name, file=sys.stderr, flush=True)
assert len(langs) == 77
italian = T.score(T.nine(T.words_of("Italian")), T.runs_letters)
vms = T.L.voynich()
voynich = {k: T.score(lines, T.runs) for k, lines in vms.items()}
spread = {k: [T.score(vms[k], T.runs, s)["G"] for s in T.SEEDS] for k in ("IT A", "IT B")}

defined = {n: s["G"] for n, s in langs.items() if s["G"] is not None}
undefined = [n for n in langs if n not in defined]
med, top = statistics.median(defined.values()), T.p95(list(defined.values()))
sections = [voynich["IT A"]["G"], voynich["IT B"]["G"]]
result = T.verdict(sections, list(defined.values()))


def above(g):
    return sum(v >= g for v in defined.values())


def row(name, s, extra=""):
    g = "undefined" if s["G"] is None else f"{s['G']:.4f}"
    return (f"| {name} | {s['tokens']} | {s['types_before']} | {s['types_after']} | {s['one_off_after']:.1%} | "
            f"{s['before']:.4f} | {s['after']:.4f} | {g} |{extra}")


head = "| Tokens | Types before | Types after | One-off after | Link before | Link after | G |"
md = ["# T1776 scores\n", f"Verdict under the plan: **{result}**.\n",
      f"Languages with a G: {len(defined)} of 77. Undefined (link before at or below 0): {', '.join(undefined) or 'none'}. "
      f"Median G {med:.4f}; 95th percentile {top:.4f}.\n",
      "## Deciding: IT2a\n",
      "| Section | G | Above 1.3 | Above the 95th percentile | At or below the median | Languages at or above it |",
      "|---|---:|---|---|---|---:|"]
for k in ("IT A", "IT B"):
    g = voynich[k]["G"]
    md.append(f"| {k} | {g:.4f} | {'yes' if g > T.SUPPORT else 'no'} | {'yes' if g > top else 'no'} "
              f"| {'yes' if g <= med else 'no'} | {above(g)} of {len(defined)} |")
md += ["\n## Voynich and the seen languages\n", "| Text " + head, "|---|" + "---:|" * 7]
md += [row(k, s) for k, s in voynich.items()]
md.append(row("Italian", italian))
md += ["\n## IT2a G by shuffle seed (not deciding)\n", "| Section | " + " | ".join(map(str, T.SEEDS)) + " |",
       "|---|" + "---:|" * 5]
md += [f"| {k} | " + " | ".join(f"{g:.4f}" for g in v) + " |" for k, v in spread.items()]
ranked = sorted(langs, key=lambda n: (n not in defined, -(defined.get(n) or 0), n))
md += ["\n## The 77 languages, highest G first\n", "| Rank | Language " + head, "|---:|---|" + "---:|" * 7]
md += [f"| {i} " + row(n, langs[n]) for i, n in enumerate(ranked, 1)]
T.write("score", dict(verdict=result, median=med, p95=top, undefined=undefined, voynich=voynich, italian=italian,
                      spread=spread, languages=langs), md)
print("\n".join(md[:20]))
