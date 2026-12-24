"""T1703: check T1693 against the blind recount. Usage: t1703_compare.py DL TABLES OUTDIR"""
import csv
import json
import math
import os
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1703_recount as r  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
THEIRS = ROOT / "results" / "t1693"
SEED, N = 1693, 10000
PAIR_NAMES = {"pooled": r.PAIRS, "ch": ("ch",), "o": ("o",), "t": ("tk",)}
ROWS = []


def json_lines(value, path, line, out):
    """Line of each value in a file written with indent=1 and sorted keys; returns the last line used."""
    out[path] = line
    if isinstance(value, (dict, list)) and value:
        keys = sorted(value) if isinstance(value, dict) else range(len(value))
        for key in keys:
            line = json_lines(value[key], path + (key,), line + 1, out)
        line += 1
    return line


class Target:
    def __init__(self, name):
        self.name = "results/t1693/" + name
        text = (THEIRS / name).read_text(encoding="utf-8")
        self.data = json.loads(text)
        self.lines = {}
        if name.startswith("exact"):
            for number, line in enumerate(text.splitlines(), 1):
                key = re.match(r'\s*"(\w+)"', line)
                if key:
                    self.lines[(key[1],)] = number
        else:
            json_lines(self.data, (), 1, self.lines)

    def get(self, *path):
        value = self.data
        for key in path:
            value = value[key]
        return value, "%s:%d" % (self.name, self.lines[path])


def check(section, file, name, target, mine, where, tol=0.0, deciding=False):
    if isinstance(target, float) or isinstance(mine, float):
        ok = abs(target - mine) <= tol + 1e-9
    else:
        ok = target == mine
    ROWS.append([section, file, name, target, mine, "%.6g" % tol if tol else "exact",
                 "yes" if deciding else "no", "pass" if ok else "FAIL", where])


def share_se(target, mine, n_target, n_own):
    """SE of a share's difference; pooled when either sits at 0, 1 or the floor."""
    floor = 1 / (min(n_target, n_own) + 1)
    if any(p <= floor + 1e-12 or p >= 1 for p in (target, mine)):
        pbar = (target * n_target + mine * n_own + 1) / (n_target + n_own + 2)
        return math.sqrt(pbar * (1 - pbar) * (1 / n_target + 1 / n_own))
    return math.sqrt(target * (1 - target) / n_target + mine * (1 - mine) / n_own)


def near(file, name, target, mine, half, se_diff, where, deciding):
    check("blind", file, name, float(target), float(mine), where, 4 * se_diff + half, deciding)


