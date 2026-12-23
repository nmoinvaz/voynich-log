"""T1650: does Currier A's A share build up through the paragraph after its first line? Method: results/t1650/plan.md.

Usage: t1650_main.py check | pairs DL | forecast DL  [--out DIR]
"""
import json
import math
import sys
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t442_load  # noqa: E402
import t1600  # noqa: E402
import t1642  # noqa: E402

SAMPLES = ("IT2a", "GC2a")
PLANT, POWER_BAR, MIN_PAIRS = 0.10, 0.95, 5


def paragraphs(dl, name):
    """Currier A paragraphs of at least 3 lines, first lines still on."""
    paras = t1642.read(dl, name)
    table = t442_load.tables()["GC"] if name == "GC2a" else None
    with open(Path(dl) / "ivtff" / t1642.FILES[name], encoding="utf-8") as f:
        if t1642.mid_counts(paras) != t1600.mid_counts(t1600.load(f, table)):
            raise ValueError(f"{name}: mid-line tokens differ from T1600's loader")
    return [p for p in t1642.sample(paras) if p[1] == "A"]


def later_lines(paras):
    return [(page, language, lines[1:]) for page, language, lines in paras]


def run_pairs(dl, out):
    data = {}
    md = ["# T1650 twin pairs in Currier A", "",
          "Mid-line token counts in Currier A paragraphs of at least 3 lines, first line dropped. "
          "No position is read. A glyph pair is pooled when it has at least 5 twin pairs.", ""]
    for name in SAMPLES:
        paras = paragraphs(dl, name)
        used = later_lines(paras)
        counts = t1642.mid_counts(used)
        lists = t1600.twins(counts)
        data[name] = {"paragraphs": len(used), "lines_after_first": sum(len(p[2]) for p in used),
                      "mid_tokens": sum(counts.values()),
                      "pooled": [g for g in t1642.CLASSES if len(lists[g]) >= MIN_PAIRS],
                      "pairs": {g: [[a, b, counts[a], counts[b]] for a, b in v] for g, v in lists.items()}}
        md += [f"## {name}", "",
               f"{len(used):,} paragraphs, {data[name]['lines_after_first']:,} lines after the first, "
               f"{sum(counts.values()):,} mid-line tokens.", ""]
        for g in t1642.CLASSES:
            state = "pooled" if g in data[name]["pooled"] else "left out"
            md += [f"### {t1642.LABEL[g]}: {len(lists[g])} twin pairs, {state}", "",
                   "| A | B | A tokens | B tokens |", "|---|---|---:|---:|"]
            md += [f"| `{a}` | `{b}` | {counts[a]} | {counts[b]} |" for a, b in lists[g]]
            md.append("")
    t1600.dump(out, "pairs.json", data)
    (out / "pairs.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def power(se, size=PLANT):
    """Chance that a 95% interval around a slope of this size excludes 0."""
    n = NormalDist()
    z = n.inv_cdf(0.975)
    return n.cdf(size / se - z) + n.cdf(-size / se - z)


def forecast(counts, lists, floor=MIN_PAIRS):
    """Rows, SE and power of b_c from type counts, pooling the glyph pairs with at least floor twin pairs."""
    lists = {g: v if len(v) >= floor else [] for g, v in lists.items()}
    if not any(lists.values()):
        return {"pooled": [], "rows": 0, "se": None, "power": 0.0}
    rows, se = t1642.margin(counts, lists)
    return {"pooled": [g for g in t1642.CLASSES if lists[g]], "rows": rows, "se": se, "power": power(se)}


def readings(dl, name):
    """Forecasts under other ways of reading the rule; none decides."""
    paras = paragraphs(dl, name)
    later, whole = t1642.mid_counts(later_lines(paras)), t1642.mid_counts(paras)
    stored = json.loads((ROOT / "results" / "t1642" / "pairs.json").read_text())[name]["pairs"]
    wide = {g: [(a, b) for a, b, _, _ in stored[g] if later[a] + later[b]] for g in t1642.CLASSES}
    return {"T1642's twin lists, not re-listed in A": forecast(later, wide),
            "floor of 5 twin pairs ignored": forecast(later, t1600.twins(later), floor=1),
            "twins listed with first lines on": forecast(later, t1600.twins(whole)),
            "first lines kept": forecast(whole, t1600.twins(whole)),
            "first lines kept, floor ignored": forecast(whole, t1600.twins(whole), floor=1)}


def run_forecast(dl, out):
    stored = json.loads((out / "pairs.json").read_text())
    needed = PLANT / (NormalDist().inv_cdf(0.975) + NormalDist().inv_cdf(POWER_BAR))
    data = {"plant": PLANT, "power_bar": POWER_BAR, "se_needed": needed, "samples": {}}
    for name in SAMPLES:
        pooled = stored[name]["pooled"]
        lists = {g: [(a, b) for a, b, _, _ in stored[name]["pairs"][g]] if g in pooled else []
                 for g in t1642.CLASSES}
        counts = {w: n for g in pooled for a, b, na, nb in stored[name]["pairs"][g] for w, n in ((a, na), (b, nb))}
        if not pooled:
            data["samples"][name] = {"rows": 0, "se": None, "power": 0.0, "passes": False}
            continue
        rows, se = t1642.margin(counts, lists)
        data["samples"][name] = {"rows": rows, "se": se, "power": power(se), "passes": power(se) >= POWER_BAR,
                                 "rows_needed": math.ceil(rows * (se / needed) ** 2)}
    data["readings"] = {name: readings(dl, name) for name in SAMPLES}
    data["gate"] = data["samples"]["IT2a"]["passes"]
    t1600.dump(out, "forecast.json", data)
    md = ["# T1650 power forecast", "",
          f"From type counts, the variance of c taken as 1/12. A +{PLANT:.2f} build-up needs a standard error of at "
          f"most {needed:.4f} to reach {POWER_BAR:.0%}.", "",
          "| Sample | Role | Twin rows | Forecast SE of b_c | Share of copies excluding 0 | Bar | Rows needed |",
          "|---|---|---:|---:|---:|---:|---:|"]
    for name in SAMPLES:
        s = data["samples"][name]
        role = "deciding" if name == "IT2a" else "exploratory"
        se = "-" if s["se"] is None else f"{s['se']:.4f}"
        md.append(f"| {name} | {role} | {s['rows']:,} | {se} | {s['power']:.1%} | {POWER_BAR:.0%} | "
                  f"{s.get('rows_needed', 0):,} |")
    md += ["", f"Gate (IT2a): **{'passes' if data['gate'] else 'control-failed'}**.", "",
           "## Other readings (not deciding)", "",
           "| Sample | Reading | Glyph pairs pooled | Twin rows | Forecast SE | Share excluding 0 |",
           "|---|---|---|---:|---:|---:|"]
    for name in SAMPLES:
        for label, r in data["readings"][name].items():
            pooled = ", ".join(t1642.LABEL[g] for g in r["pooled"]) or "none"
            se = "-" if r["se"] is None else f"{r['se']:.4f}"
            md.append(f"| {name} | {label} | {pooled} | {r['rows']:,} | {se} | {r['power']:.1%} |")
    (out / "forecast.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def check():
    toy = [("f1r", "A", [(True, [("ol", 2)]), (True, [("ol", 2), ("chy", 2), ("shy", 2), ("ol", 2)]),
                         (True, [("ol", 2), ("chy", 2), ("shy", 2), ("ol", 2)])])]
    got = list(t1642.mid_tokens(later_lines(toy)[0]))
    assert [(t[1], t[2], t[4]) for t in got] == [("chy", 2, 16), ("shy", 4, 16), ("chy", 10, 16), ("shy", 12, 16)], got
    assert abs(power(0.10 / (1.959964 + 1.644854)) - 0.95) < 1e-4
    rows, se = t1642.margin({"a": 50, "b": 50}, {"ch": [("a", "b")], "o": [], "t": []})
    assert rows == 100 and abs(se - math.sqrt(0.25 * 12 / 100)) < 1e-12, se
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1650"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    {"pairs": run_pairs, "forecast": run_forecast}[phase](dl, out)


if __name__ == "__main__":
    main()
