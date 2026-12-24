"""T1638: the first-line line drift pooled over ch/sh, o/qo and t/k.

python scripts/t1638_run.py check
python scripts/t1638_run.py power|negative|score <dl>
"""
import array
import json
import os
import random
import sys
import operator

import t1623_run as base

ROOT = base.ROOT
OUT = os.environ.get("T1638_OUT") or os.path.join(ROOT, "results", "t1638")
PAIRS = base.PAIRS
BOOT_SEED = 1638
COPIES = 20
CAL_COPIES = 200
TARGET = 0.04
TOLERANCE = 0.0005
MAX_STEPS = 40
POSITIVE_BAR = 18
NEGATIVE_BAR = 3
REFUTE_BOUND = 0.03
KEY = {1: "first", 0: "other"}


class File:
    """One transliteration: a Model per glyph pair over one shared set of word codes."""

    def __init__(self, units, twins, keep=lambda line: True):
        self.models = {p: base.Model(units, p, twins[p], keep) for p in PAIRS}
        kept = [[line for line in u if keep(line)] for u in units]
        kept = [u for u in kept if u]
        codes = {}
        self.rows = []
        for index, unit in enumerate(kept):
            for line in unit:
                mids = [codes.setdefault(w, len(codes)) for w in line["words"][1:-1]]
                self.rows.append((index, 1 if line["first"] else 0, mids))
        self.nunits = len(kept)
        for p, model in self.models.items():
            assert model.nunits == self.nunits
            assert model.fam == [base.in_family(w, p) for w in codes]
            assert model.lines == [r for r in self.rows if any(model.cols[w] for w in r[2])]


def load(dl, name):
    units = base.load(dl, name)
    return units, {p: base.committed_twins(units, name, p) for p in PAIRS}


def shuffled(rows, seed):
    """A within-line shuffle, and two plant draws for every mid-line place and glyph pair."""
    rng = random.Random(seed)
    out = []
    for unit, group, mids in rows:
        mids = mids[:]
        rng.shuffle(mids)
        draws = array.array("d", [rng.random() for _ in range(2 * len(PAIRS) * len(mids))])
        out.append((unit, group, mids, draws))
    return out


def plant(families, copy, probs):
    """probs maps a group to {pair: probability that a family word moves right}."""
    out = []
    for unit, group, mids, draws in copy:
        prob = probs.get(group)
        if prob:
            mids = mids[:]
            n = len(mids)
            for f, pair in enumerate(PAIRS):
                p, fam = prob[pair], families[pair]
                for i in range(n - 1, -1, -1):
                    at = 2 * (f * n + i)
                    if fam[mids[i]] and draws[at] < p:
                        right = [j for j in range(i + 1, n) if not fam[mids[j]]]
                        if right:
                            j = right[int(draws[at + 1] * len(right))]
                            mids[i], mids[j] = mids[j], mids[i]
        out.append((unit, group, mids))
    return out


def group_d(model, lines, group):
    return model.point(lines)[KEY[group]]["D"]


def calibrate(data, group, start):
    """One probability per pair, so that each pair's mean D in the group is the target."""
    families = {p: data.models[p].fam for p in PAIRS}
    rows = [r for r in data.rows if r[1] == group]
    copies = [shuffled(rows, f"1638:cal-{KEY[group]}:{i}") for i in range(CAL_COPIES)]
    probs = dict(start)
    for step in range(1, MAX_STEPS + 1):
        total = dict.fromkeys(PAIRS, 0.0)
        for copy in copies:
            lines = plant(families, copy, {group: probs})
            for p in PAIRS:
                total[p] += group_d(data.models[p], lines, group)
        mean = {p: total[p] / len(copies) for p in PAIRS}
        print("calibrate", KEY[group], step, {p: round(mean[p], 5) for p in PAIRS},
              file=sys.stderr, flush=True)
        if max(abs(mean[p] - TARGET) for p in PAIRS) <= TOLERANCE or step == MAX_STEPS:
            break
        probs = {p: min(1.0, max(0.0, probs[p] + (TARGET - mean[p]) * start[p] / TARGET))
                 for p in PAIRS}
    return {"p": probs, "mean_D": mean, "steps": step}


def pooled(parts):
    """parts holds one (D first, D other, tokens) per pair."""
    total = sum(tokens for _, _, tokens in parts)
    return sum(tokens * (first - other) for first, other, tokens in parts) / total