def blind(mine):
    """Values printed in the report against the counts saved before any reviewed code was read."""
    where = "results/t1693/README.md:%d"
    for name, column in (("IT2a", 0), ("GC2a", 1)):
        m, f = mine[name]["main"], mine[name]["forecast"]
        it = name == "IT2a"
        printed = lambda a, b: (a, b)[column]
        check("blind", name, "units", printed(2482, 2319), m["units"], where % 23, deciding=it)
        check("blind", name, "observed", printed(1495, 1378), m["observed"], where % 24, deciding=it)
        excess_se = 100 * m["sd_drawn"] / math.sqrt(N) / m["units"]
        near(name, "expected", printed(1469.8, 1353.9), m["expected_drawn"], .05,
             math.sqrt(2) * m["sd_drawn"] / math.sqrt(N), where % 24, it)
        near(name, "excess points", printed(1.02, 1.04), m["excess_points_drawn"], .005,
             math.sqrt(2) * excess_se, where % 25, True)
        p = printed(.0507, .0614)
        near(name, "p", p, m["p_drawn"], .00005, share_se(p, m["p_drawn"], N, N), where % 26, True)
        check("blind", name, "exact p", printed(.0551, .0616), m["p_exact"], where % 27, .00005, it)
        for logged, label, row in ((printed(1.09, 1.16), "excess_points_drawn", "mid excess"),
                                   (printed(.0511, .0578), "p_drawn", "mid p")):
            got = mine[name]["midline"]
            if label == "p_drawn":
                near(name, row, logged, got[label], .00005, share_se(logged, got[label], N, N), where % 28, False)
            else:
                se = 100 * got["sd_drawn"] / math.sqrt(N) / got["units"]
                near(name, row, logged, got[label], .005, math.sqrt(2) * se, where % 28, False)
        for row, logged, got, deciding, line in (
                ("forecast p<.01", printed(991, 981), f["planted_p01_p05"][0], it, 18),
                ("null p<.01", 5, f["null_p01_p05"][0], False, 22),
                ("null p<.05", printed(38, 43), f["null_p01_p05"][1], False, 22)):
            near(name, row, logged, got, .5, 1000 * share_se(logged / 1000, got / 1000, 1000, 1000),
                 where % line, deciding)
        c = printed(.1418, .1299)
        near(name, "planted rate c", c, f["c"], .00005, math.sqrt(2) * f["c_se"], where % 19, False)
        for row, logged, got, deciding, line in (
                ("control planted p<.01", 20, mine[name]["control_planted"]["below_01"], it, 20),
                ("control unplanted p<.01", 0, mine[name]["control_unplanted"]["below_01"], False, 21),
                ("control unplanted p<.05", printed(3, 1), mine[name]["control_unplanted"]["below_05"], False, 21)):
            near(name, row, logged, got, .5, 20 * share_se(logged / 20, got / 20, 20, 20), where % line, deciding)
    for dist, logged in (("2", 2.41), ("3", 2.08)):
        got = mine["IT2a"]["cells"][dist + "/all/pooled"]
        se = 100 * got["sd_drawn"] / math.sqrt(N) / got["units"]
        near("IT2a", "excess points distance " + dist, logged, got["excess_points_drawn"], .005,
             math.sqrt(2) * se, where % (38 + int(dist)), True)
    forecast, control = (mine["IT2a"]["forecast"]["planted_p01_p05"][0],
                         mine["IT2a"]["control_planted"]["below_01"])
    check("gate", "IT2a", "forecast at least 970", True, forecast >= 970, where % 18, deciding=True)
    check("gate", "IT2a", "control at least 18", True, control >= 18, where % 20, deciding=True)
    check("gate", "IT2a", "call refuted: exact p above .05", True, mine["IT2a"]["main"]["p_exact"] > .05,
          where % 3, deciding=True)


class Design:
    """My layout with the reviewed code's twin order, which fixes the order of strata."""

    def __init__(self, name, lines, gaps):
        twins, self.mid = r.twin_lists(lines)
        self.name, self.lines, self.twins = name, lines, {p: sorted(twins[p]) for p in r.PAIRS}
        self.tokens = r.Tokens(lines, self.twins)
        self.spans = {"1": r.neighbors(lines, gaps, 1), "2": r.neighbors(lines, gaps, 2),
                      "3": r.neighbors(lines, gaps, 3), "break": r.breaks(lines, set())}
        self.units = r.units_of(self.tokens, self.spans["1"], lines)


