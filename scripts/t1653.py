"""T1653: do the e-run and i-run lengths, pooled, drift along the inside of a line?
Method: results/t1653/plan.md.

Usage: t1653.py check | forecast DL | control DL | score DL  [--out DIR]
"""
import json
import math
import random
import sys
from bisect import bisect_left
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1639  # noqa: E402
from t1639 import t1600  # noqa: E402

SEED, SHUFFLES, PLANT, ALPHA, REFUTE = 1653, 10_000, 0.035, 0.01, 0.05
COPIES, PASS_BAR, POWER_BAR, CALIBRATION, STEPS = 20, 18, 0.97, 200, 20
KEYS, NAMES = ("e", "i"), ("GC2a", "IT2a")
TWINS = ROOT / "results" / "t1639"

t1600.SEED = SEED


def load(dl, name):
    lines, lists = t1639.checked_pairs(dl, TWINS, name)
    return lines, {"pooled": [p for g in KEYS for p in lists[g]], **lists}


def null_of(lines, lists, groups):
    t1600.shuffled_totals.__defaults__ = (SHUFFLES,)
    return t1600.nulls(lines, lists, groups)


def passes(d, p):
    return d > 0 and p < ALPHA


def forecast(null):
    """Share of null values that pass once PLANT is added, and the normal figures beside it."""
    n = len(null)
    size = sorted(abs(v) for v in null)

    def p_of(d):
        return (1 + n - bisect_left(size, abs(d) - t1600.EPS)) / (1 + n)

    mean = sum(null) / n
    sd = math.sqrt(sum((v - mean) ** 2 for v in null) / (n - 1))
    share = sum(passes(v + PLANT, p_of(v + PLANT)) for v in null) / n
    cut = max(d for i, d in enumerate(size) if (1 + n - i) / (1 + n) >= ALPHA)
    normal = 0.5 * (1 + math.erf((PLANT / sd - 2.5758293035489) / math.sqrt(2)))
    return {"null_mean": mean, "null_sd": sd, "cut": cut, "share": share, "normal_share": normal,
            "go": share >= POWER_BAR}


def plant_copy(lines, probs, seed):
    """t1600.copy_of with one move probability per word; words in probs are never passed over."""
    rnd = random.Random(seed)
    out = []
    for lang, hand, words in lines:
        mid = words[1:-1]
        rnd.shuffle(mid)
        movers = [i for i, w in enumerate(mid) if w in probs]
        for i in reversed(movers):
            move, pick = rnd.random(), rnd.random()
            if move >= probs[mid[i]]:
                continue
            free = [j for j in range(i + 1, len(mid)) if mid[j] not in probs]
            if free:
                j = free[int(pick * len(free))]
                mid[i], mid[j] = mid[j], mid[i]
        out.append((lang, hand, [words[0], *mid, words[-1]]))
    return out


def pair_ds(pairs, sums):
    return {(a, b): sums[a][1] / sums[a][0] - sums[b][1] / sums[b][0] for a, b in pairs}


def calibrate(lines, pairs, target=PLANT, copies=CALIBRATION, steps=STEPS):
    """Bisects each longer form's move probability until its twin's D has risen by target, against the
    same shuffles with nothing moved. Returns (probs, longer form -> mean rise)."""
    longer = sorted({a for a, _ in pairs})
    seeds = [f"{SEED}:calibrate:{k}" for k in range(copies)]

    def mean_ds(probs):
        total = dict.fromkeys(pairs, 0.0)
        for seed in seeds:
            for pair, d in pair_ds(pairs, t1600.totals(plant_copy(lines, probs, seed))).items():
                total[pair] += d
        return {pair: v / copies for pair, v in total.items()}

    base = mean_ds(dict.fromkeys(longer, 0.0))

    def rises(probs):
        now = mean_ds(probs)
        by = {a: [p for p in pairs if p[0] == a] for a in longer}
        return {a: sum(now[p] - base[p] for p in ps) / len(ps) for a, ps in by.items()}

    low, high = dict.fromkeys(longer, 0.0), dict.fromkeys(longer, 1.0)
    for step in range(steps):
        probs = {a: (low[a] + high[a]) / 2 for a in longer}
        for a, rise in rises(probs).items():
            (low if rise < target else high)[a] = probs[a]
        print(f"calibration step {step + 1} of {steps}", flush=True)
    probs = {a: (low[a] + high[a]) / 2 for a in longer}
    return probs, rises(probs)