def point(data, lines):
    """lines maps a pair to the lines it is measured on."""
    pairs = {}
    for p in PAIRS:
        got = data.models[p].point(lines[p])
        got["tokens"] = got["first"]["tokens"] + got["other"]["tokens"]
        pairs[p] = got
    value = None
    if all(pairs[p]["diff"] is not None for p in PAIRS):
        value = pooled([(g["first"]["D"], g["other"]["D"], g["tokens"]) for g in (pairs[p] for p in PAIRS)])
    return {"pooled": value, "pairs": pairs}


def interval(data, lines, draws):
    cells = {}
    for p in PAIRS:
        table = data.models[p].table(lines[p])
        cells[p] = []
        for key in sorted(table):
            units = sorted(table[key])
            cells[p].append((key, units, [table[key][u][0] for u in units],
                             [table[key][u][1] for u in units]))
    values, dropped = [], 0
    for mult in draws:
        parts = []
        for p in PAIRS:
            model = data.models[p]
            sums = [[0.0] * (2 * model.ntwins) for _ in range(2)]
            counts = [[0] * (2 * model.ntwins) for _ in range(2)]
            for (group, c), units, s, n in cells[p]:
                picked = list(map(mult.__getitem__, units))
                sums[group][c] = sum(map(operator.mul, picked, s))
                counts[group][c] = sum(map(operator.mul, picked, n))
            first, _, n1 = model.difference(sums[1], counts[1])
            other, _, n0 = model.difference(sums[0], counts[0])
            parts.append((first, other, n1 + n0))
        if any(first is None or other is None for first, other, _ in parts):
            dropped += 1
        else:
            values.append(pooled(parts))
    values.sort()
    return {"lo": values[24], "hi": values[-25], "dropped": dropped}


def draws_for(nunits):
    base.BOOT_SEED = BOOT_SEED
    return base.draws_for(nunits)


def measure(data, lines, draws):
    got = point(data, lines)
    got.update(interval(data, lines, draws))
    return got


def row_of(got):
    row = {"pooled": got["pooled"], "lo": got["lo"], "hi": got["hi"], "dropped": got["dropped"]}
    for p in PAIRS:
        row[p] = {"D_first": got["pairs"][p]["first"]["D"], "D_other": got["pairs"][p]["other"]["D"],
                  "diff": got["pairs"][p]["diff"]}
    return row


def counts_of(rows):
    return {"above": sum(r["lo"] > 0 for r in rows), "below": sum(r["hi"] < 0 for r in rows)}


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as handle:
        handle.write(content)


def write_json(name, data):
    write(name, json.dumps(data, indent=1, sort_keys=True) + "\n")


def read_json(name):
    with open(os.path.join(OUT, name), encoding="utf-8") as handle:
        return json.load(handle)


def mean_of(rows, get):
    return sum(get(r) for r in rows) / len(rows)


