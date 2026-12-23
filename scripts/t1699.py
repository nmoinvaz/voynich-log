"""T1699: do twin forms of one pair agree between words 2 to 4 apart on a line? Method: results/t1699/plan.md.

Usage: t1699.py check DL | counts|forecast|control|score FILE DL [--out DIR]
"""
import json
import math
import random
import re
import subprocess
import sys
import types
from collections import Counter
from itertools import accumulate, combinations, permutations
from operator import add
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t442_load  # noqa: E402
import t1693 as t  # noqa: E402

FILES, DECIDER = ("ZL3b", "IT2a", "GC2a"), "ZL3b"
PAIRS = t.PAIRS
SEED, PERMS, SD = 1699, 10000, 0.6
COPIES, NEED_COPIES, DRAWS, NEED_DRAWS = 1000, 970, 20, 18
Z01, Z05 = t.Z01, t.Z05
DISTANCES, DECIDING = ("1", "2", "3", "4", "5", "6"), ("2", "3", "4")
KINDS = (*DISTANCES, "adjacent")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d{3};|.")


def build(lines, lists):
    """Slots (a token in one pair), their strata and the units. `seen` holds the manuscript's forms."""
    index = t.word_index(lists)
    seen, stratum_of, group, back, keys, slot_at = [], [], [], [], {}, {}
    for number, line in enumerate(lines):
        n, words = len(line["kept"]), line["words"]
        for rank, i in enumerate(line["kept"]):
            for pair, twin, label in index.get(words[i], ()):
                slot = len(seen)
                slot_at[number, i, pair] = slot
                seen.append(label)
                keys.setdefault((pair, twin, line["page"], t.third(rank, n)), []).append(slot)
                stratum_of.append((pair, twin))
                group.append((number, pair))
                back.append(tuple(GLYPH.findall(words[i - int(d)])[-1] if i >= int(d) and words[i - int(d)] else ""
                                  for d in DISTANCES))
    units = {k: [] for k in KINDS}
    same_twin = dict.fromkeys(KINDS, 0)

    def join(kind, line, a, b):
        for pair in PAIRS:
            x, y = slot_at.get((*a, pair)), slot_at.get((*b, pair))
            if x is None or y is None:
                continue
            if stratum_of[x] == stratum_of[y]:
                same_twin[kind] += 1
                continue
            units[kind].append({"a": x, "b": y, "pair": pair, "lang": line["lang"]})

    for number, line in enumerate(lines):
        for i in line["kept"]:
            for d in DISTANCES:
                j = i + int(d)
                if j >= len(line["words"]) or line["words"][j] is None:
                    continue
                if line["unknown_gap"] or "-" in line["seps"][i + 1:j + 1]:
                    continue
                join(d, line, (number, i), (number, j))
        if number + 1 < len(lines):
            next_ = lines[number + 1]
            if (next_["page"] == line["page"] and next_["num"] == line["num"] + 1 and next_["loc"] == "+"
                    and not line["pend"] and not next_["pstart"]):
                for i in line["kept"]:
                    if i in next_["kept"]:
                        join("adjacent", line, (number, i), (number + 1, i))
    return {"seen": seen, "strata": [keys[k] for k in sorted(keys)], "keys": sorted(keys), "group": group,
            "back": back, "units": units, "same_twin": same_twin}


def held(design, distance):
    """The same design with each stratum split by the last glyph of the word `distance` places back."""
    k = DISTANCES.index(distance)
    strata = {}
    for number, slots in enumerate(design["strata"]):
        for s in slots:
            strata.setdefault((number, design["back"][s][k]), []).append(s)
    return {**design, "strata": [strata[key] for key in sorted(strata)]}


def deciding_units(design):
    return [u for d in DECIDING for u in design["units"][d]]


def law(n, k, counts, cache={}):
    """Values and cumulative ways of the summed weight when k of n places are ones.

    `counts` holds (weight, places) for the places with a nonzero weight.
    """
    key = n, k, counts
    if key not in cache:
        states, rest = {(0, 0): 1}, n
        for weight, places in counts:
            rest -= places
            new = {}
            for (used, total), ways in states.items():
                for a in range(min(places, k - used) + 1):
                    cell = used + a, total + a * weight
                    new[cell] = new.get(cell, 0) + ways * math.comb(places, a)
            states = new
        out = {}
        for (used, total), ways in states.items():
            if k - used <= rest:
                out[total] = out.get(total, 0) + ways * math.comb(rest, k - used)
        values = sorted(out)
        cache[key] = values, list(accumulate(out[v] for v in values))
    return cache[key]


def laws(rows):
    for n, k, w in rows:
        yield law(n, k, tuple(sorted(Counter(v for v in w if v).items())))


