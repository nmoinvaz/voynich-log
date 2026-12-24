"""T1781 score: the languages and the Voynich under the matched merge. Runs only after a passed gate."""
import json, statistics, sys
import t1781_lib as C

C.self_test()
T = C.T
counted = json.loads((C.OUT / "count.json").read_text())
assert json.loads((C.OUT / "gate.json").read_text())["ok"], "gate failed"
vms = T.L.voynich()


def seeds(lines, merge):
    cells = {str(s): C.score(lines, merge, s) for s in C.PICKS}
    g = [c["G"] for c in cells.values()]
    return dict(seeds=cells, median=None if None in g else statistics.median(g))


langs = {}
for name in counted["reach"]:
    lines = C.lines_of(name)
    langs[name] = dict(seeds(lines, C.language_merge), latin_script=counted["languages"][name]["latin_script"])
    assert all(c["share"] == counted["languages"][name]["seeds"][s]["share"] for s, c in langs[name]["seeds"].items())
    print(name, file=sys.stderr, flush=True)
voynich = {k: seeds(vms[k], C.voynich_merge) for k in vms}
dealt = {}
for k in vms:
    cells = {str(s): C.score(vms[k], C.random_merge(C.glyphs_of(vms, k[:2]), s), s) for s in C.PICKS}
    g = [c["G"] for c in cells.values()]
    dealt[k] = dict(seeds=cells, median=None if None in g else statistics.median(g))


def pool(latin_only=False):
    return [v["median"] for v in langs.values() if v["median"] is not None and (v["latin_script"] or not latin_only)]


defined, latin = pool(), pool(True)
undefined = [n for n, v in langs.items() if v["median"] is None]
med, top = statistics.median(defined), T.p95(defined)
result = C.verdict([voynich[k]["median"] for k in ("IT A", "IT B")], defined)


def fmt(g):
    return "undefined" if g is None else f"{g:.4f}"


def row(name, v):
    c = list(v["seeds"].values())
    g = [x["G"] for x in c if x["G"] is not None]
    spread = f"{min(g):.4f} to {max(g):.4f}" if g else "undefined"
    return (f"| {name} | {statistics.mean(x['share'] for x in c):.2%} | {c[0]['before']:.4f} "
            f"| {statistics.median(x['after'] for x in c):.4f} | {fmt(v['median'])} | {spread} |")


def above(g, values):
    return sum(x >= g for x in values)


head = ["| Text | Removed | Link before | Median link after | Median G | G over 5 seeds |",
        "|---|---:|---:|---:|---:|---|"]
md = ["# T1781 scores\n", f"Verdict under the plan: **{result}**.\n",
      f"Languages with a G: {len(defined)}. Undefined: {', '.join(undefined) or 'none'}. Median of their median G "
      f"{med:.4f}; 95th percentile {top:.4f}.\n", "## Deciding: IT2a\n",
      "| Section | Median G | Above the 95th percentile | At or below the median | Languages at or above it |",
      "|---|---:|---|---|---:|"]
for k in ("IT A", "IT B"):
    g = voynich[k]["median"]
    md.append(f"| {k} | {fmt(g)} | {'yes' if g > top else 'no'} | {'yes' if g <= med else 'no'} "
              f"| {above(g, defined)} of {len(defined)} |")
md += ["\n## Latin-script languages only (not deciding)\n",
       f"{len(latin)} languages. Median {statistics.median(latin):.4f}; 95th percentile {T.p95(latin):.4f}. "
       + " ".join(f"{k}: {above(voynich[k]['median'], latin)} at or above." for k in ("IT A", "IT B")),
       "\n## Voynich (ZL3b and the random classes are not deciding)\n", *head]
md += [row(k, v) for k, v in voynich.items()]
md += [row(f"{k}, random classes", v) for k, v in dealt.items()]
ranked = sorted(langs, key=lambda n: (langs[n]["median"] is None, -(langs[n]["median"] or 0), n))
md += ["\n## Languages in range, highest median G first\n", *head]
md += [row(n + ("" if langs[n]["latin_script"] else " (not Latin script)"), langs[n]) for n in ranked]
C.write("score", dict(verdict=result, median=med, p95=top, undefined=undefined, voynich=voynich, dealt=dealt,
                      languages=langs), md)
print("\n".join(md[:30]))