def exact_checks(d, counts, score, exact):
    name, t = d.name, d.tokens
    value, where = counts.get("lines")
    check("exact", name, "lines", value, len(d.lines), where)
    value, where = counts.get("lines_with_unknown_gap")
    gaps = 0
    if name == "GC2a":
        gaps = sum((ln["page"], ln["num"]) in d.gaps for ln in d.lines)
    check("exact", name, "lines with unknown gap", value, gaps, where)
    firsts, seconds = {}, {}
    for pair, x, y in d.units:
        for table, token in ((firsts, x), (seconds, y)):
            key = pair, t.stratum[token]
            table[key] = table.get(key, 0) + 1
    twin_of = {}
    for (pair, _, _), (token, twin) in t.at.items():
        twin_of[pair, t.stratum[token]] = twin
    for pair, theirs in zip(r.PAIRS, ("ch", "o", "t")):
        rows, where = counts.get("twins", theirs)
        check("exact", name, "twins " + theirs, len(rows), len(d.twins[pair]), where, deciding=name == "IT2a")
        for number, ((a, b), row) in enumerate(zip(d.twins[pair], rows)):
            units_first = sum(v for k, v in firsts.items() if k[0] == pair and twin_of[k] == number)
            units_second = sum(v for k, v in seconds.items() if k[0] == pair and twin_of[k] == number)
            got = [a, b, d.mid[a], d.mid[b], units_first, units_second]
            want = [row[k] for k in ("a", "b", "a_mid_tokens", "b_mid_tokens", "units_first", "units_second")]
            check("exact", name, "twin %s/%s counts" % (a, b), " ".join(map(str, want)), " ".join(map(str, got)),
                  counts.get("twins", theirs, number)[1])
    same = 0
    for a, b in d.spans["1"]:
        for pair in r.PAIRS:
            x, y = t.at.get((pair, *a)), t.at.get((pair, *b))
            same += bool(x and y and x[1] == y[1])
    value, where = counts.get("same_twin_neighbors_left_out")
    check("exact", name, "same twin neighbors left out", value, same, where)
    mid = r.units_of(t, d.spans["1"], d.lines, midline=True)
    value, where = counts.get("mid_line_units")
    check("exact", name, "mid-line units", value, len(mid), where)
    for dist, found in d.spans.items():
        for pair, theirs in zip(r.PAIRS, ("ch", "o", "t")):
            value, where = counts.get("units", dist, theirs)
            check("exact", name, "units %s %s" % (dist, theirs), value, len(r.units_of(t, found, d.lines, (pair,))),
                  where)
    cells = [(("deciding",), d.units), (("both_words_mid_line_not_deciding",), mid)]
    for i, row in enumerate(score.data["rows_not_deciding"]):
        lang = None if row["language"] == "all" else row["language"]
        cells.append((("rows_not_deciding", i),
                      r.units_of(t, d.spans[row["distance"]], d.lines, PAIR_NAMES[row["pair"]], lang)))
    for path, units in cells:
        got = r.cell(t, units, exact=False, draws=False)
        label = cell_label(score, path)
        for key, mine, tol in (("units", got["units"], 0), ("agree", got["observed"], 0),
                               ("exact_mean", got["expected_exact"], 1e-8), ("exact_sd", got["sd_exact"], 1e-8)):
            value, where = score.get(*path, key)
            check("exact", name, "%s %s" % (label, key), value, mine, where, tol, path == ("deciding",))
    strata, obs = r.laws(t, d.units, t.form)
    value, where = exact.get("exact_p")
    check("exact", name, "exact p", value, float(r.exact_tail(strata, obs)), where, 1e-10, name == "IT2a")
    return cells


def cell_label(score, path):
    if path[0] != "rows_not_deciding":
        return "deciding" if path[0] == "deciding" else "mid-line"
    row = score.data["rows_not_deciding"][path[1]]
    return "%s/%s/%s" % (row["distance"], row["language"], row["pair"])


def drawn_cell(t, units, form, seed):
    strata, obs = r.laws(t, units, form)
    got = r.drawn(strata, obs, seed)
    got["excess_share"] = (obs - got["mean"]) / len(units)
    return got


