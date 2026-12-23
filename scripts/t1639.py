"""T1639: do e-run and i-run lengths drift along the inside of a line? Method: results/t1639/plan.md.

Usage: t1639.py check | pairs DL | control DL | score DL  [--out DIR]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402

SEED, SHUFFLES, PLANT, ALPHA, REFUTE = 1639, 10_000, 0.03, 0.01, 0.05
DRAWS, PASS_BAR, FALSE_BAR = 20, 18, 1
KEYS, NAMES = ("e", "i"), ("GC2a", "IT2a")
LEVEL = ALPHA / len(KEYS)

t1600.FILES["IT2a"] = "IT2a-n.txt"
t1600.SEED = SEED
FAMILY = {}
t1600.family = lambda key, word: word in FAMILY[key]


def longer_by_one(glyph, word):
    """The words that have one more glyph in one of word's runs of it."""
    units = t1600.GLYPH.findall(word)
    return ["".join(units[:i] + [glyph] + units[i:]) for i, u in enumerate(units)
            if u == glyph and (i == 0 or units[i - 1] != glyph)]


def twins(counts):
    """class -> sorted (longer form, shorter form), both with enough mid-line tokens."""
    return {g: sorted((long, short) for short, n in counts.items() if n >= t1600.MIN_TOKENS
                      for long in longer_by_one(g, short) if counts.get(long, 0) >= t1600.MIN_TOKENS)
            for g in KEYS}


def family_of(pairs):
    return {a for a, _ in pairs} - {b for _, b in pairs}


def two_sided(d, null):
    return (1 + sum(abs(v) >= abs(d) - t1600.EPS for v in null)) / (1 + len(null))


def holm(ps, m=len(KEYS)):
    """key -> (adjusted p, rejected) at ALPHA, for a family of m classes."""
    out, adjusted = {}, 0.0
    for i, (p, key) in enumerate(sorted((p, key) for key, p in ps.items())):
        adjusted = max(adjusted, min(1.0, (m - i) * p))
        out[key] = (adjusted, adjusted <= ALPHA + t1600.EPS)
    return out


def verdict(results):
    """results: decidable class -> (two-sided p, passes Holm)."""
    if not results:
        return "undecided"
    if any(passed for _, passed in results.values()):
        return "supported"
    if len(results) == len(KEYS) and all(p >= REFUTE for p, _ in results.values()):
        return "refuted"
    return "mixed"


def stored(out, name):
    data = json.loads((out / "pairs.json").read_text())[name]["classes"]
    return {g: [(a, b) for a, b, _, _ in data[g]] for g in KEYS}


def checked_pairs(dl, out, name):
    lines = t1600.read(dl, name)
    lists = stored(out, name)
    if lists != twins(t1600.mid_counts(lines)):
        raise ValueError(f"{name}: committed pair lists differ from the loader")
    return lines, lists


