"""T1636: does a line's last word continue the mid-line glyph drift? Method: results/t1636/plan.md.

Usage: t1636_lastword.py check | pairs DL | control DL | score DL  [--out DIR]
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402

GLYPHS, LABEL = t1600.GLYPH_PAIRS, t1600.LABEL
SEED, BOOTSTRAPS, DRAWS, BAR = 1636, 1000, 20, 18
MIN_EDGE, MIN_MID = 10, 30
# edge -> (word index in the line, rightwardness)
EDGES = {"last": (-1, 1.0), "first": (0, 0.0)}
ARMS = ("trend", "mean")


def read(dl, name, **options):
    if name != "IT2a":
        return t1600.read(dl, name, **options)
    with open(Path(dl) / "ivtff" / "IT2a-n.txt", encoding="utf-8") as f:
        return t1600.load(f, None, **options)


def edge_counts(lines, edge):
    at = EDGES[edge][0]
    return Counter(words[at] for _, _, words in lines if words[at] is not None)


def entering(lines, edge):
    mid, end = t1600.mid_counts(lines), edge_counts(lines, edge)

    def ok(word):
        return mid.get(word, 0) >= MIN_MID and end.get(word, 0) >= MIN_EDGE

    return {g: sorted({(a, b) for a in mid if ok(a) for b in t1600.partners(g, a) if ok(b)}) for g in GLYPHS}


def records(lines, pairs, edge):
    """Mid-line (line, twin, is A, r) and edge-word (line, twin, is A) records of the entering twins."""
    forms = {}
    for t, (a, b) in enumerate(pairs):
        forms.setdefault(a, []).append((t, 1))
        forms.setdefault(b, []).append((t, 0))
    mid, end = [], []
    for i, (_, _, words) in enumerate(lines):
        for word, r in zip(words[1:-1], t1600.positions(len(words))):
            mid += [(i, t, y, r) for t, y in forms.get(word, ())]
        end += [(i, t, y) for t, y in forms.get(words[EDGES[edge][0]], ())]
    return mid, end


def fit(mid, weights, k):
    """(slope, A share per twin, mean r per twin) of the within-twin least squares fit."""
    n, sy, sr, syr, srr = ([0.0] * k for _ in range(5))
    for i, t, y, r in mid:
        c = weights[i]
        if c:
            n[t] += c
            sy[t] += c * y
            sr[t] += c * r
            syr[t] += c * y * r
            srr[t] += c * r * r
    used = [t for t in range(k) if n[t]]
    slope = sum(syr[t] - sy[t] * sr[t] / n[t] for t in used) / sum(srr[t] - sr[t] ** 2 / n[t] for t in used)
    return (slope, [sy[t] / n[t] if n[t] else None for t in range(k)],
            [sr[t] / n[t] if n[t] else None for t in range(k)])


def predict(fitted, x):
    slope, share, place = fitted
    return [None if s is None else s + slope * (x - p) for s, p in zip(share, place)]


def excess(end, weights, predicted):
    """(observed A share, predicted A share) of the edge words, token-weighted over twins."""
    got = expected = total = 0.0
    for i, t, y in end:
        c = weights[i]
        if c and predicted[t] is not None:
            total += c
            got += c * y
            expected += c * predicted[t]
    return (got / total, expected / total) if total else None


def mean(values):
    return sum(values) / len(values) if values else None


def interval(values):
    ordered = sorted(values)
    n = len(ordered)
    return ordered[-(-n * 25 // 1000) - 1], ordered[-(-n * 975 // 1000) - 1]


def analyze(n_lines, pairs_records, sets, x, bootstraps=BOOTSTRAPS):
    """sets: name -> {glyph: edge records}. Point values and line-bootstrap intervals for every set.

    Every set shares the mid-line records, so the fit is made once per resample.
    """
    glyphs = list(pairs_records)

    def one(weights):
        fits = {g: fit(pairs_records[g][0], weights, pairs_records[g][1]) for g in glyphs}
        predicted = {g: predict(fits[g], x) for g in glyphs}
        out = {}
        for name, ends in sets.items():
            shares = {g: excess(ends[g], weights, predicted[g]) for g in glyphs}
            row = {g: None if s is None else s[0] - s[1] for g, s in shares.items()}
            row["mean"] = mean([v for v in row.values() if v is not None])
            out[name] = (row, shares)
        return out, fits

    point, fits = one([1] * n_lines)
    boots = {name: {g: [] for g in [*glyphs, "mean"]} for name in sets}
    rnd = random.Random(SEED)
    for _ in range(bootstraps):
        weights = [0] * n_lines
        for i in rnd.choices(range(n_lines), k=n_lines):
            weights[i] += 1
        for name, (row, _) in one(weights)[0].items():
            for key, v in row.items():
                if v is not None:
                    boots[name][key].append(v)
    out = {}
    for name, (row, shares) in point.items():
        out[name] = {}
        for key, v in row.items():
            if v is None:
                continue
            lo, hi = interval(boots[name][key])
            cell = out[name][key] = {"E": v, "lo": lo, "hi": hi, "excludes_0": lo > 0 or hi < 0,
                                     "resamples": len(boots[name][key])}
            if key != "mean":
                cell["observed"], cell["predicted"] = shares[key]
                cell["rise"] = fits[key][0]
    return out


def build(lines, lists, edge):
    """glyph -> (mid records, twin count) and glyph -> edge records, for glyphs with a twin."""
    mid, end = {}, {}
    for g, pairs in lists.items():
        if pairs:
            m, e = records(lines, pairs, edge)
            mid[g], end[g] = (m, len(pairs)), e
    return mid, end


def half_rise(result):
    return abs(mean([cell["rise"] for g, cell in result.items() if g != "mean"])) / 2


def verdict(lo, hi, h):
    if lo > 0 or hi < 0:
        return "supported"
    return "refuted" if -h <= lo and hi <= h else "mixed"


def dump(out, name, data):
    (out / name).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def markdown(out, name, md):
    (out / name).write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def fmt(v):
    return "-" if v is None else f"{v:+.4f}"


def run_pairs(dl, out):
    data = {}
    md = ["# T1636 entering twins", "",
          f"A twin enters with {MIN_EDGE} or more edge-word tokens and {MIN_MID} or more mid-line tokens per form.",
          "Edge-word tokens are given per twin, not per form. No position is read.", ""]
    for name in ("GC2a", "IT2a"):
        lines = read(dl, name)
        mid = t1600.mid_counts(lines)
        data[name] = {"lines": len(lines)}
        md += [f"## {name}", "", f"{len(lines):,} lines.", ""]
        for edge in EDGES:
            end, lists = edge_counts(lines, edge), entering(lines, edge)
            data[name][edge] = {g: [[a, b, mid[a], mid[b], end[a] + end[b]] for a, b in v] for g, v in lists.items()}
            for g, rows in data[name][edge].items():
                md += [f"### {edge} word, {LABEL[g]}: {len(rows)} twins, {sum(r[4] for r in rows)} {edge}-word tokens",
                       ""]
                if rows:
                    md += [f"| A | B | A mid-line | B mid-line | {edge}-word, both |", "|---|---|---:|---:|---:|"]
                    md += [f"| `{a}` | `{b}` | {x} | {y} | {z} |" for a, b, x, y, z in rows]
                    md.append("")
    dump(out, "pairs.json", data)
    markdown(out, "pairs.md", md)


def stored(out, name, edge, lines):
    rows = json.loads((out / "pairs.json").read_text())[name][edge]
    lists = {g: [(r[0], r[1]) for r in rows[g]] for g in GLYPHS}
    if lists != entering(lines, edge):
        raise ValueError(f"{name} {edge}: committed twin list differs from the loader")
    return lists


def drawn(end, probability, seed):
    rnd = random.Random(seed)
    return [(i, t, int(rnd.random() < probability[t])) for i, t, _ in end]


def run_control(dl, out):
    lines = read(dl, "GC2a")
    mid, end = build(lines, stored(out, "GC2a", "last", lines), "last")
    if not mid:
        dump(out, "control.json", {"gate": False, "reason": "no entering twin"})
        return markdown(out, "control.md", ["# T1636 control", "", "No entering twin: undecided."])
    fits = {g: fit(mid[g][0], [1] * len(lines), mid[g][1]) for g in mid}
    trend = {g: predict(fits[g], 1.0) for g in mid}
    clipped = {g: sum(not 0 <= p <= 1 for p in trend[g]) for g in mid}
    probability = {"trend": {g: [min(1.0, max(0.0, p)) for p in trend[g]] for g in mid},
                   "mean": {g: fits[g][1] for g in mid}}
    sets = {f"{arm}:{k}": {g: drawn(end[g], probability[arm][g], f"{SEED}:{arm}:{g}:{k}") for g in mid}
            for arm in ARMS for k in range(DRAWS)}
    result = analyze(len(lines), mid, sets, 1.0)
    data = {"twins": {g: mid[g][1] for g in mid}, "clipped": clipped, "rise": {g: fits[g][0] for g in mid},
            "half_rise": abs(mean([fits[g][0] for g in mid])) / 2}
    for arm in ARMS:
        draws = [{key: {f: cell[f] for f in ("E", "lo", "hi", "excludes_0")}
                  for key, cell in result[f"{arm}:{k}"].items()} for k in range(DRAWS)]
        data[arm] = {"draws": draws,
                     "includes_0": sum(not d["mean"]["excludes_0"] for d in draws),
                     "excludes_0": sum(d["mean"]["excludes_0"] for d in draws),
                     "mean_E": {key: mean([d[key]["E"] for d in draws]) for key in draws[0]},
                     "pair_excludes_0": {g: sum(d[g]["excludes_0"] for d in draws) for g in mid}}
    data["gate"] = data["trend"]["includes_0"] >= BAR and data["mean"]["excludes_0"] >= BAR
    dump(out, "control.json", data)
    md = ["# T1636 control", "",
          "GC2a with the entering twins' last-word forms redrawn. No observed last-word form is read.", "",
          f"Gate: **{'passes' if data['gate'] else 'control-failed'}**.", "",
          "| Arm | Draws | Mean E | Intervals including 0 | Intervals excluding 0 | Bar |",
          "|---|---:|---:|---:|---:|---|"]
    for arm, key, word in (("trend", "includes_0", "include"), ("mean", "excludes_0", "exclude")):
        a = data[arm]
        md.append(f"| {arm} | {DRAWS} | {fmt(a['mean_E']['mean'])} | {a['includes_0']} | {a['excludes_0']} | "
                  f"{BAR} or more {word} 0 |")
    md += ["", "| Pair | Twins | Mid-line rise | Trend mean E | Mean-arm mean E | Mean-arm draws excluding 0 |",
           "|---|---:|---:|---:|---:|---:|"]
    md += [f"| {LABEL[g]} | {data['twins'][g]} | {fmt(data['rise'][g])} | {fmt(data['trend']['mean_E'][g])} | "
           f"{fmt(data['mean']['mean_E'][g])} | {data['mean']['pair_excludes_0'][g]} |" for g in mid]
    md += ["", f"Half the mean rise (the refute bar): {data['half_rise']:.4f}. "
           f"Fitted shares outside 0 to 1: {sum(clipped.values())}."]
    markdown(out, "control.md", md)


def measure(lines, lists, edge):
    mid, end = build(lines, lists, edge)
    if not mid:
        return None
    return analyze(len(lines), mid, {"observed": end}, EDGES[edge][1])["observed"]


def table(title, rows):
    md = [f"## {title}", "",
          "| Reading | Pair | Edge share of A | Predicted | E | 95% interval | Mid-line rise |",
          "|---|---|---:|---:|---:|---|---:|"]
    for label, result in rows:
        if result is None:
            md.append(f"| {label} | no entering twin | - | - | - | - | - |")
            continue
        for key, c in result.items():
            share = "- | -" if key == "mean" else f"{c['observed']:.4f} | {c['predicted']:.4f}"
            md.append(f"| {label} | {'mean' if key == 'mean' else LABEL[key]} | {share} | {fmt(c['E'])} | "
                      f"{fmt(c['lo'])} to {fmt(c['hi'])} | {fmt(c.get('rise'))} |")
    return md + [""]


def run_score(dl, out):
    control = json.loads((out / "control.json").read_text())
    if not control["gate"]:
        label = "undecided" if "reason" in control else "control-failed"
        dump(out, "score.json", {"verdict": label})
        return markdown(out, "score.md", ["# T1636 score", "", f"Verdict: **{label}**. Not scored."])
    gc = read(dl, "GC2a")
    lists = stored(out, "GC2a", "last", gc)
    data = {"deciding": measure(gc, lists, "last")}
    top = data["deciding"]["mean"]
    data["half_rise"] = half_rise(data["deciding"])
    if data["half_rise"] != control["half_rise"]:
        raise ValueError("refute bar differs from the control's")
    data["verdict"] = verdict(top["lo"], top["hi"], data["half_rise"])
    data["first"] = measure(gc, stored(out, "GC2a", "first", gc), "first")
    for language in ("A", "B"):
        group = [line for line in gc if line[0] == language]
        data[f"Currier {language}"] = measure(group, lists, "last")
    for label, options in (("with *P lines", {"locators": "@+*"}), ("dropped words keep places",
                           {"keep_places": True}), ("! words kept as sh", {"keep_bang": True})):
        lines = read(dl, "GC2a", **options)
        data[label] = measure(lines, entering(lines, "last"), "last")
    placed = read(dl, "GC2a", keep_places=True)
    data["dropped_edge_words"] = {edge: sum(words[at] is None for _, _, words in placed)
                                  for edge, (at, _) in EDGES.items()}
    data["placed_lines"] = len(placed)
    it = read(dl, "IT2a")
    for edge in EDGES:
        data[f"IT2a {edge}"] = measure(it, stored(out, "IT2a", edge, it), edge)
    dump(out, "score.json", data)
    md = ["# T1636 score", "",
          f"Verdict: **{data['verdict']}**. Mean E {fmt(top['E'])}, interval {fmt(top['lo'])} to {fmt(top['hi'])}, "
          f"refute bar plus or minus {data['half_rise']:.4f}.", "",
          "E is the edge word's observed A share minus the share the mid-line fit predicts there.", ""]
    md += table("Deciding: GC2a last word", [("GC2a", data["deciding"])])
    md += table("Not deciding", [("first word", data["first"])] +
                [(k, data[k]) for k in ("Currier A", "Currier B", "with *P lines", "dropped words keep places",
                                        "! words kept as sh")])
    md += table("IT2a (exploratory)", [("last word", data["IT2a last"]), ("first word", data["IT2a first"])])
    dropped = data["dropped_edge_words"]
    md.append(f"Of {data['placed_lines']:,} lines counting dropped words, {dropped['first']} have an unreadable first "
              f"word and {dropped['last']} an unreadable last word.")
    markdown(out, "score.md", md)


def check():
    toy = [("A", "1", ["shy", "chy", "shy", "chy"]), ("A", "1", ["x", "shy", "chy", "o"])]
    mid, end = records(toy, [("chy", "shy")], "last")
    assert end == [(0, 0, 1)] and len(mid) == 4, (mid, end)
    assert records(toy, [("chy", "shy")], "first")[1] == [(0, 0, 0)]
    # two twins with different base shares and places; within-twin slope is 1
    mid = [(0, 0, 0, 0.2), (0, 0, 1, 1.2), (0, 1, 0, 0.0), (0, 1, 1, 1.0)]
    fitted = fit(mid, [1], 2)
    assert abs(fitted[0] - 1) < 1e-12 and fitted[1] == [0.5, 0.5]
    assert all(abs(a - b) < 1e-12 for a, b in zip(predict(fitted, 1.0), [0.8, 1.0]))
    got, expected = excess([(0, 0, 1), (0, 1, 1), (0, 1, 0)], [2], [0.8, 0.2])
    assert got == 2 / 3 and abs(expected - 0.4) < 1e-12
    assert interval(range(1000)) == (24, 974)
    lines = [["x"] + ["chy"] * 30 + ["x"]] + [["chy", "shy"]] * 10
    assert entering([("A", "1", w) for w in lines], "last")["ch"] == []
    lines = [["x"] + ["chy", "shy"] * 30 + ["x"]] + [["q", "q", "q", w] for w in ("chy", "shy") * 10]
    assert entering([("A", "1", w) for w in lines], "last")["ch"] == [("chy", "shy")]
    assert entering([("A", "1", w) for w in lines[:-1]], "last")["ch"] == []
    assert [verdict(0.01, 0.02, 0.1), verdict(-0.05, 0.05, 0.1), verdict(-0.2, 0.05, 0.1)] == \
        ["supported", "refuted", "mixed"]
    assert drawn([(0, 0, 0), (1, 1, 1)], [1.0, 0.0], "s") == [(0, 0, 1), (1, 1, 0)]
    mid = [(0, 0, 1, 0.5), (0, 0, 0, 0.25), (1, 0, 0, 0.25), (1, 0, 1, 0.75), (2, 0, 1, 0.75), (2, 0, 0, 0.1)]
    result = analyze(3, {"ch": (mid, 1)},
                     {"observed": {"ch": [(0, 0, 1)]}}, 1.0, bootstraps=40)["observed"]
    assert result["mean"]["E"] == result["ch"]["E"] and result["ch"]["observed"] == 1
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1636"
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
