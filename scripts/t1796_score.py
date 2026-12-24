"""T1796 score: the 77 languages at 12 settings against the Voynich sections. Runs only after a passed gate."""
import json, sys
import t1796_lib as S
from t1796_lib import F, T

T.self_test()
S.self_test()
assert json.loads((S.OUT / "gate.json").read_text(encoding="utf-8"))["ok"], "gate failed"
names = T.languages()
old = T.t1776()
t1787 = json.loads((T.ROOT / "results/t1787/score.json").read_text(encoding="utf-8"))

secs = {k: T.section(v) for k, v in T.sections().items()}
for k, s in secs.items():
    was = t1787["sections"][k]
    assert (s["types"], s["one"]) == (was["types"], was["one"]), ("section differs", k, s, was)
    assert abs(s["link"] - was["link"]) < 1e-9, ("section link differs", k, s, was)

values = {}
for name in [*names, "Italian"]:
    lines = T.lines_of(name)
    was = old["italian"] if name == "Italian" else old["languages"][name]
    assert T.shape(lines) == (was["types_before"], was["one_off_before"]), ("loader differs", name)
    values[name] = {S.label(p, n): F.setting(lines, p, n) for p, n in S.GRID}
    print(name, file=sys.stderr, flush=True)

find = lambda who, s: [(name, p, n) for name in who for p, n in S.GRID if T.match(values[name][S.label(p, n)], s)]
matches = {k: find(names, s) for k, s in secs.items()}
italian = {k: find(["Italian"], s) for k, s in secs.items()}
result = S.verdict(matches["IT A"], matches["IT B"])
with_italian = S.verdict(matches["IT A"] + italian["IT A"], matches["IT B"] + italian["IT B"])
zl = S.verdict(matches["ZL A"], matches["ZL B"])


def both(a, b):
    """Languages matching both sections at any settings, and (language, p, n) matching both."""
    return sorted({x[0] for x in a} & {x[0] for x in b}), sorted(set(a) & set(b))


both_it, same_it = both(matches["IT A"], matches["IT B"])
both_zl, same_zl = both(matches["ZL A"], matches["ZL B"])

near = {}
for k, s in secs.items():
    h = [T.hits(values[name][S.label(p, n)], s) for name in names for p, n in S.GRID]
    near[k] = {"+".join(c): sum(all(x[q] for q in c) for x in h)
               for c in (("types",), ("one",), ("link",), ("types", "one"), ("types", "link"), ("one", "link"),
                         ("types", "one", "link"))}

row = lambda x: f"{x['types']:g} | {x['one']:.4f} | {x['link']:.4f} |"
md = ["# T1796 scores\n", f"Verdict under the plan: **{result}**. With Italian added: {with_italian}. "
      f"On ZL3b: {zl}.\n",
      "## Deciding and beside values\n",
      "| Section | Types | One-off share | Link | Language settings matched, of 924 | Languages |",
      "|---|---:|---:|---:|---:|---:|"]
md += [f"| {k} | " + row(s) + f" {len(matches[k])} | {len({x[0] for x in matches[k]})} |" for k, s in secs.items()]
md += ["\n| Transcription | Languages matching A and B | Language settings matching A and B at once |",
       "|---|---:|---:|",
       f"| IT2a | {len(both_it)} | {len(same_it)} |", f"| ZL3b | {len(both_zl)} | {len(same_zl)} |",
       "\nIT2a languages matching both: " + (", ".join(both_it) or "none") + ".",
       "ZL3b languages matching both: " + (", ".join(both_zl) or "none") + "."]
md += ["\n## Every match among the 77 languages\n",
       "| Section | Language | p | n | Types | One-off share | Link |", "|---|---|---:|---:|---:|---:|---:|"]
md += [f"| {k} | {name} | {p} | {n} | " + row(values[name][S.label(p, n)])
       for k, m in matches.items() for name, p, n in m]
if not any(matches.values()): md.append("| none | | | | | | |")
md += ["\n## Matches by setting\n", "| Setting | " + " | ".join(secs) + " |", "|---|" + "---:|" * len(secs)]
md += [f"| {S.label(p, n)} | " + " | ".join(str(sum(x[1:] == (p, n) for x in matches[k])) for k in secs) + " |"
       for p, n in S.GRID]
md += ["\n## Language settings inside each band, of 924 (not deciding)\n",
       "| Section | " + " | ".join(near["IT A"]) + " |", "|---|" + "---:|" * len(near["IT A"])]
md += [f"| {k} | " + " | ".join(map(str, v.values())) + " |" for k, v in near.items()]
md += ["\n## Italian, not among the 77 (not deciding)\n", "| Section | Settings that match |", "|---|---|"]
md += [f"| {k} | " + (", ".join(S.label(p, n) for _, p, n in italian[k]) or "none") + " |" for k in secs]
S.write("score", dict(verdict=result, verdict_with_italian=with_italian, verdict_zl3b=zl, sections=secs,
                      matches=matches, italian_matches=italian, both=dict(it=both_it, zl=both_zl),
                      same_setting=dict(it=same_it, zl=same_zl), near=near, languages=values), md)
print("\n".join(md[:14]))
