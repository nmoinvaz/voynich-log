"""T1637: does verse-per-line Latin drift along the line as the Voynich does? Method: results/t1637/plan.md.

Usage: t1637.py check | classes DL | sdcheck DL | forecast DL | control DL | score DL  [--out DIR]
"""
import itertools
import json
import random
import re
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1633  # noqa: E402
import t1637_load as load  # noqa: E402

t1619, t1600 = t1633.t1619, load.t1600
SEED = 1637
t1633.SEED = t1600.SEED = SEED
# letters are the units, and T1607's three pairs mean nothing outside the manuscript
t1600.GLYPH = re.compile(".")
t1619.SCORED_BY_T1607 = set()

CONTROL_TEXT = "cremma"
DECIDING_PROSE = ("dioscorides", "cremma")
SCORED = ("vulgate", *DECIDING_PROSE, "pliny")
DRAWS, PASS_BAR, FALSE_BAR, SUBSAMPLES = 20, 18, 1, 200
FORECAST_SUBSAMPLES, FORECAST_SHUFFLES, FORECAST_SHARE = 20, 200, 0.95
START_P, STEP, ENDING = 0.1, 0.0001, 2
SUPPORT_UNIT, FEW = 0.5, 0.01
T1633_OUT = ROOT / "results" / "t1633"


def reference():
    data = json.loads((T1633_OUT / "score.json").read_text())["GC2a"]
    return data["Q"] / len(data["classes"])


def gc2a_twin_tokens(dl):
    """GC2a's mid-line twin tokens for T1633's classes: (language B, all lines)."""
    lists = t1619.stored(ROOT / "results" / "t1619", "GC2a")
    twins = {w for pairs in lists.values() for p in pairs for w in p}
    lines = t1600.read(dl, "GC2a")
    return tuple(sum(w in twins for lang, _, words in lines if lang in keep for w in words[1:-1])
                 for keep in (("B",), ("A", "B", "?")))


def lists_of(lines, floor=True):
    found = t1619.classes(t1600.mid_counts(lines))
    return t1619.eligible(found) if floor else found


def tracked_of(lists):
    return {w for pairs in lists.values() for p in pairs for w in p}


def subsample(lines, tracked, n, seed):
    """Lines holding only n of the mid-line twin tokens, each in its place; all of them when there are fewer."""
    where = [(i, j) for i, (_, _, words) in enumerate(lines) for j in range(1, len(words) - 1) if words[j] in tracked]
    keep = where if n >= len(where) else [where[x] for x in random.Random(seed).sample(range(len(where)), n)]
    out = [("", "", [None] * len(words)) for _, _, words in lines]
    for i, j in keep:
        out[i][2][j] = lines[i][2][j]
    return out


def coefficients(pairs, counts):
    """word -> its weight per token in D."""
    present = [(a, b) for a, b in pairs if a in counts and b in counts]
    total = sum(counts[a] + counts[b] for a, b in present)
    out = {}
    for a, b in present:
        weight = (counts[a] + counts[b]) / total
        out[a] = out.get(a, 0.0) + weight / counts[a]
        out[b] = out.get(b, 0.0) - weight / counts[b]
    return out


def exact_sd(lines, lists):
    """SD of each class's D over every within-line shuffle of the mid-line words."""
    counts = t1600.mid_counts(lines)
    rows = []
    for _, _, words in lines:
        mid = [w for w in words[1:-1] if w is not None]
        m = len(words) - 2
        if mid and m >= 2:
            rows.append((mid, m, sum((r - 0.5) ** 2 for r in t1600.positions(len(words))) / (m - 1)))
    out = []
    for pairs in lists.values():
        weight = coefficients(pairs, counts)
        var = 0.0
        for mid, m, spread in rows:
            values = [weight[w] for w in mid if w in weight]
            if values:
                var += (sum(v * v for v in values) - sum(values) ** 2 / m) * spread
        out.append(var ** 0.5)
    return out