def replay(d, score, cells, forecast, control):
    name, t, units = d.name, d.tokens, d.units
    replayed = {}
    for path, chosen in cells:
        label = cell_label(score, path)
        seed = SEED if path == ("deciding",) else "%d:%s:%s" % (
            SEED, name, "mid" if label == "mid-line" else label.replace("/", ":"))
        got = drawn_cell(t, chosen, t.form, seed)
        got["exact_sd"] = r.cell(t, chosen, exact=False, draws=False)["sd_exact"]
        replayed[label] = got
        for key, mine in (("hits", got["hits"]), ("expected", got["mean"]), ("p", got["p"])):
            value, where = score.get(*path, key)
            check("replay", name, "%s %s" % (label, key), value, mine, where, 0 if key == "hits" else 1e-8,
                  path == ("deciding",) and name == "IT2a")

    def copies(stage, count):
        return [r.make_copy(t, units, "%d:%s:%s:%d" % (SEED, stage, name, k)) for k in range(count)]

    def mean_share(made, c):
        return sum(r.share(t, units, r.plant(units, f, u, c)) for f, u in made) / len(made)

    def zs(made, c):
        out = []
        for f, u in made:
            strata, obs = r.laws(t, units, r.plant(units, f, u, c))
            mean, var = r.moments(strata)
            out.append(((obs - mean) / len(units), (obs - 0.5 - mean) / math.sqrt(var)))
        return out

    z01, z05 = 2.3263478740408408, 1.6448536269514722
    calibration = copies("calibrate", 200)
    low, high = 0.0, 0.5
    for _ in range(20):
        middle = (low + high) / 2
        low, high = (middle, high) if mean_share(calibration, middle) < .03 else (low, middle)
    c = (low + high) / 2
    planted = zs(copies("forecast", 1000), c)
    null = zs(copies("calibration-null", 1000), 0.0)
    got = {"c": c, "calibrated_excess_share": mean_share(calibration, c),
           "p_below_01": sum(z > z01 for _, z in planted),
           "planted_mean_excess_share": sum(e for e, _ in planted) / 1000,
           "unplanted_mean_excess_share": sum(e for e, _ in null) / 1000,
           "unplanted_p_below_01": sum(z > z01 for _, z in null),
           "unplanted_p_below_05": sum(z > z05 for _, z in null),
           "unplanted_mean_z": sum(z for _, z in null) / 1000,
           "unplanted_mean_z_squared": sum(z * z for _, z in null) / 1000}
    for key, mine in got.items():
        value, where = forecast.get(key)
        check("replay", name, "forecast " + key, value, mine, where, 1e-9 if isinstance(mine, float) else 0,
              name == "IT2a" and key == "p_below_01")
    for arm, rate in (("planted", c), ("unplanted", 0.0)):
        below = [0, 0]
        for k in range(20):
            tag = "%d:%s:%s:%d" % (SEED, arm, name, k)
            form, u = r.make_copy(t, units, tag)
            row = drawn_cell(t, units, r.plant(units, form, u, rate), tag + ":perm")
            below[0] += row["p"] < .01
            below[1] += row["p"] < .05
            for key in ("p", "excess_share"):
                value, where = control.get(arm, "draws", k, key)
                check("replay", name, "control %s %d %s" % (arm, k, key), value, row[key], where, 1e-9)
        for i, key in enumerate(("p_below_01", "p_below_05")):
            value, where = control.get(arm, key)
            check("replay", name, "control %s %s" % (arm, key), value, below[i], where,
                  deciding=name == "IT2a" and arm == "planted" and key == "p_below_01")
    return replayed


def report_cells(replayed):
    """Every number in the report's two distance tables, plus three sentences with numbers."""
    text = (THEIRS / "README.md").read_text(encoding="utf-8").splitlines()
    columns = ("pooled", "ch", "o", "t")
    for number, line in enumerate(text, 1):
        parts = [p.strip() for p in line.strip("|").split("|")]
        if not line.startswith("|") or parts[0] not in ("1", "2", "3", "line break"):
            continue
        lang = parts[1] if len(parts) == 6 else "all"
        dist = "break" if parts[0] == "line break" else parts[0]
        for pair, printed in zip(columns, parts[-4:]):
            label = "%s/%s/%s" % (dist, lang, pair)
            excess, p = re.match(r"(\S+) \((\S+)\)", printed).groups()
            got = replayed["IT2a"][label]
            for what, shown, mine in (("excess", excess, 100 * got["excess_share"]), ("p", p, got["p"])):
                decimals = len(shown.split(".")[1]) if "." in shown else 0
                check("report", "IT2a", "%s %s" % (label, what), float(shown), mine,
                      "results/t1693/README.md:%d" % number, .5 * 10 ** -decimals)
    for dist, shown in (("1", 1.03), ("2", 2.32), ("3", 1.96)):
        check("report", "GC2a", "distance %s excess" % dist, shown,
              100 * replayed["GC2a"][dist + "/all/pooled"]["excess_share"], "results/t1693/README.md:61", .005)
    got = replayed["IT2a"]["deciding"]
    check("report", "IT2a", "95% band points", 1.23, 100 * 1.96 * got["exact_sd"] / 2482,
          "results/t1693/README.md:9", .005)