def verdict(p):
    return "supported" if p < ALPHA else "refuted" if p > REFUTE else "mixed"


def run_forecast(dl, out):
    lines, lists = load(dl, "GC2a")
    null = null_of(lines, lists, {"all": (None, None)})
    data = {"plant": PLANT, "shuffles": SHUFFLES, "power_bar": POWER_BAR, "twins": len(lists["pooled"]),
            **forecast(null["all", "pooled"])}
    t1600.dump(out, "forecast.json", data)
    md = ["# T1653 power forecast", "",
          "From the shuffle null of GC2a alone. No observed D and no planted copy is used.", "",
          "| Item | Value |", "|---|---:|",
          f"| Twins pooled | {data['twins']} |",
          f"| Shuffles | {SHUFFLES:,} |",
          f"| Pooled null mean | {data['null_mean']:+.5f} |",
          f"| Pooled null SD | {data['null_sd']:.5f} |",
          f"| Largest abs(D) that does not pass p below {ALPHA} | {data['cut']:.5f} |",
          f"| Share of +{PLANT} copies expected to pass (shifted null) | {data['share']:.4f} |",
          f"| The same from a normal curve | {data['normal_share']:.4f} |",
          f"| Bar | {POWER_BAR} |",
          f"| Go on | {'yes' if data['go'] else 'no'} |"]
    (out / "forecast.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps(data, indent=1))


def run_control(dl, out):
    if not json.loads((out / "forecast.json").read_text())["go"]:
        raise ValueError("the forecast is under its bar")
    lines, lists = load(dl, "GC2a")
    pairs = lists["pooled"]
    null = null_of(lines, lists, {"all": (None, None)})["all", "pooled"]
    probs, rise = calibrate(lines, pairs)
    copies = []
    for k in range(COPIES):
        sums = t1600.totals(plant_copy(lines, probs, f"{SEED}:planted:{k}"))
        d = t1600.statistic(pairs, sums)[0]
        p = t1639.two_sided(d, null)
        copies.append({"D": d, "p": p, "pass": passes(d, p),
                       **{f"D_{g}": t1600.statistic(lists[g], sums)[0] for g in KEYS},
                       "pairs": [[a, b, v] for (a, b), v in pair_ds(pairs, sums).items()]})
    count = sum(c["pass"] for c in copies)
    data = {"plant": PLANT, "pass_bar": PASS_BAR, "passes": count, "gate": count >= PASS_BAR,
            "mean_D": sum(c["D"] for c in copies) / COPIES, "move": probs, "calibrated_rise": rise,
            "copies": copies}
    t1600.dump(out, "control.json", data)
    md = ["# T1653 control", "",
          f"{COPIES} copies of GC2a shuffled within each line, +{PLANT} planted in every twin of both classes. "
          f"A copy passes with D above 0 and two-sided p below {ALPHA}. No observed D is computed.", "",
          f"Passes: **{count} of {COPIES}** (bar {PASS_BAR}). Gate: {'met' if data['gate'] else '**control-failed**'}.",
          f"Mean pooled D of the copies: {data['mean_D']:+.4f}.", "",
          "| Copy | D | p | D of e | D of i | Passes |", "|---:|---:|---:|---:|---:|---|"]
    md += [f"| {k} | {c['D']:+.4f} | {c['p']:.4f} | {c['D_e']:+.4f} | {c['D_i']:+.4f} | "
           f"{'yes' if c['pass'] else 'no'} |" for k, c in enumerate(copies)]
    md += ["", "| Longer | Shorter | Move p | Calibrated rise | Mean D over the copies |", "|---|---|---:|---:|---:|"]
    md += [f"| `{a}` | `{b}` | {probs[a]:.4f} | {rise[a]:+.4f} | "
           f"{sum(c['pairs'][i][2] for c in copies) / COPIES:+.4f} |" for i, (a, b) in enumerate(pairs)]
    (out / "control.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"planted {count} of {COPIES}")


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
            row = {"D": d, "mean_long": mean_long, "mean_short": mean_short,
                   "p": t1639.two_sided(d, values), "twins": present,
                   "longer_right": sum(r[6] > t1600.EPS for r in rows),
                   "shorter_right": sum(r[6] < -t1600.EPS for r in rows),
                   "strata": t1600.stratified([(r[0], r[1]) for r in rows], sums),
                   "null_q005": values[len(values) // 200 - 1], "null_q995": values[-(len(values) // 200)]}
            if name == "all":
                row["rows"] = rows
                if g == "pooled":
                    row["null_counts"] = t1639.histogram(values)
            out[name][g] = row
    return out


def score_table(result, title):
    md = [f"## {title}", "",
          "| Group | Class | Twins | Longer | Shorter | D | Null 0.5% to 99.5% | p | Length-stratified "
          "| Twins longer / shorter ahead |", "|---|---|---:|---:|---:|---:|---|---:|---:|---:|"]
    for name, rows in result.items():
        md += [f"| {name} | {g} | - | - | - | - | - | - | - | - |" if r is None else
               f"| {name} | {g} | {r['twins']} | {r['mean_long']:.4f} | {r['mean_short']:.4f} | "
               f"{t1600.fmt(r['D'])} | {t1600.fmt(r['null_q005'])} to {t1600.fmt(r['null_q995'])} | "
               f"{r['p']:.4f} | {t1600.fmt(r['strata'])} | {r['longer_right']} / {r['shorter_right']} |"
               for g, r in rows.items()]
    return md + [""]


def run_score(dl, out):
    data = {}
    if not json.loads((out / "control.json").read_text())["gate"]:
        data["verdict"] = "control-failed"
    else:
        for name in NAMES:
            data[name] = score_file(*load(dl, name))
        data["verdict"] = verdict(data["GC2a"]["all"]["pooled"]["p"])
    t1600.dump(out, "score.json", data)
    md = ["# T1653 score", "", f"Verdict: **{data['verdict']}**.", "",
          "Longer and Shorter are the mean mid-line rightwardness of each twin side. D is longer minus shorter "
          "within twins. Only the pooled row for all lines of GC2a decides; every p is unadjusted.", ""]
    if "GC2a" in data:
        md += score_table(data["GC2a"], "GC2a")
        md += score_table(data["IT2a"], "IT2a (exploratory, no control)")
    (out / "score.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")
    print(data["verdict"])


def check():
    words = ["x", "daiin", "a", "dain", "b", "c", "x"]
    lines = [("A", "1", words)] * 40
    t1600.family = lambda key, word: word == "daiin"
    assert plant_copy(lines, {"daiin": 0.6}, "s") == t1600.copy_of(lines, None, "s", 0.6)
    probs, rise = calibrate(lines, [("daiin", "dain")], target=0.2, copies=50, steps=10)
    assert 0 < probs["daiin"] < 1 and abs(rise["daiin"] - 0.2) < 0.02
    null = sorted((k - 500) / 100_000 for k in range(1001))
    wide = forecast(null)
    assert wide["share"] == 1.0 and wide["go"]
    for d in (0.0049, 0.00496, 0.005):
        assert (t1639.two_sided(d, null) < ALPHA) == (abs(d) > wide["cut"] + t1600.EPS)
    assert [verdict(0.009), verdict(0.01), verdict(0.05), verdict(0.051)] == \
        ["supported", "mixed", "mixed", "refuted"]
    assert len(null_of(lines, {"pooled": [("daiin", "dain")]}, {"all": (None, None)})["all", "pooled"]) == SHUFFLES
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1653"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    {"forecast": run_forecast, "control": run_control, "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()