def permutation_test(design, units, labels, rng, perms=PERMS):
    """A unit's second form is permuted within its stratum and its first form is held as observed."""
    agree, mean, var, fixed, rows = t.moments(design, units, labels, t.margins(design, labels))
    totals = [fixed] * perms
    for values, cumulative in laws(rows):
        if len(values) == 1:
            totals = [v + values[0] for v in totals] if values[0] else totals
        else:
            totals = list(map(add, totals, rng.choices(values, cum_weights=cumulative, k=perms)))
    expected = sum(totals) / perms
    hits = sum(v >= agree for v in totals)
    return {"units": len(units), "agree": agree, "expected": expected, "excess": agree - expected,
            "excess_share": (agree - expected) / len(units), "expected_share": expected / len(units), "hits": hits,
            "p": (1 + hits) / (1 + perms), "exact_mean": mean, "exact_sd": math.sqrt(var)}


def exact_p(design, units, labels):
    """The tail of the same permutation law, convolved over strata, so it has no seed."""
    agree, _, _, fixed, rows = t.moments(design, units, labels, t.margins(design, labels))
    low, dist = fixed, [1.0]
    for values, cumulative in laws(rows):
        first = values[0]
        out = [0.0] * (len(dist) + values[-1] - first)
        for value, ways in zip(values, [b - a for a, b in zip([0, *cumulative], cumulative)]):
            share = ways / cumulative[-1]
            for i, p in enumerate(dist, value - first):
                out[i] += p * share
        low, dist = low + first, out
    return sum(p for total, p in enumerate(dist, low) if total >= agree)


