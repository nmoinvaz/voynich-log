"""T1787 score: the 77 languages against the Voynich sections. Runs only after a passed gate."""
import json, statistics, sys
import t1787_lib as T

T.below_normal()
T.self_test()
assert json.loads((T.OUT / "gate.json").read_text(encoding="utf-8"))["ok"], "gate failed"
names = T.languages()
old = T.t1776()

vms = T.sections()
secs = {k: T.section(v) for k, v in vms.items()}
for k, s in secs.items():
    p = T.published(k)
    assert (s["types"], s["one"]) == (p["types"], p["one"]), ("section differs from T1776", k, s, p)

values, italian = {}, {}
for name in [*names, "Italian"]:
    lines = T.lines_of(name)
    v = {n: T.language(lines, n) for n in T.NS}
    was = old["italian"] if name == "Italian" else old["languages"][name]
    assert (v[1]["types"], v[1]["one"]) == (was["types_before"], was["one_off_before"]), ("loader differs", name)
    (italian if name == "Italian" else values)[name] = v
    print(name, file=sys.stderr, flush=True)

matches = {k: [(name, n) for name in names for n in T.NS if T.match(values[name][n], s)] for k, s in secs.items()}
beside = {k: [("Italian", n) for n in T.NS if T.match(italian["Italian"][n], s)] for k, s in secs.items()}
result = T.verdict(matches["IT A"], matches["IT B"])
with_italian = T.verdict(matches["IT A"] + beside["IT A"], matches["IT B"] + beside["IT B"])
zl = T.verdict(matches["ZL A"], matches["ZL B"])

vocab = {name: values[name][1]["types"] for name in names}
all_median = statistics.median(vocab.values())
matched = {k: sorted({name for name, _ in m}) for k, m in matches.items()}
matched["IT either"] = sorted(set(matched["IT A"]) | set(matched["IT B"]))
vocabulary = {k: dict(languages=len(v), median=statistics.median(vocab[x] for x in v) if v else None)
              for k, v in matched.items()}

near = {}
for k, s in secs.items():
    h = [T.hits(values[name][n], s) for name in names for n in T.NS]
    near[k] = {"+".join(c): sum(all(x[q] for q in c) for x in h)
               for c in (("types",), ("one",), ("link",), ("types", "one"), ("types", "link"), ("one", "link"),
                         ("types", "one", "link"))}

row = lambda x: f"{x['types']:g} | {x['one']:.4f} | {x['link']:.4f} |"
md = ["# T1787 scores\n", f"Verdict under the plan: **{result}**. With Italian added: {with_italian}. "
      f"On ZL3b: {zl}.\n",
      "## Sections, median of 5 shuffle seeds\n", "| Section | Types | One-off share | Link |", "|---|---:|---:|---:|"]
md += [f"| {k} | " + row(s) for k, s in secs.items()]
md += ["\n## Every match among the 77 languages\n",
       "| Section | Language | n | Types at n 1 | Types | One-off share | Link |", "|---|---|---:|---:|---:|---:|---:|"]
md += [f"| {k} | {name} | {n} | {vocab[name]} | " + row(values[name][n]) for k, m in matches.items() for name, n in m]
if not any(matches.values()): md.append("| none | | | | | | |")
md += ["\n## Vocabulary: median types at n 1\n", f"All 77 languages: {all_median:g}.\n",
       "| Section | Matching languages | Median types at n 1 |", "|---|---:|---:|"]
md += [f"| {k} | {v['languages']} | {'-' if v['median'] is None else format(v['median'], 'g')} |"
       for k, v in vocabulary.items()]
md += ["\n## Language and n pairs inside each band, of 462 (not deciding)\n",
       "| Section | " + " | ".join(near["IT A"]) + " |", "|---|" + "---:|" * len(near["IT A"])]
md += [f"| {k} | " + " | ".join(map(str, v.values())) + " |" for k, v in near.items()]
md += ["\n## Italian, seen, not among the 77 (not deciding)\n",
       "| n | Types | One-off share | Link | Matches |", "|---:|---:|---:|---:|---|"]
md += [f"| {n} | " + row(italian["Italian"][n]) + f" {', '.join(k for k in secs if T.match(italian['Italian'][n], secs[k])) or 'none'} |"
       for n in T.NS]
T.write("score", dict(verdict=result, verdict_with_italian=with_italian, verdict_zl3b=zl, sections=secs,
                      matches=matches, italian_matches=beside, vocabulary=vocabulary, vocabulary_all=all_median,
                      near=near, languages=values, italian=italian["Italian"]), md)
print("\n".join(md[:12]))
