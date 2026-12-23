"""T1694: does a run-length twin take its longer form more often after a long run of the same stroke?

Method: results/t1694/plan.md.

Usage: t1694_run.py check | counts|forecast|control|score DL [--out DIR]
"""
import json
import math
import os
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402
import t1663  # noqa: E402
import t1679  # noqa: E402
import t442_ivtff as iv  # noqa: E402
import t442_load  # noqa: E402

FILES = ("IT2a", "GC2a")
ZL_SHA = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
OTHER = {"e": "i", "i": "e"}
READINGS = ("same stroke", "other stroke", "literal word type")
PERMS, NULL_SEED, FORECAST_SEED, CONTROL_SEED, NULL_ARM_SEED = 10000, 1694, 16941, 16942, 16943
TARGET, COPIES, NEED_COPIES, DRAWS, NEED_DRAWS = 0.04, 1000, 970, 20, 18
SLACK, MAX_THETA = 1e-12, 50.0


def lower_priority():
    if sys.platform != "win32":
        os.nice(10)
        return
    import ctypes
    from ctypes import wintypes
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    kernel.SetPriorityClass.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    if not kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000):
        raise ctypes.WinError(ctypes.get_last_error())


def parse(raw, table):
    """(page, locus number, words with None for unreadable ones, gap-before flags) per T1607 loader line."""
    for line in raw:
        m = t1600.LOCUS.match(line.rstrip("\n"))
        if not m or m[3] not in "@+" or not m[4].startswith("P"):
            continue
        toks, seps = iv.tokens(m[5])[:2]
        words = []
        for units in toks:
            native = re.sub(r"@\d{3};", "@", "".join(units))
            word = iv.eva_word(units, table) if table else "".join(units)
            word = word.replace("'", "")
            words.append(None if "?" in word or "?" in native or "!" in native else word)
        if sum(w is not None for w in words) >= 4:
            yield m[1], int(m[2]), words, [s == "-" for s in seps]


def gap_loci(dl):
    """(page, locus number) of paragraph lines with a drawing gap in ZL3b or IT2a."""
    out = set()
    for name, digest in (("ZL3b", ZL_SHA), ("IT2a", t1663.SHA["IT2a"])):
        path = Path(dl) / "ivtff" / f"{name}-n.txt"
        if t1663.sha(path) != digest:
            raise SystemExit(f"{name}: unexpected SHA-256")
        for line in path.read_text(encoding="utf-8").splitlines():
            m = t1600.LOCUS.match(line)
            if m and m[4].startswith("P") and "-" in iv.tokens(m[5])[1]:
                out.add((m[1], int(m[2])))
    return out


def read_lines(dl, name):
    """(page, language, words, gap-before flags, line unusable for neighbors) and the twin index."""
    pages = t1663.read_pages(dl, name)
    raw = (Path(dl) / "ivtff" / f"{name}-n.txt").read_text(encoding="utf-8").splitlines()
    table = t442_load.tables()["GC"] if name == "GC2a" else None
    rows = list(parse(raw, table))
    language = {page: fields.get("L", "?") for page, fields, _ in pages}
    mine, theirs = {}, {page: [words for _, _, words in lines] for page, _, lines in pages if lines}
    for page, _, words, _ in rows:
        mine.setdefault(page, []).append([w for w in words if w is not None])
    if mine != theirs:
        raise ValueError(f"{name}: readable words differ from the T1663 loader's")
    lists = t1679.twin_lists(name)
    counts = t1600.mid_counts([line for _, _, lines in pages for line in lines])
    for twins in lists.values():
        for a, b, na, nb in twins:
            if (counts[a], counts[b]) != (na, nb):
                raise ValueError(f"{name}: {a}/{b} counts differ from T1639's")
    unusable = gap_loci(dl) if name == "GC2a" else set()
    lines = [(page, language[page], words, gaps, (page, num) in unusable) for page, num, words, gaps in rows]
    return lines, t1679.twin_index(lists)