def draw(weights, k, rng):
    """k places out of len(weights), each set drawn in proportion to the product of its weights."""
    n = len(weights)
    e = [[1.0] + [0.0] * k for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        row, below, w = e[i], e[i + 1], weights[i]
        for j in range(1, k + 1):
            row[j] = below[j] + w * below[j - 1]
    chosen = []
    for i in range(n):
        if not k:
            break
        if rng.random() * e[i][k] < weights[i] * e[i + 1][k - 1]:
            chosen.append(i)
            k -= 1
    return chosen


def copy_labels(design, ones, rng, sd):
    """Forms redealt within each stratum, leaning by a normal log-odds shift shared by one line and pair."""
    lean, labels, group = {}, [0] * len(design["seen"]), design["group"]
    for slots, k in zip(design["strata"], ones):
        weights = []
        for s in slots:
            if group[s] not in lean:
                lean[group[s]] = math.exp(rng.gauss(0, sd))
            weights.append(lean[group[s]])
        for i in draw(weights, k, rng):
            labels[slots[i]] = 1
    return labels


def approx(design, units, labels):
    """(excess share, z) of one copy from the exact moments, with a continuity correction."""
    agree, mean, var, _, _ = t.moments(design, units, labels, t.margins(design, labels))
    return (agree - mean) / len(units), (agree - 0.5 - mean) / math.sqrt(var)


def design_of(dl, name):
    lines = t.read(dl, name)
    lists = t.twins(t.mid_counts(lines))
    return lines, lists, build(lines, lists)


def counts_record(lines, lists, design):
    counts = t.mid_counts(lines)

    def tally(units):
        return {language: {p: sum(u["pair"] == p and language in ("all", u["lang"]) for u in units) for p in PAIRS}
                for language in ("all", "A", "B")}

    units = {k: tally(v) for k, v in design["units"].items()}
    units["2-4"] = tally(deciding_units(design))
    return {"lines": len(lines), "lines_with_unknown_gap": sum(l["unknown_gap"] for l in lines),
            "twins": {p: [{"a": a, "b": b, "a_mid_tokens": counts[a], "b_mid_tokens": counts[b]} for a, b in lists[p]]
                      for p in PAIRS},
            "tokens_in_a_pair": len(design["seen"]), "units": units, "same_twin_left_out": design["same_twin"]}


def committed_design(dl, name, out):
    lines, lists, design = design_of(dl, name)
    if t.load_json(out, f"counts_{name}.json") != counts_record(lines, lists, design):
        raise ValueError("counts differ from the committed file")
    return design


def run_counts(dl, name, out):
    t.dump(out, f"counts_{name}.json", counts_record(*design_of(dl, name)))


def run_forecast(dl, name, out):
    design = committed_design(dl, name, out)
    units, ones = deciding_units(design), t.margins(design, design["seen"])

    def copies(stage, sd):
        return [approx(design, units, copy_labels(design, ones, random.Random(f"{SEED}:{stage}:{name}:{k}"), sd))
                for k in range(COPIES)]

    def summary(rows):
        return {"mean_excess_share": sum(e for e, _ in rows) / COPIES, "p_below_01": sum(z > Z01 for _, z in rows),
                "p_below_05": sum(z > Z05 for _, z in rows), "mean_z": sum(z for _, z in rows) / COPIES,
                "mean_z_squared": sum(z * z for _, z in rows) / COPIES}

    planted = summary(copies("forecast", SD))
    data = {"sd": SD, "copies": COPIES, "need": NEED_COPIES, "planted": planted,
            "unplanted": summary(copies("calibration-null", 0.0)), "pass": planted["p_below_01"] >= NEED_COPIES}
    if not data["pass"]:
        sd = t.solve(SD, 6.0, lambda sd: summary(copies("forecast", sd))["p_below_01"] < NEED_COPIES)
        data["sd_for_97"] = sd
        data["at_sd_for_97"] = summary(copies("forecast", sd))
    t.dump(out, f"forecast_{name}.json", data)


def run_control(dl, name, out):
    if not t.load_json(out, f"forecast_{name}.json")["pass"]:
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    design = committed_design(dl, name, out)
    units, ones = deciding_units(design), t.margins(design, design["seen"])
    data = {"need": NEED_DRAWS, "sd": SD}
    for arm, sd in (("planted", SD), ("unplanted", 0.0)):
        runs = []
        for k in range(DRAWS):
            labels = copy_labels(design, ones, random.Random(f"{SEED}:{arm}:{name}:{k}"), sd)
            r = permutation_test(design, units, labels, random.Random(f"{SEED}:{arm}:{name}:{k}:perm"))
            runs.append({"excess_share": r["excess_share"], "p": r["p"]})
        data[arm] = {"draws": runs, "p_below_01": sum(r["p"] < .01 for r in runs),
                     "p_below_05": sum(r["p"] < .05 for r in runs)}
    data["pass"] = data["planted"]["p_below_01"] >= NEED_DRAWS
    t.dump(out, f"control_{name}.json", data)


def chosen(units, language, pair):
    return [u for u in units if language in ("all", u["lang"]) and pair in ("pooled", u["pair"])]


def run_score(dl, name, out):
    for gate in (DECIDER, name):
        if not t.load_json(out, f"control_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: the positive control failed, so {name} is not scored")
    design = committed_design(dl, name, out)
    seen = design["seen"]
    units = deciding_units(design)
    deciding = permutation_test(design, units, seen, random.Random(SEED))
    p = deciding["p"]
    rows = []
    for kind, pool in [*design["units"].items(), ("2-4", units)]:
        for language in ("all", "A", "B"):
            for pair in ("pooled", *PAIRS):
                some = chosen(pool, language, pair)
                if some:
                    r = permutation_test(design, some, seen, random.Random(f"{SEED}:{name}:{kind}:{language}:{pair}"))
                    rows.append({"distance": kind, "language": language, "pair": pair, **r})
    held_rows = []
    for d in DISTANCES:
        split = held(design, d)
        for pair in ("pooled", *PAIRS):
            some = chosen(design["units"][d], "all", pair)
            if some:
                r = permutation_test(split, some, seen, random.Random(f"{SEED}:{name}:held:{d}:{pair}"))
                held_rows.append({"distance": d, "pair": pair, **r})
    pooled = [r for r in held_rows if r["pair"] == "pooled" and r["distance"] in DECIDING]
    excess, total = sum(r["agree"] - r["exact_mean"] for r in pooled), sum(r["units"] for r in pooled)
    t.dump(out, f"score_{name}.json", {
        "deciding": deciding, "exact_p_not_deciding": exact_p(design, units, seen),
        "verdict": "supported" if p < .01 else "refuted" if p > .05 else "mixed",
        "rows_not_deciding": rows, "last_glyph_held_not_deciding": held_rows,
        "last_glyph_held_2_to_4_not_deciding": {"units": total, "excess": excess, "excess_share": excess / total}})


def check(dl):
    def blob(spec):
        return subprocess.run(["git", "-C", str(ROOT), "show", spec], check=True, capture_output=True, text=True).stdout

    toy = ["<f1r>      <! $L=A>",
           "<f1r.1,@P0>  <%>cha.shb.chb.sha.cha<->shb",
           "<f1r.2,+P0>  shb.cha.chc.shc<$>",
           "<f1r.3,@P0>  <%>shb.cha.chc.shc"]
    lines = t.load(toy, None)
    for line in lines:
        line["unknown_gap"] = False
    lists = {"ch": [("cha", "sha"), ("chb", "shb"), ("chc", "shc")], "o": [], "t": []}
    design = build(lines, lists)
    pairs = {k: [(u["a"], u["b"]) for u in v] for k, v in design["units"].items()}
    assert pairs["2"] == [(0, 2), (1, 3), (2, 4), (6, 8), (7, 9), (10, 12), (11, 13)]
    assert pairs["3"] == [(1, 4), (6, 9), (10, 13)] and pairs["4"] == [] and pairs["5"] == []
    assert design["same_twin"]["2"] == 0 and design["same_twin"]["3"] == 1 and design["same_twin"]["4"] == 1
    assert pairs["adjacent"] == [(0, 6), (1, 7), (2, 8), (3, 9)] and design["same_twin"]["adjacent"] == 0
    assert design["back"][2][:2] == ("b", "a")
    split = held(design, "1")["strata"]
    assert sorted(s for slots in split for s in slots) == list(range(len(design["seen"])))

    # law and exact mean, variance and tail against every permutation, with a place second in two units
    for n, k, w in ((5, 2, [2, -1, -1]), (6, 3, [3, 1, -2, 2]), (4, 1, [1, 1, -1, -1])):
        full = w + [0] * (n - len(w))
        brute = Counter(sum(full[i] for i in c) for c in combinations(range(n), k))
        values, cumulative = law(n, k, tuple(sorted(Counter(w).items())))
        assert dict(zip(values, (b - a for a, b in zip([0, *cumulative], cumulative)))) == brute
    assert law(9, 4, ((-1, 2), (1, 3))) == t.law(9, 4, 3, 2)
    toy_design = {"strata": [[0, 1], [2, 3, 4, 5]], "seen": [1, 0, 1, 0, 0, 1]}
    units = [{"a": 0, "b": 2}, {"a": 1, "b": 2}, {"a": 0, "b": 3}, {"a": 0, "b": 4}, {"a": 1, "b": 4}]
    every = [(1, 0) + p for p in permutations((1, 0, 0, 1))]
    values = [sum(y[u["a"]] == y[u["b"]] for u in units) for y in every]
    mean = sum(values) / len(values)
    agree, exact, var, _, _ = t.moments(toy_design, units, toy_design["seen"], t.margins(toy_design, toy_design["seen"]))
    assert abs(exact - mean) < 1e-12 and abs(var - sum((v - mean) ** 2 for v in values) / len(values)) < 1e-12
    tail = sum(v >= agree for v in values) / len(values)
    assert abs(exact_p(toy_design, units, toy_design["seen"]) - tail) < 1e-12
    r = permutation_test(toy_design, units, toy_design["seen"], random.Random(1))
    assert abs(r["expected"] - mean) < .05 and abs(r["hits"] / PERMS - tail) < .02

    # the planted draw against its exact probabilities
    weights, rng = [1.0, 2.0, 2.0, 0.5], random.Random(2)
    sets = list(combinations(range(4), 2))
    share = [math.prod(weights[i] for i in c) for c in sets]
    got = Counter(tuple(draw(weights, 2, rng)) for _ in range(40000))
    assert all(abs(got[c] / 40000 - s / sum(share)) < .01 for c, s in zip(sets, share))
    assert draw(weights, 0, rng) == [] and draw(weights, 4, rng) == [0, 1, 2, 3]

    # loader and twin lists against T1607's on origin/main
    t1600 = types.ModuleType("t1600")
    t1600.__file__ = str(ROOT / "scripts" / "t1600.py")
    exec(compile(blob("origin/main:scripts/t1600.py"), "t1600", "exec"), t1600.__dict__)
    stored = json.loads(blob("origin/main:results/t1607/pairs.json"))
    for name in FILES:
        table = t442_load.tables()["GC"] if name == "GC2a" else None
        theirs = t1600.load(t.raw_lines(dl, name), table)
        lines = t.read(dl, name)
        assert [(l["lang"], [l["words"][i] for i in l["kept"]]) for l in lines] == [(a, w) for a, _, w in theirs], name
        lists = t.twins(t.mid_counts(lines))
        if name in stored:
            assert lists == {p: [(a, b) for a, b, _, _ in stored[name]["pairs"][p]] for p in PAIRS}, name

    # distances 1 to 3 of IT2a, already seen, against T1693's committed values
    design = design_of(dl, "IT2a")[2]
    score = t.load_json(ROOT / "results" / "t1693", "score_IT2a.json")
    ones = t.margins(design, design["seen"])
    for row in score["rows_not_deciding"]:
        if row["language"] == "all" and row["pair"] == "pooled" and row["distance"] != "break":
            units = design["units"][row["distance"]]
            agree, mean, var, _, _ = t.moments(design, units, design["seen"], ones)
            assert (len(units), agree) == (row["units"], row["agree"]), row["distance"]
            assert abs(mean - row["exact_mean"]) < 1e-9 and abs(math.sqrt(var) - row["exact_sd"]) < 1e-9
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1699"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args[0] == "check":
        return check(args[1])
    phase, name, dl = args
    {"counts": run_counts, "forecast": run_forecast, "control": run_control, "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()