def break_sizes(design):
    sizes = []
    for lang in (None, "A", "B"):
        for names in PAIR_NAMES.values():
            sizes.append(len(r.units_of(design.tokens, design.spans["break"], design.lines, names, lang)))
    check("report", "IT2a", "line break cells hold, smallest to largest", "3 to 69",
          "%d to %d" % (min(sizes), max(sizes)), "results/t1693/README.md:57")


def mutants(design, score):
    """Each wrong rule must move units or the exact mean, or the exact checks could not see it."""
    lines, want = design.lines, score.data["deciding"]
    joined = [dict(ln, seps=["." if s else s for s in ln["seps"]]) for ln in lines]
    floor = {p: [t for t in v if min(design.mid[t[0]], design.mid[t[1]]) > 30] for p, v in design.twins.items()}
    everywhere = {}
    for ln in lines:
        for _, w in ln["kept"]:
            everywhere[w] = everywhere.get(w, 0) + 1
    wide = {}
    for pair in r.PAIRS:
        found = {t for w in everywhere for t in r.partners(w, pair)
                 if everywhere.get(t[0], 0) >= 30 and everywhere.get(t[1], 0) >= 30}
        wide[pair] = sorted(found)
    for label, rows, twins in (("drawing gap ignored", joined, design.twins),
                               ("twin floor 31", lines, floor),
                               ("twin floor over all words", lines, wide)):
        tokens = r.Tokens(rows, twins)
        got = r.cell(tokens, r.units_of(tokens, r.neighbors(rows, set(), 1), rows), exact=False, draws=False)
        moved = got["units"] != want["units"] or abs(got["expected_exact"] - want["exact_mean"]) > 1e-8
        check("mutant", "IT2a", label + " is caught", True, moved, score.get("deciding", "units")[1])


def main():
    dl, tables, out = sys.argv[1:4]
    with open(tables, encoding="utf-8") as fh:
        table = json.load(fh)["GC"]
    with open(ROOT / "results" / "t1703" / "recount.json", encoding="utf-8") as fh:
        mine = json.load(fh)
    blind(mine)
    ivtff = os.path.join(dl, "ivtff")
    gaps = r.gap_loci(os.path.join(ivtff, "ZL3b-n.txt")) | r.gap_loci(os.path.join(ivtff, "IT2a-n.txt"))
    replayed = {}
    for name in ("IT2a", "GC2a"):
        lines = r.load(os.path.join(ivtff, name + "-n.txt"), table if name == "GC2a" else None)
        design = Design(name, lines, gaps if name == "GC2a" else set())
        design.gaps = gaps
        counts, score = Target("counts_%s.json" % name), Target("score_%s.json" % name)
        cells = exact_checks(design, counts, score, Target("exact_%s.json" % name))
        replayed[name] = replay(design, score, cells, Target("forecast_%s.json" % name),
                                Target("control_%s.json" % name))
        if name == "IT2a":
            break_sizes(design)
            mutants(design, score)
        print(name, "done", flush=True)
    report_cells(replayed)
    Path(out).mkdir(parents=True, exist_ok=True)
    with open(Path(out) / "checks.csv", "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow("section file name target mine tolerance deciding result where".split())
        writer.writerows(ROWS)
    tally = {}
    for row in ROWS:
        key = row[0], row[7]
        tally[key] = tally.get(key, 0) + 1
    print(sorted(tally.items()))
    for row in ROWS:
        if row[7] == "FAIL":
            print(*row, sep=" | ")


if __name__ == "__main__":
    main()
