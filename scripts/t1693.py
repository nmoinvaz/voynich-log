"""T1693: do neighboring twin words on a line agree in form? Method: results/t1693/plan.md.

Usage: t1693.py check DL | counts|forecast|control|score FILE DL [--out DIR]
"""
import hashlib
import json
import math
import random
import re
import subprocess
import sys
import types
from itertools import accumulate
from operator import add
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t442_ivtff as iv  # noqa: E402
import t442_load  # noqa: E402

SHA = {"IT2a": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
       "GC2a": "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f",
       "ZL3b": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"}
PAIRS = ("ch", "o", "t")
LABEL = {"ch": "ch / sh", "o": "o / qo", "t": "t / k"}
LOCUS = re.compile(r"<(f\w+)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")
HEADER = re.compile(r"<(f\w+)>\s*<!(.*)>")
MIN_TOKENS, SEED, PERMS = 30, 1693, 10000
TARGET, CALIBRATION, STEPS, COPIES, NEED_COPIES, DRAWS, NEED_DRAWS = 0.03, 200, 20, 1000, 970, 20, 18
Z01, Z05 = 2.3263478740408408, 1.6448536269514722


def raw_lines(dl, name):
    path = Path(dl) / "ivtff" / f"{name}-n.txt"
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA[name]:
        raise SystemExit(f"{name}: unexpected SHA-256")
    return path.read_text(encoding="utf-8").splitlines(keepends=True)


def load(raw, table):
    """T1607's paragraph lines, keeping each word's written place and the separator before it."""
    meta, out = {}, []
    for text in raw:
        header = HEADER.match(text)
        if header:
            meta[header[1]] = dict(re.findall(r"\$(\w)=(\w+)", header[2]))
            continue
        m = LOCUS.match(text.rstrip("\n"))
        if not m or m[3] not in ("@", "+") or not m[4].startswith("P"):
            continue
        toks, seps, pstart, pend = iv.tokens(m[5])
        words = []
        for units in toks:
            native = re.sub(r"@\d{3};", "@", "".join(units))
            word = iv.eva_word(units, table) if table else "".join(units)
            word = word.replace("'", "")
            words.append(None if "?" in word or "?" in native or "!" in native else word)
        kept = [i for i, w in enumerate(words) if w is not None]
        if len(kept) >= 4:
            out.append({"page": m[1], "num": int(m[2]), "loc": m[3], "lang": meta.get(m[1], {}).get("L", "?"),
                        "words": words, "seps": seps, "kept": kept, "pstart": pstart, "pend": pend})
    return out


def gap_loci(dl):
    """Loci with a drawing gap in ZL3b or IT2a, for a file without gap marks."""
    out = set()
    for name in ("ZL3b", "IT2a"):
        for text in raw_lines(dl, name):
            m = LOCUS.match(text.rstrip("\n"))
            if m and m[4].startswith("P") and "-" in iv.tokens(m[5])[1]:
                out.add((m[1], int(m[2])))
    return out


def read(dl, name):
    table = t442_load.tables()["GC"] if name == "GC2a" else None
    lines = load(raw_lines(dl, name), table)
    gaps = gap_loci(dl) if name == "GC2a" else set()
    for line in lines:
        line["unknown_gap"] = (line["page"], line["num"]) in gaps
    return lines


def mid_counts(lines):
    out = {}
    for line in lines:
        for i in line["kept"][1:-1]:
            word = line["words"][i]
            out[word] = out.get(word, 0) + 1
    return out


def partners(pair, word):
    if pair == "ch":
        return ["sh" + word[2:]] if word.startswith("ch") else []
    if pair == "o":
        return ["q" + word] if word.startswith("o") else []
    return [word[:i] + "k" + word[i + 1:] for i, c in enumerate(word) if c == "t"]


def twins(counts):
    return {p: sorted({(a, b) for a in counts if counts[a] >= MIN_TOKENS
                       for b in partners(p, a) if counts.get(b, 0) >= MIN_TOKENS}) for p in PAIRS}


def word_index(lists):
    """word -> [(pair, twin number, 1 for the A form)]."""
    out = {}
    for pair in PAIRS:
        seen = set()
        for number, (a, b) in enumerate(lists[pair]):
            for word, label in ((a, 1), (b, 0)):
                if word in seen:
                    raise ValueError(f"{pair}: {word} is in two twins")
                seen.add(word)
                out.setdefault(word, []).append((pair, number, label))
    return out


def third(i, n):
    return min(2, 3 * i // (n - 1))


def build(lines, lists):
    """Slots (a token in one pair), their strata and the units. `seen` holds the manuscript's forms."""
    index = word_index(lists)
    seen, stratum_of, keys, slot_at, mid = [], [], {}, {}, []
    for number, line in enumerate(lines):
        n = len(line["kept"])
        for rank, i in enumerate(line["kept"]):
            for pair, twin, label in index.get(line["words"][i], ()):
                slot = len(seen)
                slot_at[number, i, pair] = slot
                seen.append(label)
                keys.setdefault((pair, twin, line["page"], third(rank, n)), []).append(slot)
                stratum_of.append((pair, twin))
                mid.append(0 < rank < n - 1)
    units = {d: [] for d in ("1", "2", "3", "break")}
    same_twin = 0

    def join(kind, line, a, b):
        nonlocal same_twin
        for pair in PAIRS:
            x, y = slot_at.get((*a, pair)), slot_at.get((*b, pair))
            if x is None or y is None:
                continue
            if stratum_of[x] == stratum_of[y]:
                same_twin += kind == "1"
                continue
            units[kind].append({"a": x, "b": y, "pair": pair, "lang": line["lang"], "mid": mid[x] and mid[y],
                                "twins": (stratum_of[x][1], stratum_of[y][1])})

    for number, line in enumerate(lines):
        for i in line["kept"]:
            for d in (1, 2, 3):
                j = i + d
                if j >= len(line["words"]) or line["words"][j] is None:
                    continue
                if line["unknown_gap"] or "-" in line["seps"][i + 1:j + 1]:
                    continue
                join(str(d), line, (number, i), (number, j))
        if number + 1 < len(lines):
            next_ = lines[number + 1]
            same_paragraph = (next_["page"] == line["page"] and next_["num"] == line["num"] + 1 and next_["loc"] == "+"
                              and not line["pend"] and not next_["pstart"])
            if same_paragraph and line["kept"][-1] == len(line["words"]) - 1 and next_["kept"][0] == 0:
                join("break", line, (number, line["kept"][-1]), (number + 1, 0))
    return {"seen": seen, "strata": [keys[k] for k in sorted(keys)], "units": units, "same_twin": same_twin}


def margins(design, labels):
    return [sum(labels[s] for s in slots) for slots in design["strata"]]


def moments(design, units, labels, ones):
    """(observed agreements, exact mean and variance over permutations of the second words' forms, weights)."""
    weight = {}
    agree = fixed = 0
    for u in units:
        x, y = labels[u["a"]], labels[u["b"]]
        agree += x == y
        fixed += 1 - x
        weight[u["b"]] = weight.get(u["b"], 0) + 2 * x - 1
    mean, var, rows = fixed, 0.0, []
    for slots, k in zip(design["strata"], ones):
        w = [weight[s] for s in slots if s in weight]
        if not w:
            continue
        n, total, squares = len(slots), sum(w), sum(v * v for v in w)
        mean += k * total / n
        if n > 1:
            var += k * (n - k) / (n * (n - 1)) * (squares - total * total / n)
        rows.append((n, k, w))
    return agree, mean, var, fixed, rows


def law(n, k, plus, minus, cache={}):
    """Values and cumulative weights of (ones dealt to +1 places) minus (ones dealt to -1 places)."""
    key = n, k, plus, minus
    if key not in cache:
        rest, out = n - plus - minus, {}
        for a in range(min(plus, k) + 1):
            for b in range(min(minus, k - a) + 1):
                if k - a - b <= rest:
                    ways = math.comb(plus, a) * math.comb(minus, b) * math.comb(rest, k - a - b)
                    out[a - b] = out.get(a - b, 0) + ways
        values = sorted(out)
        cache[key] = values, list(accumulate(out[v] for v in values))
    return cache[key]


def permutation_test(design, units, labels, rng, perms=PERMS):
    """Each stratum's sum is drawn from its exact law, which is the law a shuffle of its forms gives."""
    agree, mean, var, fixed, rows = moments(design, units, labels, margins(design, labels))
    totals = [fixed] * perms
    for n, k, w in rows:
        if any(v not in (-1, 1) for v in w if v):
            raise ValueError("a place holds the second word of two units")
        values, cumulative = law(n, k, w.count(1), w.count(-1))
        if len(values) == 1:
            totals = [t + values[0] for t in totals] if values[0] else totals
        else:
            totals = list(map(add, totals, rng.choices(values, cum_weights=cumulative, k=perms)))
    expected = sum(totals) / perms
    hits = sum(t >= agree for t in totals)
    return {"units": len(units), "agree": agree, "expected": expected, "excess": agree - expected,
            "excess_share": (agree - expected) / len(units), "expected_share": expected / len(units), "hits": hits,
            "p": (1 + hits) / (1 + perms), "exact_mean": mean, "exact_sd": math.sqrt(var)}


def copy_labels(design, ones, rng, c):
    """Forms redealt within each stratum; then each second word takes the first's form with probability c."""
    labels = [0] * len(design["seen"])
    for slots, k in zip(design["strata"], ones):
        for s in rng.sample(slots, k):
            labels[s] = 1
    for u in design["units"]["1"]:
        if rng.random() < c:
            labels[u["b"]] = labels[u["a"]]
    return labels


def approx(design, labels):
    """(excess share, z) of one copy from the exact moments, with a continuity correction."""
    units = design["units"]["1"]
    agree, mean, var, _, _ = moments(design, units, labels, margins(design, labels))
    return (agree - mean) / len(units), (agree - 0.5 - mean) / math.sqrt(var)


def copies(design, ones, name, stage, count, c):
    return [approx(design, copy_labels(design, ones, random.Random(f"{SEED}:{stage}:{name}:{k}"), c))
            for k in range(count)]


def solve(low, high, below):
    for _ in range(STEPS):
        middle = (low + high) / 2
        low, high = (middle, high) if below(middle) else (low, middle)
    return (low + high) / 2


def dump(out, name, data):
    out.mkdir(parents=True, exist_ok=True)
    (out / name).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def load_json(out, name):
    return json.loads((out / name).read_text(encoding="utf-8"))


def design_of(dl, name):
    lines = read(dl, name)
    lists = twins(mid_counts(lines))
    return lines, lists, build(lines, lists)


def counts_record(lines, lists, design):
    counts = mid_counts(lines)
    rows = {p: [{"a": a, "b": b, "a_mid_tokens": counts[a], "b_mid_tokens": counts[b], "units_first": 0,
                 "units_second": 0} for a, b in lists[p]] for p in PAIRS}
    for u in design["units"]["1"]:
        rows[u["pair"]][u["twins"][0]]["units_first"] += 1
        rows[u["pair"]][u["twins"][1]]["units_second"] += 1
    return {"lines": len(lines), "lines_with_unknown_gap": sum(l["unknown_gap"] for l in lines), "twins": rows,
            "units": {d: {p: sum(u["pair"] == p for u in v) for p in PAIRS} for d, v in design["units"].items()},
            "mid_line_units": sum(u["mid"] for u in design["units"]["1"]),
            "same_twin_neighbors_left_out": design["same_twin"]}


def committed_design(dl, name, out):
    lines, lists, design = design_of(dl, name)
    if load_json(out, f"counts_{name}.json") != counts_record(lines, lists, design):
        raise ValueError("counts differ from the committed file")
    return design


def run_counts(dl, name, out):
    dump(out, f"counts_{name}.json", counts_record(*design_of(dl, name)))


def run_forecast(dl, name, out):
    design = committed_design(dl, name, out)
    ones = margins(design, design["seen"])

    def mean_excess(c):
        return sum(e for e, _ in copies(design, ones, name, "calibrate", CALIBRATION, c)) / CALIBRATION

    def passing(c):
        return sum(z > Z01 for _, z in copies(design, ones, name, "forecast", COPIES, c))

    c = solve(0.0, 0.5, lambda c: mean_excess(c) < TARGET)
    planted = copies(design, ones, name, "forecast", COPIES, c)
    unplanted = copies(design, ones, name, "calibration-null", COPIES, 0.0)
    above = sum(z > Z01 for _, z in planted)
    data = {"c": c, "target_excess_share": TARGET, "calibrated_excess_share": mean_excess(c), "copies": COPIES,
            "p_below_01": above, "need": NEED_COPIES, "pass": above >= NEED_COPIES,
            "planted_mean_excess_share": sum(e for e, _ in planted) / COPIES,
            "unplanted_mean_excess_share": sum(e for e, _ in unplanted) / COPIES,
            "unplanted_p_below_01": sum(z > Z01 for _, z in unplanted),
            "unplanted_p_below_05": sum(z > Z05 for _, z in unplanted),
            "unplanted_mean_z": sum(z for _, z in unplanted) / COPIES,
            "unplanted_mean_z_squared": sum(z * z for _, z in unplanted) / COPIES}
    if not data["pass"]:
        c97 = solve(c, 1.0, lambda c: passing(c) < NEED_COPIES)
        data["c_for_97"] = c97
        data["excess_share_for_97"] = sum(e for e, _ in copies(design, ones, name, "forecast", COPIES, c97)) / COPIES
    dump(out, f"forecast_{name}.json", data)


def run_control(dl, name, out):
    forecast = load_json(out, f"forecast_{name}.json")
    if not forecast["pass"]:
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    design = committed_design(dl, name, out)
    ones = margins(design, design["seen"])
    data = {"need": NEED_DRAWS, "c": forecast["c"]}
    for arm, c in (("planted", forecast["c"]), ("unplanted", 0.0)):
        runs = []
        for k in range(DRAWS):
            labels = copy_labels(design, ones, random.Random(f"{SEED}:{arm}:{name}:{k}"), c)
            r = permutation_test(design, design["units"]["1"], labels, random.Random(f"{SEED}:{arm}:{name}:{k}:perm"))
            runs.append({"excess_share": r["excess_share"], "p": r["p"]})
        data[arm] = {"draws": runs, "p_below_01": sum(r["p"] < .01 for r in runs),
                     "p_below_05": sum(r["p"] < .05 for r in runs)}
    data["pass"] = data["planted"]["p_below_01"] >= NEED_DRAWS
    dump(out, f"control_{name}.json", data)


def run_score(dl, name, out):
    for gate in ("IT2a", name):
        if not load_json(out, f"control_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: the positive control failed, so {name} is not scored")
    design = committed_design(dl, name, out)
    seen = design["seen"]
    deciding = permutation_test(design, design["units"]["1"], seen, random.Random(SEED))
    rows = []
    for distance, units in design["units"].items():
        for language in ("all", "A", "B"):
            for pair in ("pooled", *PAIRS):
                chosen = [u for u in units if language in ("all", u["lang"]) and pair in ("pooled", u["pair"])]
                if not chosen:
                    continue
                key = f"{name}:{distance}:{language}:{pair}"
                r = permutation_test(design, chosen, seen, random.Random(f"{SEED}:{key}"))
                rows.append({"distance": distance, "language": language, "pair": pair, **r})
    mid = [u for u in design["units"]["1"] if u["mid"]]
    p = deciding["p"]
    dump(out, f"score_{name}.json", {
        "deciding": deciding, "verdict": "supported" if p < .01 else "refuted" if p > .05 else "mixed",
        "rows_not_deciding": rows,
        "both_words_mid_line_not_deciding": permutation_test(design, mid, seen, random.Random(f"{SEED}:{name}:mid"))})


def check(dl):
    def blob(spec):
        return subprocess.run(["git", "-C", str(ROOT), "show", spec], check=True, capture_output=True, text=True).stdout

    toy = ["<f1r>      <! $L=A>", "<f1r.1,@P0>  <%>chy.shy,shy<->chy.?.chy", "<f1r.2,+P0>  shy.chy.shy.chy<$>"]
    lines = load(toy, None)
    for line in lines:
        line["unknown_gap"] = False
    assert lines[0]["kept"] == [0, 1, 2, 3, 5] and lines[0]["seps"][3] == "-"
    design = build(lines, {"ch": [("chy", "shy"), ("chey", "shey")], "o": [], "t": []})
    assert design["same_twin"] == 5 and not design["units"]["1"] and len(design["seen"]) == 9
    toy = ["<f1r>      <! $L=A>", "<f1r.1,@P0>  <%>cha.shb.chb.sha"]
    lines = load(toy, None)
    lines[0]["unknown_gap"] = False
    design = build(lines, {"ch": [("cha", "sha"), ("chb", "shb")], "o": [], "t": []})
    assert [(u["a"], u["b"]) for u in design["units"]["1"]] == [(0, 1), (2, 3)]
    assert [(u["a"], u["b"]) for u in design["units"]["3"]] == []
    assert [third(i, 4) for i in range(4)] == [0, 1, 2, 2] and third(2, 7) == 1

    # exact mean, variance and law against every permutation
    design = {"strata": [[0, 1], [2, 3, 4, 5]], "seen": [1, 0, 1, 0, 0, 1]}
    units = [{"a": 0, "b": 2}, {"a": 1, "b": 3}, {"a": 0, "b": 4}]
    from itertools import permutations
    every = [(1, 0) + p for p in permutations((1, 0, 0, 1))]
    values = [sum(y[u["a"]] == y[u["b"]] for u in units) for y in every]
    mean = sum(values) / len(values)
    agree, exact, var, _, _ = moments(design, units, design["seen"], margins(design, design["seen"]))
    assert agree == 2 and abs(exact - mean) < 1e-12 and abs(var - sum((v - mean) ** 2 for v in values) / len(values)) < 1e-12
    r = permutation_test(design, units, design["seen"], random.Random(1))
    assert abs(r["expected"] - mean) < .03 and abs(r["hits"] / PERMS - sum(v >= agree for v in values) / len(values)) < .02

    for name in ("IT2a", "GC2a"):
        t1600 = types.ModuleType("t1600")
        t1600.__file__ = str(ROOT / "scripts" / "t1600.py")
        exec(compile(blob("origin/runs/i1203-t1600:scripts/t1600.py"), "t1600", "exec"), t1600.__dict__)
        table = t442_load.tables()["GC"] if name == "GC2a" else None
        theirs = t1600.load(raw_lines(dl, name), table)
        ours = [(l["lang"], [l["words"][i] for i in l["kept"]]) for l in read(dl, name)]
        assert ours == [(lang, words) for lang, _, words in theirs], name
        lists = twins(mid_counts(read(dl, name)))
        if name == "GC2a":
            stored = json.loads(blob("origin/runs/i1210-t1607:results/t1607/pairs.json"))["GC2a"]["pairs"]
            assert lists == {p: [(a, b) for a, b, _, _ in stored[p]] for p in PAIRS}
        else:
            assert [len(lists[p]) for p in PAIRS] == [18, 23, 24]  # T1631 had 22 t twins without cth/ckh
            assert {("chcthy", "chckhy"), ("shcthy", "shckhy")} <= set(lists["t"])
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1693"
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
