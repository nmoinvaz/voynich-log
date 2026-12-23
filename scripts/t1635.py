"""T1635: does Currier A drift along the line when the glyph classes are pooled? Method: results/t1635/plan.md.

Usage: t1635.py check | pairs DL | plant DL | control DL | score DL | explore DL  [--out DIR]
"""
import json
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1619  # noqa: E402
import t1633  # noqa: E402

t1600 = t1619.t1600
SEED = 1635
t1600.SEED = t1633.SEED = SEED
SHUFFLES, DRAWS, COPIES, PASS_BAR, FALSE_BAR = t1633.SHUFFLES, 200, t1633.DRAWS, t1633.PASS_BAR, t1633.FALSE_BAR
SUPPORT_P, REFUTE_P, ROUNDS, GAIN_P = 0.05, 0.01, 8, 0.2
ENOUGH = DRAWS // 2
THREE = {"ch": "ch/sh", "o": "o/qo", "t": "t/k"}
HANDS = "12345"


def relist(lines):
    """The 15 classes' twin lists from this set of lines' mid-line type counts, eligible classes only."""
    counts = t1600.mid_counts(lines)
    lists = {THREE[g]: pairs for g, pairs in t1600.twins(counts).items() if len(pairs) >= t1600.MIN_PAIRS}
    lists.update(t1619.eligible(t1619.classes(counts)))
    return lists


def set_families(lists):
    for key, pairs in lists.items():
        t1619.FAMILY[key] = t1619.family_of(pairs)


def language(lines, lang):
    return [line for line in lines if line[0] == lang]


def draw(lines, size, k):
    rnd = random.Random(f"{SEED}:draw:{k}")
    return [lines[i] for i in sorted(rnd.sample(range(len(lines)), size))]


def measure(lines, lists=None):
    """Q of these lines against their own within-line shuffles, with per-class D and z."""
    lists = relist(lines) if lists is None else lists
    out = {"lines": len(lines), "mid_tokens": sum(t1600.mid_counts(lines).values()), "classes": {}}
    if not lists:
        return {**out, "Q": None, "p": None, "null": None}, None
    pool = t1633.Pool(t1633.null_rows(lines, lists))
    row = t1633.observed_row(lines, lists)
    out["classes"] = {key: {"D": row[i], "sd": pool.sd[i], "z": row[i] / pool.sd[i], "twins": len(lists[key])}
                      for i, key in enumerate(lists)}
    return {**out, "Q": pool.q(row), "p": pool.p(row), "null": pool.summary()}, pool