def units(lines, index, reading="same stroke"):
    """(stratum key, long predecessor, longer form) per unit. Key: page, language, class, twin, third."""
    for page, lang, words, gaps, unusable in lines:
        if unusable:
            continue
        kept = [r for r, w in enumerate(words) if w is not None]
        n = len(kept)
        for i in range(1, n - 1):
            r = kept[i]
            word = words[r]
            if word not in index:
                continue
            cls, twin, label = index[word][0]
            before = words[r - 1]
            if before is None or gaps[r]:
                continue
            if reading == "literal word type":
                if before == word:
                    continue
            elif before in index and index[before][0][:2] == (cls, twin):
                continue
            stroke = OTHER[cls] if reading == "other stroke" else cls
            run = max(map(len, re.findall(stroke + "+", before)), default=0)
            if run:
                yield (page, lang, cls, twin, 3 * i // (n - 1)), int(run >= 2), label


def design(stream):
    """Stratum margins only: units n, after a long run m, longer forms k. No form is paired here."""
    strata = {}
    for key, long, label in stream:
        row = strata.setdefault(key, [0, 0, 0])
        row[0] += 1
        row[1] += long
        row[2] += label
    cells = sorted({(key[2], key[1]) for key in strata})
    totals = [[0, 0, 0] for _ in cells]
    base, free = [0] * len(cells), []
    for key in sorted(strata):
        n, m, k = strata[key]
        cell = cells.index((key[2], key[1]))
        totals[cell][0] += m
        totals[cell][1] += n - m
        totals[cell][2] += k
        if 0 < m < n and 0 < k < n:
            free.append((cell, n, m, k))
        else:
            base[cell] += m * k // n
    return {"cells": cells, "totals": totals, "base": base, "free": free, "strata": len(strata)}


def observed(stream, d):
    """Longer forms after a long run, per cell. The one place a form meets its predecessor."""
    out = [0] * len(d["cells"])
    for key, long, label in stream:
        out[d["cells"].index((key[2], key[1]))] += long * label
    return out


def groups(d):
    """group -> [(cell ids, units after long, after short, longer forms, units)] by class."""
    cells = d["cells"]
    langs = sorted({lang for _, lang in cells})
    wanted = {"all": (None, None), "e": ("e", None), "i": ("i", None)}
    wanted.update({f"language {v}": (None, v) for v in langs})
    wanted.update({f"{c} language {v}": (c, v) for c in "ei" for v in langs})
    out = {}
    for name, (cls, lang) in wanted.items():
        parts = []
        for c in "ei":
            ids = [i for i, (a, b) in enumerate(cells) if a == c and cls in (None, a) and lang in (None, b)]
            nl, ns, k = (sum(d["totals"][i][j] for i in ids) for j in range(3))
            if nl and ns:
                parts.append((ids, nl, ns, k, nl + ns))
        if parts:
            out[name] = parts
    return out


def difference(parts, x):
    """Share of longer forms after a long run minus after a short one, classes weighted by units."""
    total = sum(p[4] for p in parts)
    out = 0.0
    for ids, nl, ns, k, n in parts:
        hits = sum(x[i] for i in ids)
        out += n / total * (hits / nl - (k - hits) / ns)
    return out


def nulls(d, g):
    """group -> D under each permutation of the forms within strata."""
    rng = random.Random(NULL_SEED)
    free = [(cell, [1] * m + [0] * (n - m), k) for cell, n, m, k in d["free"]]
    out = {name: [] for name in g}
    for _ in range(PERMS):
        x = d["base"][:]
        for cell, flags, k in free:
            x[cell] += sum(rng.sample(flags, k))
        for name, parts in g.items():
            out[name].append(difference(parts, x))
    for values in out.values():
        values.sort()
    return out


def judge(value, null):
    hits = sum(v >= value - SLACK for v in null)
    mean = math.fsum(null) / len(null)
    return {"D": value, "null_mean": mean, "excess": value - mean, "hits": hits,
            "p": (1 + hits) / (1 + len(null))}


def passes(value, null):
    return judge(value, null)["p"] < .01


def weights(d, parts):
    """cell -> change of the pooled D per longer form moved to after a long run."""
    total = sum(p[4] for p in parts)
    out = [0.0] * len(d["cells"])
    for ids, nl, ns, _, n in parts:
        for i in ids:
            out[i] = n / total * (1 / nl + 1 / ns)
    return out


def pmf(n, m, k, theta):
    """Support and weights of longer forms after a long run when their odds are raised by exp(theta)."""
    low, high = max(0, k - (n - m)), min(m, k)
    mass = [math.comb(m, x) * math.comb(n - m, k - x) * math.exp(theta * (x - high)) for x in range(low, high + 1)]
    total = math.fsum(mass)
    return range(low, high + 1), [v / total for v in mass]


def expected_excess(d, w, theta):
    terms = []
    for cell, n, m, k in d["free"]:
        xs, ps = pmf(n, m, k, theta)
        terms.append(w[cell] * (math.fsum(x * p for x, p in zip(xs, ps)) - m * k / n))
    return math.fsum(terms)


def theta_for(d, w, target):
    low, high = 0.0, MAX_THETA
    if expected_excess(d, w, high) < target:
        return MAX_THETA
    for _ in range(60):
        middle = (low + high) / 2
        if expected_excess(d, w, middle) < target:
            low = middle
        else:
            high = middle
    return high


def copies(d, theta, seed, count):
    """Cell sums of label-permuted copies with the longer form's odds after a long run raised."""
    rng = random.Random(seed)
    tables = []
    for cell, n, m, k in d["free"]:
        xs, ps = pmf(n, m, k, theta)
        cumulative, running = [], 0.0
        for p in ps:
            running += p
            cumulative.append(running)
        tables.append((cell, list(xs), cumulative))
    for _ in range(count):
        x = d["base"][:]
        for cell, xs, cumulative in tables:
            x[cell] += rng.choices(xs, cum_weights=cumulative)[0]
        yield x


def arm(d, g, null, theta, seed, count):
    values = [difference(g["all"], x) for x in copies(d, theta, seed, count)]
    mean = math.fsum(null) / len(null)
    return [v - mean for v in values], sum(passes(v, null) for v in values)


def counts_record(d):
    free = d["free"]
    return {"units": sum(t[0] + t[1] for t in d["totals"]), "strata": d["strata"],
            "strata_that_can_vary": len(free), "units_in_those": sum(r[1] for r in free),
            "cells": {f"{c} language {v}": {"after_long": t[0], "after_short": t[1], "longer_forms": t[2]}
                      for (c, v), t in zip(d["cells"], d["totals"])}}


def dump(out, name, data):
    out.mkdir(parents=True, exist_ok=True)
    with open(out / name, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=1, sort_keys=True) + "\n")