def run_pairs(dl, out):
    data = {}
    md = ["# T1639 twins", "", "Mid-line token counts only; no position is read. In each twin the longer form has "
          "one more `e` (or `i`) in one run than the shorter. Both have 30 or more mid-line tokens.", ""]
    for name in NAMES:
        lines = t1600.read(dl, name)
        counts = t1600.mid_counts(lines)
        lists = twins(counts)
        data[name] = {"lines": len(lines), "mid_tokens": sum(counts.values()),
                      "classes": {g: [[a, b, counts[a], counts[b]] for a, b in v] for g, v in lists.items()}}
        md += [f"## {name}", "", f"{len(lines):,} lines, {sum(counts.values()):,} mid-line tokens.", ""]
        for g, pairs in lists.items():
            md += [f"### {g} runs: {len(pairs)} twins", "", "| Longer | Shorter | Longer tokens | Shorter tokens |",
                   "|---|---|---:|---:|"]
            md += [f"| `{a}` | `{b}` | {counts[a]} | {counts[b]} |" for a, b in pairs]
            md.append("")
    t1600.dump(out, "pairs.json", data)
    (out / "pairs.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def null_of(lines, lists, groups):
    t1600.shuffled_totals.__defaults__ = (SHUFFLES,)
    return t1600.nulls(lines, lists, groups)


def run_control(dl, out):
    lines, lists = checked_pairs(dl, out, "GC2a")
    null = null_of(lines, lists, {"all": (None, None)})
    data = {"level": LEVEL, "shuffles": SHUFFLES, "p_floor": 1 / (1 + SHUFFLES), "classes": {}}
    for g, pairs in lists.items():
        FAMILY[g] = family_of(pairs)
        values = null["all", g]
        p, mean, short = t1600.calibrate(lines, pairs, g, PLANT)
        row = {"twins": len(pairs), "move_p": p, "calibrated_D": mean, "short_of_target": short,
               "null_q005": values[len(values) // 200 - 1], "null_q995": values[-(len(values) // 200)]}
        for arm, move in (("planted", p), ("unplanted", 0.0)):
            draws = []
            for k in range(DRAWS):
                copy = t1600.copy_of(lines, g, f"{SEED}:{arm}:{g}:{k}", move)
                d = t1600.statistic(pairs, t1600.totals(copy))[0]
                p2 = two_sided(d, values)
                draws.append({"D": d, "p": p2, "pass": p2 <= LEVEL and (arm == "unplanted" or d > 0)})
            row[arm] = {"passes": sum(x["pass"] for x in draws), "mean_D": sum(x["D"] for x in draws) / DRAWS,
                        "draws": draws}
        row["decidable"] = row["planted"]["passes"] >= PASS_BAR and row["unplanted"]["passes"] <= FALSE_BAR
        data["classes"][g] = row
        print(f"{g}: planted {row['planted']['passes']}, unplanted {row['unplanted']['passes']}", flush=True)
    t1600.dump(out, "control.json", data)
    md = ["# T1639 control", "",
          f"Copies of GC2a shuffled within each line, planted D +{PLANT:.3f}. A copy passes with two-sided p at or "
          f"below {LEVEL} from {SHUFFLES:,} shuffles (a planted copy also needs D above 0). Bar: {PASS_BAR} of "
          f"{DRAWS} planted, at most {FALSE_BAR} of {DRAWS} unplanted. No observed D is computed.", "",
          "| Class | Twins | Move p | Mean planted D | Null 0.5% to 99.5% | Planted | Unplanted | Decidable |",
          "|---|---:|---:|---:|---|---:|---:|---|"]
    md += [f"| {g} | {r['twins']} | {r['move_p']:.4f}{' (short)' if r['short_of_target'] else ''} | "
           f"{t1600.fmt(r['planted']['mean_D'])} | {t1600.fmt(r['null_q005'])} to {t1600.fmt(r['null_q995'])} | "
           f"{r['planted']['passes']} | {r['unplanted']['passes']} | {'yes' if r['decidable'] else 'no'} |"
           for g, r in data["classes"].items()]
    (out / "control.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def score_file(lines, lists):
    groups = {k: v for k, v in t1600.groups_of(lines).items() if v[0] != 1}
    null = null_of(lines, lists, groups)
    out = {}
    for name, (field, value) in groups.items():
        sums = t1600.totals([line for line in lines if field is None or line[field] == value])
        out[name] = {}
        for g, pairs in lists.items():
            d, present, _, rows = t1600.statistic(pairs, sums)
            if d is None:
                out[name][g] = None
                continue
            values = null[name, g]
            mean_long, mean_short = t1600.side_means(rows)
            row = {"D": d, "mean_long": mean_long, "mean_short": mean_short, "p": two_sided(d, values),
                   "strata": t1600.stratified([(r[0], r[1]) for r in rows], sums), "twins": present,
                   "longer_right": sum(r[6] > t1600.EPS for r in rows),
                   "shorter_right": sum(r[6] < -t1600.EPS for r in rows),
                   "null_q005": values[len(values) // 200 - 1], "null_q995": values[-(len(values) // 200)]}
            if name == "all":
                row["rows"] = rows
                row["null_counts"] = histogram(values)
            out[name][g] = row
    for g, (adjusted, rejected) in holm({g: r["p"] for g, r in out["all"].items()}).items():
        out["all"][g].update(holm_p=adjusted, passes=rejected)
    return out


def histogram(values, width=0.002):
    """bin start in units of width -> null values in the bin."""
    out = {}
    for v in values:
        k = int(v // width)
        out[k] = out.get(k, 0) + 1
    return {str(k): out[k] for k in sorted(out)}


def further_right(row):
    return "longer" if row["D"] > 0 else "shorter"


def score_table(result, title):
    md = [f"## {title}", "", "| Class | Longer | Shorter | D | Null 0.5% to 99.5% | p | Holm p | Length-stratified "
          "| Twins longer / shorter ahead | Further right | Passes |",
          "|---|---:|---:|---:|---|---:|---:|---:|---:|---|---|"]
    md += [f"| {g} | {r['mean_long']:.4f} | {r['mean_short']:.4f} | {t1600.fmt(r['D'])} | "
           f"{t1600.fmt(r['null_q005'])} to {t1600.fmt(r['null_q995'])} | {r['p']:.4f} | {r['holm_p']:.4f} | "
           f"{t1600.fmt(r['strata'])} | {r['longer_right']} / {r['shorter_right']} of {r['twins']} | "
           f"{further_right(r)} | {'yes' if r['passes'] else 'no'} |" for g, r in result["all"].items()]
    md += ["", "By Currier language (not deciding, p unadjusted):", "",
           "| Group | Class | Twins | D | p |", "|---|---|---:|---:|---:|"]
    md += [f"| {name} | {g} | - | - | - |" if r is None else
           f"| {name} | {g} | {r['twins']} | {t1600.fmt(r['D'])} | {r['p']:.4f} |"
           for name, rows in result.items() if name != "all" for g, r in rows.items()]
    return md + [""]


def run_score(dl, out):
    control = json.loads((out / "control.json").read_text())["classes"]
    decidable = [g for g in KEYS if control[g]["decidable"]]
    data = {}
    for name in NAMES:
        lines, lists = checked_pairs(dl, out, name)
        data[name] = score_file(lines, {g: lists[g] for g in decidable}) if decidable else None
    results = {g: (r["p"], r["passes"]) for g, r in data["GC2a"]["all"].items()} if decidable else {}
    data["decidable"], data["verdict"] = decidable, verdict(results)
    t1600.dump(out, "score.json", data)
    md = ["# T1639 score", "", f"Verdict: **{data['verdict']}**. Decidable classes: "
          f"{', '.join(decidable) or 'none'}.", "",
          "Longer and Shorter are the mean mid-line rightwardness of each twin side. D is longer minus shorter "
          "within twins.", ""]
    if decidable:
        md += score_table(data["GC2a"], "GC2a (deciding)")
        md += score_table(data["IT2a"], "IT2a (exploratory, no control)")
    (out / "score.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def check():
    assert longer_by_one("e", "chedy") == ["cheedy"]
    assert longer_by_one("e", "cheeoey") == ["cheeeoey", "cheeoeey"]
    assert longer_by_one("i", "daiin") == ["daiiin"] and longer_by_one("e", "chdy") == []
    counts = {"chedy": 30, "cheedy": 40, "chdy": 99, "dain": 30, "daiin": 50, "dan": 99, "daiiin": 29}
    assert twins(counts) == {"e": [("cheedy", "chedy")], "i": [("daiin", "dain")]}
    assert family_of([("aii", "ai"), ("aiii", "aii")]) == {"aiii"}
    sums = t1600.totals([("A", "1", ["x", "dain", "daiin", "x"])])
    assert abs(t1600.statistic([("daiin", "dain")], sums)[0] - 1 / 3) < 1e-9
    FAMILY["t"] = {"a"}
    lines = [("A", "1", ["x", "a", "b", "c", "x"])]
    plain, moved = (t1600.copy_of(lines, "t", "s", p)[0][2] for p in (0.0, 1.0))
    assert moved.index("a") >= plain.index("a") and sorted(moved) == sorted(plain)
    assert two_sided(0.5, [-0.6, 0.1, 0.2]) == 0.5 and 1 / (1 + SHUFFLES) < LEVEL
    assert [holm({"e": 0.004, "i": 0.01})[g][1] for g in KEYS] == [True, True]
    assert [holm({"e": 0.006, "i": 0.009})[g][1] for g in KEYS] == [False, False]
    assert holm({"e": 0.004})["e"] == (0.008, True)
    assert [verdict({}), verdict({"e": (0.001, True)}), verdict({"e": (0.2, False), "i": (0.05, False)})] == \
        ["undecided", "supported", "refuted"]
    assert verdict({"e": (0.2, False)}) == verdict({"e": (0.2, False), "i": (0.02, False)}) == "mixed"
    two = {"k": [("a", "b")]}
    assert len(null_of(lines, two, {"all": (None, None)})["all", "k"]) == SHUFFLES
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1639"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    {"pairs": run_pairs, "control": run_control, "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()