def nearest_rank(values, percent):
    values = sorted(values)
    return values[max(1, -(-len(values) * percent // 1000)) - 1]


def interval(values):
    """2.5th, 50th and 97.5th percentiles by nearest rank."""
    return {"low": nearest_rank(values, 25), "median": statistics.median(values), "high": nearest_rank(values, 975)}


def verdict(q, p, low, high):
    if p > SUPPORT_P and q < low:
        return "supported"
    if p < REFUTE_P and low <= q <= high:
        return "refuted"
    return "mixed"


def read_gc(dl):
    return t1600.read(dl, "GC2a")


def groups(lines):
    out = {"A": language(lines, "A"), "B": language(lines, "B")}
    out.update({f"hand {h}": [line for line in lines if line[1] == h] for h in HANDS})
    return out


def run_pairs(dl, out):
    data = {}
    md = ["# T1635 classes and twins", "",
          "Mid-line token counts only; no position is read. A twin has 30 or more mid-line tokens in the group, "
          "and a class is eligible with 5 or more twin pairs.", ""]
    for name in t1619.NAMES:
        data[name] = {}
        md += [f"## {name}", "", "| Group | Lines | Mid-line tokens | Eligible classes (twin pairs) |",
               "|---|---:|---:|---|"]
        for label, lines in groups(t1600.read(dl, name)).items():
            counts = t1600.mid_counts(lines)
            lists = relist(lines)
            data[name][label] = {"lines": len(lines), "mid_tokens": sum(counts.values()),
                                 "classes": {key: [[a, b, counts[a], counts[b]] for a, b in pairs]
                                             for key, pairs in lists.items()}}
            md.append(f"| {label} | {len(lines):,} | {sum(counts.values()):,} | "
                      + (", ".join(f"`{k}` ({len(v)})" for k, v in lists.items()) or "none") + " |")
        for label in ("A", "B"):
            md += ["", f"### {name}, Currier {label}", "", "| Class | Twins (X word / Y word, mid-line tokens) |",
                   "|---|---|"]
            md += [f"| `{key}` | " + ", ".join(f"`{a}`/`{b}` {m}/{n}" for a, b, m, n in rows) + " |"
                   for key, rows in data[name][label]["classes"].items()]
        md.append("")
    t1600.dump(out, "pairs.json", data)
    (out / "pairs.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def checked(out, name, label, lines):
    """This group's twin lists, which must equal the committed ones."""
    stored = json.loads((out / "pairs.json").read_text())[name][label]["classes"]
    lists = relist(lines)
    if {k: [(a, b) for a, b, _, _ in v] for k, v in stored.items()} != lists:
        raise ValueError(f"{name} {label}: committed pair lists differ from the loader")
    return lists


def run_plant(dl, out):
    """B's D per class at A's size: the planted sizes. No Q."""
    lines = read_gc(dl)
    a, b = language(lines, "A"), language(lines, "B")
    a_lists, b_lists = checked(out, "GC2a", "A", a), checked(out, "GC2a", "B", b)
    seen = {key: [] for key in a_lists}
    for k in range(DRAWS):
        part = draw(b, len(a), k)
        lists = relist(part)
        row = dict(zip(lists, t1633.observed_row(part, lists)))
        for key in seen:
            if key in row:
                seen[key].append(row[key])
    full = dict(zip(b_lists, t1633.observed_row(b, b_lists)))
    data = {}
    for key, values in seen.items():
        if len(values) >= ENOUGH:
            target, source = statistics.median(values), "median of draws"
        else:
            target, source = full.get(key, 0.0), "all B lines" if key in full else "not in B, no plant"
        data[key] = {"target": target, "source": source, "draws_holding": len(values)}
    t1600.dump(out, "plant.json", data)
    md = ["# T1635 planted sizes", "",
          f"B's D per class of A, from {DRAWS} draws of B's lines cut to A's {len(a):,}. No Q is computed here.", "",
          "| Class | Draws holding it | Planted D | Taken from |", "|---|---:|---:|---|"]
    md += [f"| `{key}` | {row['draws_holding']} | {row['target']:+.4f} | {row['source']} |"
           for key, row in data.items()]
    (out / "plant.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def copies(lines, lists, strengths, arm, n):
    """D rows of n shuffled copies; a strength is a move probability carrying the planted sign."""
    moves = [(key, abs(s), -1 if s < 0 else 1) for key, s in zip(lists, strengths)]
    return [t1633.observed_row(t1633.joint_copy(lines, moves, f"{SEED}:{arm}:{k}"), lists) for k in range(n)]


def mean_row(rows):
    return [statistics.fmean(column) for column in zip(*rows)]


def clip(value):
    return max(-1.0, min(1.0, value))


def calibrate(lines, lists, targets):
    gains = []
    for i, key in enumerate(lists):
        alone = [GAIN_P if j == i else 0.0 for j in range(len(lists))]
        gains.append(mean_row(copies(lines, lists, alone, "calibrate", t1633.CALIBRATION))[i] / GAIN_P)
    if min(gains) <= 0:
        raise ValueError(f"a plant does not move its own class rightwards: {gains}")
    strengths = [clip(t / g) for t, g in zip(targets, gains)]
    for _ in range(ROUNDS):
        means = mean_row(copies(lines, lists, strengths, "calibrate", t1633.CALIBRATION))
        strengths = [clip(s + (t - m) / g) for s, t, m, g in zip(strengths, targets, means, gains)]
    return strengths, mean_row(copies(lines, lists, strengths, "calibrate", t1633.CALIBRATION))


def run_control(dl, out):
    a = language(read_gc(dl), "A")
    lists = checked(out, "GC2a", "A", a)
    set_families(lists)
    plant = json.loads((out / "plant.json").read_text())
    targets = [plant[key]["target"] for key in lists]
    pool = t1633.Pool(t1633.null_rows(a, lists))
    strengths, means = calibrate(a, lists, targets)
    arms = {}
    for arm, moves in (("planted", strengths), ("unplanted", [0.0] * len(lists))):
        rows = copies(a, lists, moves, arm, COPIES)
        draws = [{"Q": pool.q(row), "p": pool.p(row), "D": row} for row in rows]
        arms[arm] = {"passes": sum(d["p"] < REFUTE_P for d in draws), "draws": draws, "mean_D": mean_row(rows)}
    passed = t1633.gate(arms["planted"]["passes"], arms["unplanted"]["passes"])
    data = {"classes": list(lists), "shuffles": SHUFFLES, "sd": pool.sd, "null": pool.summary(), "targets": targets,
            "strengths": strengths, "calibrated_D": means, "arms": arms, "gate": passed}
    t1600.dump(out, "control.json", data)
    n = data["null"]
    md = ["# T1635 control", "",
          f"GC2a Currier A, {len(a):,} lines, {len(lists)} classes, {SHUFFLES:,} within-line shuffles (seed {SEED}). "
          "No observed D of A is computed.", "",
          f"Null Q: mean {n['mean']:.2f}, 95th percentile {n['q95']:.2f}, 99th {n['q99']:.2f}, max {n['max']:.2f}.",
          "", f"**Gate: {'passes' if passed else 'control-failed'}.**", "",
          "| Arm | Copies with p below .01 | Bar | Lowest Q | Median Q | Highest Q |", "|---|---:|---|---:|---:|---:|"]
    bars = {"planted": f"{PASS_BAR} or more", "unplanted": f"{FALSE_BAR} or fewer"}
    for arm, row in arms.items():
        qs = [d["Q"] for d in row["draws"]]
        md.append(f"| {arm} | {row['passes']} of {COPIES} | {bars[arm]} | {min(qs):.2f} | "
                  f"{statistics.median(qs):.2f} | {max(qs):.2f} |")
    md += ["", "| Class | Null sd | Planted D (B's) | Strength | Mean D, 200 calibration copies | "
           "Mean D, 20 planted copies |", "|---|---:|---:|---:|---:|---:|"]
    md += [f"| `{key}` | {pool.sd[i]:.4f} | {targets[i]:+.4f} | {strengths[i]:+.4f} | {means[i]:+.4f} | "
           f"{arms['planted']['mean_D'][i]:+.4f} |" for i, key in enumerate(lists)]
    (out / "control.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def compare(dl, out, name):
    lines = t1600.read(dl, name)
    parts = groups(lines)
    a, b = parts["A"], parts["B"]
    measured = {label: measure(part, checked(out, name, label, part))[0] for label, part in parts.items()}
    a_keys = list(measured["A"]["classes"])
    draws = []
    for k in range(DRAWS):
        row, pool = measure(draw(b, len(a), k))
        shared = [key for key in row["classes"] if key in a_keys]
        draws.append({"Q": row["Q"] or 0.0, "p": row["p"], "mid_tokens": row["mid_tokens"],
                      "classes": {key: v["z"] for key, v in row["classes"].items()},
                      "D": {key: v["D"] for key, v in row["classes"].items()},
                      "shared": shared, "Q_shared": sum(row["classes"][key]["z"] ** 2 for key in shared)})
        print(f"{name} draw {k}: {len(row['classes'])} classes", file=sys.stderr, flush=True)
    qa, pa = measured["A"]["Q"], measured["A"]["p"]
    band, shared = interval([d["Q"] for d in draws]), interval([d["Q_shared"] for d in draws])
    return {"groups": measured, "draws": draws, "B_at_A_size": band, "B_on_A_classes": shared,
            "draws_above_A": sum(qa < d["Q"] for d in draws),
            "draws_above_A_on_A_classes": sum(qa < d["Q_shared"] for d in draws),
            "draws_p_below_01": sum(d["p"] is not None and d["p"] < REFUTE_P for d in draws),
            "verdict": verdict(qa, pa, band["low"], band["high"]),
            "verdict_on_A_classes": verdict(qa, pa, shared["low"], shared["high"])}


def report(result, title):
    g, draws = result["groups"], result["draws"]
    a, band = g["A"], result["B_at_A_size"]
    sizes = [len(d["classes"]) for d in draws]
    tokens = [d["mid_tokens"] for d in draws]
    md = [f"## {title}", "", f"Verdict under the rule: **{result['verdict']}**. Q_A = {a['Q']:.2f}, "
          f"p = {a['p']:.4f}, over {len(a['classes'])} classes.", "",
          "| Value | Result | Supported needs | Refuted needs |", "|---|---:|---|---|",
          f"| p of Q_A, A's null | {a['p']:.4f} | above {SUPPORT_P} | below {REFUTE_P} |",
          f"| Q_A | {a['Q']:.2f} | below {band['low']:.2f} | {band['low']:.2f} to {band['high']:.2f} |", "",
          f"B at A's size, {DRAWS} draws: Q 2.5th percentile {band['low']:.2f}, median {band['median']:.2f}, "
          f"97.5th {band['high']:.2f}. {result['draws_above_A']} draws are above Q_A. "
          f"{result['draws_p_below_01']} draws have p below .01 on their own null. Classes per draw: "
          f"{min(sizes)} to {max(sizes)}, median {statistics.median(sizes)}. Mid-line tokens per draw: "
          f"median {statistics.median(tokens):,.0f}, against A's {a['mid_tokens']:,}.", "",
          f"Not deciding, each draw's Q over only the classes A also has: 2.5th {result['B_on_A_classes']['low']:.2f}, "
          f"median {result['B_on_A_classes']['median']:.2f}, 97.5th {result['B_on_A_classes']['high']:.2f}; "
          f"the rule read this way gives **{result['verdict_on_A_classes']}**.", "",
          "| Class | A twins | A D | A z | B twins | B D | B z | Draws holding it | Median D in them |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    keys = list(a["classes"]) + [k for k in g["B"]["classes"] if k not in a["classes"]]
    keys += sorted({k for d in draws for k in d["classes"]} - set(keys))
    for key in keys:
        cells = []
        for row in (a["classes"].get(key), g["B"]["classes"].get(key)):
            cells += [f"{row['twins']}", f"{row['D']:+.4f}", f"{row['z']:+.2f}"] if row else ["-"] * 3
        held = [d["D"][key] for d in draws if key in d["D"]]
        cells += [f"{len(held)}", f"{statistics.median(held):+.4f}" if held else "-"]
        md.append(f"| `{key}` | " + " | ".join(cells) + " |")
    md += ["", "| Group, not deciding | Lines | Classes | Q | p | Q per class |", "|---|---:|---|---:|---:|---:|"]
    for label, row in g.items():
        names = ", ".join(f"`{k}`" for k in row["classes"]) or "none eligible"
        values = (f"{row['Q']:.2f} | {row['p']:.4f} | {row['Q'] / len(row['classes']):.2f}"
                  if row["classes"] else "- | - | -")
        md.append(f"| {label} | {row['lines']:,} | {names} | {values} |")
    return md + [""]


def run_score(dl, out):
    if not json.loads((out / "control.json").read_text())["gate"]:
        raise SystemExit("control-failed: the manuscript is not scored")
    result = compare(dl, out, "GC2a")
    t1600.dump(out, "score.json", result)
    md = ["# T1635 score", "", "Q is the sum over classes of (D / shuffle SD) squared.", ""]
    md += report(result, "GC2a (deciding)")
    (out / "score.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def run_explore(dl, out):
    result = compare(dl, out, "IT2a")
    t1600.dump(out, "explore.json", result)
    md = ["# T1635 IT2a", "", "Exploratory: no control, decides nothing.", ""]
    md += report(result, "IT2a (exploratory)")
    (out / "explore.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def check():
    words = ["chaa", "shaa", "chbb", "shbb", "chcc", "shcc", "chdd", "shdd", "chee", "shee"]
    lines = [("A", "1", ["x", *words, "x"])] * 30
    lists = relist(lines)
    assert lists["ch/sh"] == [(a, b) for a, b in zip(words[::2], words[1::2])], lists
    assert relist(lines[:29]) == {}
    assert language(lines + [("B", "2", ["y"] * 4)], "B") == [("B", "2", ["y"] * 4)]
    pool = list(range(100))
    assert draw(pool, 40, 3) == draw(pool, 40, 3) == sorted(set(draw(pool, 40, 3))) != draw(pool, 40, 4)
    values = list(range(1, 201))
    assert (nearest_rank(values, 25), nearest_rank(values, 975)) == (5, 195)
    assert interval(values)["median"] == 100.5
    assert [verdict(1, .06, 2, 9), verdict(3, .06, 2, 9), verdict(1, .05, 2, 9)] == ["supported", "mixed", "mixed"]
    assert [verdict(2, .009, 2, 9), verdict(9, .009, 2, 9), verdict(9.1, .009, 2, 9), verdict(5, .01, 2, 9),
            verdict(1, .009, 2, 9)] == ["refuted", "refuted", "mixed", "mixed", "mixed"]
    set_families(lists)
    flat = copies(lines, lists, [0.0], "check", 50)
    right, left = (mean_row(copies(lines, lists, [s], "check", 50))[0] for s in (0.5, -0.5))
    assert left < mean_row(flat)[0] < right, (left, right)
    strengths, means = calibrate(lines, lists, [-0.05])
    assert strengths[0] < 0 and abs(means[0] + 0.05) < 0.01, (strengths, means)
    assert t1600.SEED == t1633.SEED == SEED and SHUFFLES == 10_000
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1635"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    {"pairs": run_pairs, "plant": run_plant, "control": run_control, "score": run_score,
     "explore": run_explore}[phase](dl, out)


if __name__ == "__main__":
    main()