def copies_table(sets):
    md = ["| Copies | Above 0 | Below 0 | Mean pooled | Mean low | Mean high | Mean half-width | "
          "Resamples dropped |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name, e in sets:
        rows = e["copies"]
        md.append(f"| {name} | {e['above']} | {e['below']} | {mean_of(rows, lambda r: r['pooled']):+.4f} | "
                  f"{mean_of(rows, lambda r: r['lo']):+.4f} | {mean_of(rows, lambda r: r['hi']):+.4f} | "
                  f"{mean_of(rows, lambda r: (r['hi'] - r['lo']) / 2):.4f} | "
                  f"{sum(r['dropped'] for r in rows)} |")
    md += ["", "Mean D by pair over the 20 copies.", "",
           "| Copies | Pair | D first | D other | Difference |", "|---|---|---:|---:|---:|"]
    for name, e in sets:
        for p in PAIRS:
            means = [mean_of(e["copies"], lambda r: r[p][k]) for k in ("D_first", "D_other", "diff")]
            md.append(f"| {name} | {base.LABEL[p]} | " + " | ".join(f"{v:+.4f}" for v in means) + " |")
    return md


def committed_control():
    with open(os.path.join(ROOT, "results", "t1623", "control.json"), encoding="utf-8") as handle:
        return json.load(handle)


def run_power(dl):
    units, twins = load(dl, "IT2a")
    data = File(units, twins)
    control = committed_control()
    families = {p: data.models[p].fam for p in PAIRS}
    draws = draws_for(data.nunits)
    calibration = calibrate(data, 1, {p: control[p]["p_first"] for p in PAIRS})

    out = {"calibration_first": calibration}
    rows = []
    for i in range(COPIES):
        lines = plant(families, shuffled(data.rows, f"1638:positive:{i}"), {1: calibration["p"]})
        rows.append(row_of(measure(data, {p: lines for p in PAIRS}, draws)))
        print("positive", i, round(rows[-1]["lo"], 5), round(rows[-1]["hi"], 5), file=sys.stderr, flush=True)
    out["positive"] = dict(counts_of(rows), copies=rows)

    rows = []
    for i in range(COPIES):
        lines = {}
        for p in PAIRS:
            model = data.models[p]
            copy = base.shuffled(model, f"1623:{p}:positive:{i}")
            lines[p] = base.plant(model, copy, {1: control[p]["p_first"]})
        got = measure(data, lines, draws)
        for p in PAIRS:
            if got["pairs"][p]["first"]["D"] != control[p]["copies"]["positive"][i]["D_first"]:
                sys.exit("a T1623 planted copy was not remade")
        rows.append(row_of(got))
        print("separate", i, round(rows[-1]["lo"], 5), round(rows[-1]["hi"], 5), file=sys.stderr, flush=True)
    out["separate"] = dict(counts_of(rows), copies=rows)
    out["gate"] = "passed" if out["positive"]["above"] >= POSITIVE_BAR else "control-failed"
    write_json("power.json", out)

    md = ["# T1638 power gate, IT2a", "",
          f"**Gate: {out['gate']}.** {out['positive']['above']} of {COPIES} planted copies give an interval "
          f"above 0 (bar {POSITIVE_BAR}).", "",
          "Joint: one shuffled copy with all three pairs planted in first lines (deciding). "
          "Separate: T1623's committed positive copies, one per pair, pooled (not deciding).", "",
          "Joint calibration, first lines, " + str(calibration["steps"]) + " steps: " +
          ", ".join(f"{base.LABEL[p]} p {calibration['p'][p]:.4f}, mean D {calibration['mean_D'][p]:+.4f}"
                    for p in PAIRS) + ".", ""]
    md += copies_table([("joint (deciding)", out["positive"]), ("separate", out["separate"])])
    write("power.md", "\n".join(md) + "\n")


def run_negative(dl):
    power = read_json("power.json")
    if power["gate"] != "passed":
        sys.exit("the power gate failed: the negative controls are not run")
    units, twins = load(dl, "IT2a")
    data = File(units, twins)
    control = committed_control()
    families = {p: data.models[p].fam for p in PAIRS}
    draws = draws_for(data.nunits)
    other = calibrate(data, 0, {p: control[p]["p_other"] for p in PAIRS})
    out = {"calibration_other": other}
    plants = {"unplanted": {}, "same-drift": {1: power["calibration_first"]["p"], 0: other["p"]}}
    for kind, probs in plants.items():
        rows = []
        for i in range(COPIES):
            lines = plant(families, shuffled(data.rows, f"1638:{kind}:{i}"), probs)
            rows.append(row_of(measure(data, {p: lines for p in PAIRS}, draws)))
            print(kind, i, round(rows[-1]["lo"], 5), round(rows[-1]["hi"], 5), file=sys.stderr, flush=True)
        out[kind] = dict(counts_of(rows), copies=rows)
    ok = all(out[k]["above"] + out[k]["below"] <= NEGATIVE_BAR for k in plants)
    out["gate"] = "passed" if ok else "control-failed"
    write_json("negative.json", out)

    md = ["# T1638 negative controls, IT2a", "",
          f"**Gate: {out['gate']}.** Bar: at most {NEGATIVE_BAR} of {COPIES} intervals exclude 0, in each set.", "",
          "Joint calibration, other lines, " + str(other["steps"]) + " steps: " +
          ", ".join(f"{base.LABEL[p]} p {other['p'][p]:.4f}, mean D {other['mean_D'][p]:+.4f}"
                    for p in PAIRS) + ".", ""]
    md += copies_table([(k, out[k]) for k in plants])
    write("negative.md", "\n".join(md) + "\n")


def verdict_of(lo, hi):
    if lo > 0 or hi < 0:
        return "supported"
    if lo >= -REFUTE_BOUND and hi <= REFUTE_BOUND:
        return "refuted"
    return "mixed"


def run_score(dl):
    gates = [read_json("power.json")["gate"]]
    if gates[0] == "passed":
        gates.append(read_json("negative.json")["gate"])
    out = {}
    if gates != ["passed", "passed"]:
        out["verdict"] = "control-failed"
        write_json("score.json", out)
        write("score.md", "# T1638 score\n\n**Verdict: control-failed.** Nothing observed was computed.\n")
        return
    for name in ("IT2a", "ZL3b"):
        units, twins = load(dl, name)
        data = File(units, twins)
        out[name] = measure(data, {p: data.models[p].lines for p in PAIRS}, draws_for(data.nunits))
        out[name]["currier"] = {}
        for lang in ("A", "B"):
            part = File(units, twins, lambda line: line["lang"] == lang)
            out[name]["currier"][lang] = point(part, {p: part.models[p].lines for p in PAIRS})
    out["verdict"] = verdict_of(out["IT2a"]["lo"], out["IT2a"]["hi"])
    write_json("score.json", out)

    md = ["# T1638 score", "", f"**Verdict: {out['verdict']}.** IT2a decides.", "",
          "| File | Pooled first minus other | 95% low | 95% high | Excludes 0 | Resamples dropped |",
          "|---|---:|---:|---:|---|---:|"]
    for name, role in (("IT2a", "deciding"), ("ZL3b", "exploratory")):
        g = out[name]
        md.append(f"| {name} ({role}) | {g['pooled']:+.4f} | {g['lo']:+.4f} | {g['hi']:+.4f} | "
                  f"{'yes' if g['lo'] > 0 or g['hi'] < 0 else 'no'} | {g['dropped']} |")
    md += ["", "## By pair (not deciding)", "",
           "| File | Pair | D first | D other | Difference | Twins first / other | Tokens first / other |",
           "|---|---|---:|---:|---:|---|---|"]
    for name in ("IT2a", "ZL3b"):
        for p in PAIRS:
            g = out[name]["pairs"][p]
            md.append(f"| {name} | {base.LABEL[p]} | {g['first']['D']:+.4f} | {g['other']['D']:+.4f} | "
                      f"{g['diff']:+.4f} | {g['first']['twins']} / {g['other']['twins']} | "
                      f"{g['first']['tokens']} / {g['other']['tokens']} |")
    md += ["", "## By Currier language (not deciding)", "",
           "| File | Language | Pooled first minus other |", "|---|---|---:|"]
    for name in ("IT2a", "ZL3b"):
        for lang, g in sorted(out[name]["currier"].items()):
            md.append(f"| {name} | {lang} | " + ("" if g["pooled"] is None else f"{g['pooled']:+.4f}") + " |")
    write("score.md", "\n".join(md) + "\n")


def run_check():
    base.run_check()
    a, b, x = ("ch", "y"), ("sh", "y"), ("x",)
    toy = [[{"first": True, "lang": "A", "words": [x, b, x, a, x]}],
           [{"first": False, "lang": "A", "words": [x, a, x, b, x]}]]
    twins = {"ch": [(a, b, 2, 2)], "o": [], "t": []}
    data = File(toy, twins)
    families = {p: data.models[p].fam for p in PAIRS}
    copy = [(u, g, mids, array.array("d", [0.0] * (6 * len(mids)))) for u, g, mids in data.rows]
    none = dict.fromkeys(PAIRS, 0.0)
    assert plant(families, copy, {}) == data.rows
    assert plant(families, copy, {1: none, 0: none}) == data.rows
    moved = plant(families, copy, {0: dict(none, ch=1.0)})
    assert moved[0] == data.rows[0] and moved[1][2] != data.rows[1][2]
    assert abs(pooled([(0.5, 0.1, 30), (0.2, 0.3, 10), (0.0, 0.0, 10)]) - 0.22) < 1e-12
    assert verdict_of(0.01, 0.05) == "supported" and verdict_of(-0.05, -0.01) == "supported"
    assert verdict_of(-0.02, 0.02) == "refuted" and verdict_of(-0.01, 0.04) == "mixed"
    print("T1638 check passed")


def main():
    base.lower_priority()
    command = sys.argv[1]
    if command == "check":
        run_check()
    else:
        {"power": run_power, "negative": run_negative, "score": run_score}[command](sys.argv[2])


if __name__ == "__main__":
    main()