def pool_of(sd):
    """T1633's Pool.q over SDs found exactly instead of by shuffling."""
    pool = t1633.Pool.__new__(t1633.Pool)
    pool.sd, pool.keep = sd, range(len(sd))
    return pool


def measure(lines, lists):
    sd = exact_sd(lines, lists)
    row = t1633.observed_row(lines, lists)
    q = pool_of(sd).q(row)
    return {"Qk": q / len(lists), "D": row, "sd": sd}


def dump(out, name, data):
    t1600.dump(out, name, data)


def write(out, name, md):
    (out / name).write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def run_classes(dl, out):
    target, whole = gc2a_twin_tokens(dl)
    data = {"target": target, "gc2a_all_twin_tokens": whole, "texts": {}}
    md = ["# T1637 classes and twins", "",
          "Type counts alone; no position is read. A class is eligible with 5 or more twin pairs, each twin with 30 "
          f"or more mid-line tokens. Subsamples are cut to {target:,} twin tokens, GC2a B's mid-line count for "
          f"T1633's 12 classes (all of GC2a: {whole:,}).", "",
          "| Text | Lines | Mid-line tokens | Eligible classes | Twin pairs | Twin tokens | Without the 5-pair "
          "floor: classes | twin tokens |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    detail = []
    for name in load.NAMES:
        lines = load.read(dl, name)
        counts = t1600.mid_counts(lines)
        row = {"lines": len(lines), "mid_tokens": sum(counts.values())}
        for field, floor in (("eligible", True), ("all", False)):
            lists = lists_of(lines, floor)
            row[field] = {"twin_tokens": sum(counts[w] for w in tracked_of(lists)),
                          "classes": {k: [[a, b, counts[a], counts[b]] for a, b in pairs]
                                      for k, pairs in lists.items()}}
        data["texts"][name] = row
        ok, every = row["eligible"], row["all"]
        md.append(f"| {name} | {row['lines']:,} | {row['mid_tokens']:,} | {len(ok['classes'])} | "
                  f"{sum(map(len, ok['classes'].values()))} | {ok['twin_tokens']:,} | {len(every['classes'])} | "
                  f"{every['twin_tokens']:,} |")
        if ok["classes"]:
            detail += [f"## {name}", "", "| Class X/Y | Twin pairs | Twins (X word / Y word, mid-line tokens) |",
                       "|---|---:|---|"]
            detail += [f"| `{k}` | {len(pairs)} | " + ", ".join(f"`{a}`/`{b}` {m}/{n}" for a, b, m, n in pairs)
                       + " |" for k, pairs in ok["classes"].items()]
            detail.append("")
    dump(out, "classes.json", data)
    write(out, "classes.md", md + [""] + detail)
    (out / "SHA256SUMS").write_text(load.manifest(dl), encoding="utf-8")


def stored(out, name, field="eligible"):
    data = json.loads((out / "classes.json").read_text())["texts"][name][field]["classes"]
    return {k: [(a, b) for a, b, _, _ in pairs] for k, pairs in data.items()}


def checked(dl, out, name, field="eligible"):
    if load.manifest(dl) != (out / "SHA256SUMS").read_text():
        raise ValueError("inputs differ from results/t1637/SHA256SUMS")
    lines = load.read(dl, name)
    lists = stored(out, name, field)
    if lists != lists_of(lines, field == "eligible"):
        raise ValueError(f"{name}: committed class list differs from the loader")
    return lines, lists


def target_of(out):
    return json.loads((out / "classes.json").read_text())["target"]


def run_sdcheck(dl, out):
    """Exact SDs against T1633's shuffles. Within-line shuffles never read the order the words are written in."""
    stored_control = json.loads((T1633_OUT / "control.json").read_text())
    lists = t1619.stored(ROOT / "results" / "t1619", "GC2a")
    gc = exact_sd(t1600.read(dl, "GC2a"), lists)
    lines, latin = checked(dl, out, CONTROL_TEXT)
    part = subsample(lines, tracked_of(latin), target_of(out), f"{SEED}:sdcheck")
    seconds = {}
    for shuffles in (200, t1633.SHUFFLES):
        full, t1633.SHUFFLES = t1633.SHUFFLES, shuffles
        start = time.perf_counter()
        null = t1633.null_rows(part, latin)
        seconds[shuffles] = time.perf_counter() - start
        t1633.SHUFFLES = full
    sampled = [statistics.pstdev(c) for c in zip(*null)]
    start = time.perf_counter()
    exact = exact_sd(part, latin)
    spent = time.perf_counter() - start
    print(f"one {CONTROL_TEXT} subsample: 200 shuffles {seconds[200]:.1f} s, {t1633.SHUFFLES} shuffles "
          f"{seconds[t1633.SHUFFLES]:.1f} s, exact {spent:.3f} s")
    md = ["# T1637: exact SD against shuffled SD", "",
          "A within-line shuffle's SD of D depends on which words share a line and on line lengths, not on where "
          "a word sits. No observed D is computed.", ""]
    for title, keys, found, shuffled in (("GC2a, all lines, T1633's 10,000 shuffles", stored_control["classes"], gc,
                                          stored_control["sd"]),
                                         (f"One {CONTROL_TEXT} subsample, 10,000 shuffles", list(latin), exact,
                                          sampled)):
        ratios = [a / b for a, b in zip(found, shuffled)]
        md += [f"## {title}", "", f"Exact over shuffled: {min(ratios):.4f} to {max(ratios):.4f}.", "",
               "| Class | Exact | Shuffled |", "|---|---:|---:|"]
        md += [f"| `{k}` | {a:.5f} | {b:.5f} |" for k, a, b in zip(keys, found, shuffled)] + [""]
    write(out, "sdcheck.md", md)


def forecast_draws(lines, lists, target, label):
    """Per null draw, (error of D, exact SD) per class. Each error is one within-line shuffle's D."""
    tracked = tracked_of(lists)
    out = []
    for i in range(FORECAST_SUBSAMPLES):
        part = subsample(lines, tracked, target, f"{SEED}:{label}:{i}")
        sd = exact_sd(part, lists)
        t1600.SEED = f"{SEED}:{label}:shuffle:{i}"
        for shuffle in t1600.shuffled_totals(part, tracked, {"all": (None, None)}, FORECAST_SHUFFLES):
            out.append(([t1600.statistic(p, shuffle["all"])[0] for p in lists.values()], sd))
    t1600.SEED = SEED
    return out


def forecast_values(draws, size):
    out = []
    for j, (errors, sd) in enumerate(draws):
        signs = t1633.signs("forecast", j, len(sd))
        out.append(statistics.fmean(((s * size + e) / v) ** 2 for s, e, v in zip(signs, errors, sd)))
    return out


def smallest_plant(draws, bar):
    for step in itertools.count(1):
        size = step * STEP
        values = forecast_values(draws, size)
        share = sum(v >= bar for v in values) / len(values)
        if share >= FORECAST_SHARE:
            return size, share, values


def run_forecast(dl, out):
    lines, lists = checked(dl, out, CONTROL_TEXT)
    target, bar = target_of(out), reference()
    draws = forecast_draws(lines, lists, target, "forecast")
    size, share, values = smallest_plant(draws, bar)
    at = {}
    for d in (0.03, 0.042, round(size - STEP, 4), size):
        found = forecast_values(draws, d)
        at[f"{d:.4f}"] = {"mean_Qk": statistics.fmean(found), "share": sum(v >= bar for v in found) / len(found)}
    sd = [statistics.fmean(c) for c in zip(*(s for _, s in draws))]
    data = {"reference": bar, "size": round(size, 4), "share": share, "draws": len(draws), "at": at,
            "sd": dict(zip(lists, sd))}
    dump(out, "forecast.json", data)
    md = ["# T1637 plant size forecast", "",
          "From type counts, the words in each line and line lengths. No observed or planted position is read. A "
          "forecast copy's D is the plant (random sign per class) plus the D of one within-line shuffle of a "
          f"{CONTROL_TEXT} subsample. {FORECAST_SUBSAMPLES} subsamples x {FORECAST_SHUFFLES} shuffles.", "",
          f"Smallest size, in steps of {STEP}, at which {FORECAST_SHARE:.0%} or more of copies reach "
          f"Q/k {bar:.4f}: **{size:.4f}**.", "",
          "| Plant per class | Mean Q/k | Copies reaching the reference |", "|---:|---:|---:|"]
    md += [f"| {k} | {v['mean_Qk']:.2f} | {100 * v['share']:.1f}% |" for k, v in at.items()]
    md += ["", "| Class | SD of D |", "|---|---:|"]
    md += [f"| `{k}` | {v:.4f} |" for k, v in data["sd"].items()]
    write(out, "forecast.md", md)


def gate(planted, unplanted):
    return planted >= PASS_BAR and unplanted <= FALSE_BAR


def run_control(dl, out):
    lines, lists = checked(dl, out, CONTROL_TEXT)
    target, bar = target_of(out), reference()
    size = json.loads((out / "forecast.json").read_text())["size"]
    for key, pairs in lists.items():
        t1619.FAMILY[key] = t1619.family_of(pairs)
    t1633.PLANT = size
    ps, means = t1633.calibrate(lines, lists, [START_P] * len(lists))
    tracked = tracked_of(lists)
    arms = {}
    for arm in ("planted", "unplanted"):
        draws = []
        for k in range(DRAWS):
            signs = t1633.signs("planted", k, len(lists))
            moves = list(zip(lists, ps, signs)) if arm == "planted" else []
            copy = t1633.joint_copy(lines, moves, f"{SEED}:{arm}:{k}")
            found = measure(subsample(copy, tracked, target, f"{SEED}:{arm}:sub:{k}"), lists)
            draws.append(found | {"signs": signs if arm == "planted" else None})
        arms[arm] = {"reached": sum(d["Qk"] >= bar for d in draws), "draws": draws}
    passed = gate(arms["planted"]["reached"], arms["unplanted"]["reached"])
    signed = [statistics.fmean(d["signs"][i] * d["D"][i] for d in arms["planted"]["draws"])
              for i in range(len(lists))]
    data = {"reference": bar, "target": target, "size": size, "classes": list(lists), "move_p": ps,
            "calibrated_signed_D": means, "mean_signed_D": signed, "arms": arms, "gate": passed}
    dump(out, "control.json", data)
    md = ["# T1637 control", "",
          f"{CONTROL_TEXT} lines, {len(lists)} classes, subsamples of {target:,} mid-line twin tokens. Planted D "
          f"+/-{size:.4f} per class. Reference Q/k {bar:.4f}.", "",
          f"**Gate: {'passes' if passed else 'control-failed'}.**", "",
          "| Arm | Copies reaching the reference | Bar | Lowest Q/k | Median Q/k | Highest Q/k |",
          "|---|---:|---|---:|---:|---:|"]
    bars = {"planted": f"{PASS_BAR} or more", "unplanted": f"{FALSE_BAR} or fewer"}
    for arm, row in arms.items():
        values = [d["Qk"] for d in row["draws"]]
        md.append(f"| {arm} | {row['reached']} of {DRAWS} | {bars[arm]} | {min(values):.2f} | "
                  f"{statistics.median(values):.2f} | {max(values):.2f} |")
    md += ["", "| Class | Move p | Signed D, 200 calibration copies | Signed D, 20 planted copies |",
           "|---|---:|---:|---:|"]
    md += [f"| `{k}` | {ps[i]:.4f} | {means[i]:+.4f} | {signed[i]:+.4f} |" for i, k in enumerate(lists)]
    write(out, "control.md", md)


def split_by_ending(lists):
    """Classes rebuilt from the pairs that differ in the last ENDING letters, and from the rest."""
    out = {"ending": {}, "stem": {}}
    for key, pairs in lists.items():
        for a, b in pairs:
            at = next(i for i, (x, y) in enumerate(zip(a, b)) if x != y)
            out["ending" if at >= len(a) - ENDING else "stem"].setdefault(key, []).append((a, b))
    return out


def score_text(lines, lists, target, label, bar, parts=True):
    tracked = tracked_of(lists)
    total = sum(n for w, n in t1600.mid_counts(lines).items() if w in tracked)
    draws = [measure(subsample(lines, tracked, target, f"{SEED}:{label}:{k}"), lists)
             for k in range(SUBSAMPLES if total > target else 1)]
    values = [d["Qk"] for d in draws]
    out = {"classes": len(lists), "twin_tokens": total, "used_tokens": min(total, target),
           "subsamples": len(draws), "share": sum(v >= bar for v in values) / len(values),
           "mean": statistics.fmean(values), "median": statistics.median(values), "min": min(values),
           "max": max(values), "Qk": values}
    z2 = [[(d["D"][i] / d["sd"][i]) ** 2 for i in range(len(lists))] for d in draws]
    q = statistics.fmean(map(sum, z2))
    out["by_class"] = {key: {"pairs": len(lists[key]), "D": statistics.fmean(d["D"][i] for d in draws),
                             "sd": statistics.fmean(d["sd"][i] for d in draws),
                             "share_of_Q": statistics.fmean(row[i] for row in z2) / q}
                       for i, key in enumerate(lists)}
    if parts:
        out["parts"] = {}
        for name, part in split_by_ending(lists).items():
            if not part:
                continue
            found = [measure(subsample(lines, tracked, target, f"{SEED}:{label}:{k}"), part)["Qk"]
                     for k in range(len(draws))]
            out["parts"][name] = {"classes": len(part), "pairs": sum(map(len, part.values())),
                                  "mean": statistics.fmean(found)}
    return out


def verdict(unit, prose):
    if unit < FEW:
        return "refuted"
    return "supported" if unit >= SUPPORT_UNIT and prose < FEW else "mixed"


def run_score(dl, out):
    if not json.loads((out / "control.json").read_text())["gate"]:
        raise SystemExit("control-failed: the texts are not scored")
    target, bar = target_of(out), reference()
    whole = json.loads((out / "classes.json").read_text())["gc2a_all_twin_tokens"]
    data = {"reference": bar, "target": target, "texts": {}, "other": {}}
    for name in SCORED:
        data["texts"][name] = score_text(*checked(dl, out, name), target, name, bar)
        print(name, f"share {data['texts'][name]['share']:.3f}", flush=True)
    for name in SCORED:
        lines, lists = checked(dl, out, name, "all")
        data["other"][f"{name}, no 5-pair floor"] = score_text(lines, lists, target, f"{name}:all", bar, parts=False)
    lines, lists = checked(dl, out, "vulgate")
    data["other"][f"vulgate, {whole} tokens"] = score_text(lines, lists, whole, "vulgate:whole", bar, parts=False)
    unit = data["texts"]["vulgate"]["share"]
    prose = statistics.fmean(data["texts"][n]["share"] for n in DECIDING_PROSE)
    data |= {"unit_share": unit, "prose_share": prose, "verdict": verdict(unit, prose)}
    dump(out, "score.json", data)
    md = ["# T1637 score", "", f"Verdict: **{data['verdict']}**.", "",
          f"Reference Q/k {bar:.4f}. Unit lines (Vulgate) reaching it: {100 * unit:.1f}%. Prose lines (mean of "
          f"{' and '.join(DECIDING_PROSE)}): {100 * prose:.1f}%.", "",
          "| Text | Classes | Twin tokens | Used | Subsamples | Mean Q/k | Median | Lowest | Highest | Reaching the "
          "reference | Deciding |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    rows = [(n, r, "yes" if n == "vulgate" or n in DECIDING_PROSE else "no") for n, r in data["texts"].items()]
    rows += [(n, r, "no") for n, r in data["other"].items()]
    md += [f"| {n} | {r['classes']} | {r['twin_tokens']:,} | {r['used_tokens']:,} | {r['subsamples']} | "
           f"{r['mean']:.2f} | {r['median']:.2f} | {r['min']:.2f} | {r['max']:.2f} | {100 * r['share']:.1f}% | "
           f"{d} |" for n, r, d in rows]
    md += ["", "## Ending and stem pairs, not deciding", "",
           f"An ending pair differs in one of its last {ENDING} letters.", "",
           "| Text | Pairs | Classes | Twin pairs | Mean Q/k |", "|---|---|---:|---:|---:|"]
    md += [f"| {n} | {part} | {v['classes']} | {v['pairs']} | {v['mean']:.2f} |"
           for n, r in data["texts"].items() for part, v in r["parts"].items()]
    for name, result in data["texts"].items():
        md += ["", f"## {name}: classes", "", "D and SD are means over the subsamples.", "",
               "| Class X/Y | Twin pairs | D | SD | Share of Q |", "|---|---:|---:|---:|---:|"]
        ranked = sorted(result["by_class"].items(), key=lambda kv: (-kv[1]["share_of_Q"], kv[0]))
        md += [f"| `{k}` | {r['pairs']} | {t1600.fmt(r['D'])} | {r['sd']:.4f} | {100 * r['share_of_Q']:.1f}% |"
               for k, r in ranked]
    write(out, "score.md", md)


def check():
    assert load.fold(["Eũ,", "Iuvat", "Cælum", "ἡ"]) == ["eu", "iuuat", "caelum", "η"]
    assert load.pour(list("abcdefghij"), [4, 2]) == [list("abcd"), list("ef"), list("ghij")]
    lines = [("", "", ["x", "a", "b", "a", "x"]), ("", "", ["x", "b", "c", "x"]), ("", "", ["x", "a", "x"])]
    lists = {"k": [("a", "b")]}
    values = []
    for first in itertools.permutations(["a", "b", "a"]):
        for second in itertools.permutations(["b", "c"]):
            copy = [("", "", ["x", *first, "x"]), ("", "", ["x", *second, "x"]), lines[2]]
            values.append(t1633.observed_row(copy, lists)[0])
    assert abs(exact_sd(lines, lists)[0] - statistics.pstdev(values)) < 1e-12
    assert abs(statistics.fmean(values)) < 1e-12
    cut = subsample(lines, {"a", "b"}, 3, "s")
    assert sum(w is not None for _, _, words in cut for w in words) == 3
    assert [len(w) for _, _, w in cut] == [5, 4, 3]
    assert all(a is None or a == b for (_, _, u), (_, _, v) in zip(cut, lines) for a, b in zip(u, v))
    assert abs(pool_of([0.5, 1.0]).q([1.0, 2.0]) - 8) < 1e-12
    assert split_by_ending({"k": [("eum", "eam"), ("mare", "pare")]}) == \
        {"ending": {"k": [("eum", "eam")]}, "stem": {"k": [("mare", "pare")]}}
    assert t1619.classes({"eum": 30, "eam": 30, "ch": 30, "kh": 30}) == \
        {"a/u": [("eam", "eum")], "c/k": [("ch", "kh")]}
    assert t1619.classes({"at": 30, "ak": 30}) == {"k/t": [("ak", "at")]}
    assert [verdict(0.0, 0.0), verdict(0.5, 0.0), verdict(0.5, 0.01), verdict(0.49, 0.0)] == \
        ["refuted", "supported", "mixed", "mixed"]
    assert gate(18, 1) and not gate(17, 0) and not gate(20, 2)
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1637"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    {"classes": run_classes, "sdcheck": run_sdcheck, "forecast": run_forecast, "control": run_control,
     "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()