def load_json(out, name):
    return json.loads((out / name).read_text(encoding="utf-8"))


def run_counts(dl, out):
    for name in FILES:
        lines, index = read_lines(dl, name)
        record = {reading: counts_record(design(units(lines, index, reading))) for reading in READINGS}
        dump(out, f"counts_{name}.json", record)
        print(name, {k: v for k, v in record["same stroke"].items() if k != "cells"})


def committed(dl, name, out):
    lines, index = read_lines(dl, name)
    d = design(units(lines, index))
    if load_json(out, f"counts_{name}.json")["same stroke"] != counts_record(d):
        raise ValueError(f"{name}: counts differ from the committed file")
    return lines, index, d


def power(d):
    """The forecast from stratum margins alone."""
    g = groups(d)
    null = nulls(d, g)["all"]
    mean = math.fsum(null) / len(null)
    w = weights(d, g["all"])
    top = expected_excess(d, w, MAX_THETA)
    theta = theta_for(d, w, TARGET)
    values, passed = arm(d, g, null, theta, FORECAST_SEED, COPIES)
    low, high, needed = 0.0, top, None
    if arm(d, g, null, MAX_THETA, FORECAST_SEED, COPIES)[1] >= NEED_COPIES:
        while high - low > .0005:
            middle = (low + high) / 2
            if arm(d, g, null, theta_for(d, w, middle), FORECAST_SEED, COPIES)[1] >= NEED_COPIES:
                high = middle
            else:
                low = middle
        needed = high
    ordered = sorted(values)
    record = {"target_excess": TARGET, "largest_possible_expected_excess": top, "theta": theta,
              "expected_excess": expected_excess(d, w, theta), "copies": COPIES, "passed": passed,
              "need": NEED_COPIES, "pass": passed >= NEED_COPIES and top >= TARGET,
              "excess_for_need": needed, "null_mean": mean,
              "null_sd": math.sqrt(math.fsum((v - mean) ** 2 for v in null) / len(null)),
              "null_q99_excess": t1663.quantile(null, 99) - mean,
              "planted_excess_min": ordered[0], "planted_excess_median": t1663.quantile(ordered, 50),
              "planted_excess_max": ordered[-1]}
    return record


def run_forecast(dl, out):
    for name in FILES:
        record = power(committed(dl, name, out)[2])
        dump(out, f"forecast_{name}.json", record)
        print(name, f"passed {record['passed']}/{COPIES}, need {NEED_COPIES}; excess for that "
                    f"{record['excess_for_need']}; theta {record['theta']:.4f}")


def run_control(dl, out):
    if not load_json(out, "forecast_IT2a.json")["pass"]:
        raise SystemExit("IT2a: the forecast failed, so nothing more is run")
    for name in FILES:
        forecast = load_json(out, f"forecast_{name}.json")
        if not forecast["pass"]:
            print(name, "forecast failed, dropped")
            continue
        d = committed(dl, name, out)[2]
        g = groups(d)
        null = nulls(d, g)["all"]
        for file, theta, seed in (("control", forecast["theta"], CONTROL_SEED), ("null_arm", 0.0, NULL_ARM_SEED)):
            values, passed = arm(d, g, null, theta, seed, DRAWS)
            record = {"theta": theta, "excess": values, "passed": passed, "draws": DRAWS}
            if file == "control":
                record.update(need=NEED_DRAWS, **{"pass": passed >= NEED_DRAWS})
            dump(out, f"{file}_{name}.json", record)
            print(name, file, f"passed {passed}/{DRAWS}")


def scored(lines, index, reading):
    d = design(units(lines, index, reading))
    g = groups(d)
    null = nulls(d, g)
    x = observed(units(lines, index, reading), d)
    out = {}
    for name, parts in g.items():
        row = judge(difference(parts, x), null[name])
        row["null_q99_excess"] = t1663.quantile(null[name], 99) - row["null_mean"]
        row["classes"] = {}
        for ids, nl, ns, k, _ in parts:
            hits = sum(x[i] for i in ids)
            row["classes"][d["cells"][ids[0]][0]] = {"after_long": nl, "longer_after_long": hits,
                                                     "after_short": ns, "longer_after_short": k - hits}
        out[name] = row
    return out


def run_score(dl, out):
    if not load_json(out, "forecast_IT2a.json")["pass"] or not load_json(out, "control_IT2a.json")["pass"]:
        raise SystemExit("IT2a: a gate failed, so the manuscript is not scored")
    for name in FILES:
        if not (load_json(out, f"forecast_{name}.json")["pass"] and load_json(out, f"control_{name}.json")["pass"]):
            print(name, "a gate failed, dropped")
            continue
        lines, index, _ = committed(dl, name, out)
        record = {reading: scored(lines, index, reading) for reading in READINGS}
        p = record["same stroke"]["all"]["p"]
        record["verdict"] = "supported" if p < .01 else "refuted" if p > .05 else "mixed"
        dump(out, f"score_{name}.json", record)
        for reading in READINGS:
            row = record[reading]["all"]
            print(name, reading, f"excess {row['excess']:+.4f} p {row['p']:.4f}")
        print(name, record["verdict"])


def check():
    text = ["<f1r.1,@P0>  <%>aiin.cheedy.ch?.chedy<->cheedy,chedy.daiin",
            "<f1r.2,*P0>  o.o.o.o", "<fRos.3,+Pb>  o.o.o"]
    rows = list(parse(text, None))
    assert len(rows) == 1 and rows[0][2] == ["aiin", "cheedy", None, "chedy", "cheedy", "chedy", "daiin"], rows
    assert rows[0][3] == [False, False, False, False, True, False, False]
    index = {"cheedy": [("e", 0, 1)], "chedy": [("e", 0, 0)], "keey": [("e", 1, 1)], "daiin": [("i", 0, 1)]}
    words = ["x", "keey", "chedy", None, "cheedy", "chedy", "cheedy", "chedy", "okedy", "cheedy", "x"]
    gaps = [False] * len(words)
    gaps[9] = True
    line = [("p", "A", words, gaps, False)]
    # after keey (long): chedy; after None: dropped; twin of its own: dropped; after a gap: dropped
    assert list(units(line, index)) == [(("p", "A", "e", 0, 0), 1, 0)], list(units(line, index))
    literal = list(units(line, index, "literal word type"))
    assert [(u[1], u[2]) for u in literal] == [(1, 0), (1, 0), (0, 1), (1, 0)], literal
    assert list(units([("p", "A", ["x", "daiin", "chedy", "x"], [False] * 4, False)], index, "other stroke")) == [
        (("p", "A", "e", 0, 2), 1, 0)]
    assert not list(units([("p", "A", words, gaps, True)], index))
    stream = [(("p", "A", "e", 0, 0), long, label) for long, label in [(1, 1)] * 6 + [(1, 0)] * 2
              + [(0, 1)] * 2 + [(0, 0)] * 6] + [(("q", "A", "e", 0, 0), 1, 1)]
    d = design(stream)
    assert d["totals"] == [[9, 8, 9]] and d["base"] == [1] and d["free"] == [(0, 16, 8, 8)]
    x, g = observed(stream, d), groups(d)
    assert x == [7] and abs(difference(g["all"], x) - (7 / 9 - 2 / 8)) < 1e-12
    w = weights(d, g["all"])
    assert abs(difference(g["all"], [8]) - difference(g["all"], [7]) - w[0]) < 1e-12
    assert abs(expected_excess(d, w, 0.0)) < 1e-12
    theta = theta_for(d, w, .1)
    mean = math.fsum(difference(g["all"], c) for c in copies(d, theta, 1, 20000)) / 20000
    flat = math.fsum(difference(g["all"], c) for c in copies(d, 0.0, 2, 20000)) / 20000
    assert abs(mean - flat - .1) < .005, (mean, flat)
    null = nulls(d, g)["all"]
    assert abs(math.fsum(null) / len(null) - flat) < .005
    assert passes(1.0, null) and not passes(flat, null)
    print("t1694 check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1694"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    lower_priority()
    if args == ["check"]:
        return check()
    phase, dl = args
    {"counts": run_counts, "forecast": run_forecast, "control": run_control, "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()
