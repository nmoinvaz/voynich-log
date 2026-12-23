"""T1646: does verse-per-line Latin drift along the line by its own null? Method: results/t1646/plan.md.

Usage: t1646.py check | forecast DL | control DL | score DL  [--out DIR]
"""
import bisect
import json
import math
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1637  # noqa: E402

t1633, t1619, t1600 = t1637.t1633, t1637.t1619, t1637.t1600
SEED = 1645
t1633.SEED = t1600.SEED = SEED

SOURCE = ROOT / "results" / "t1637"
UNIT, PROSE, REPORTED = "vulgate", ("dioscorides", "cremma"), "pliny"
DECIDING = (UNIT, *PROSE)
TEXTS = (*DECIDING, REPORTED)
TARGET = 9320
PLANT, DRAWS, PASS_BAR, FALSE_BAR, REACH = 0.03, 20, 18, 1, 0.90
SUPPORT, REFUTE = 0.01, 0.05
OTHER_CUTS, OTHER_SHUFFLES = 20, 1000
ARMS = ("planted", "whole", "own")


def cut_of(dl, name, label="sub"):
    """(the whole text, its cut, its class lists)."""
    lines, lists = t1637.checked(dl, SOURCE, name)
    cut = t1637.subsample(lines, t1637.tracked_of(lists), TARGET, f"{SEED}:{name}:{label}")
    return lines, cut, lists


def twin_tokens(lines, lists):
    tracked = t1637.tracked_of(lists)
    return sum(w in tracked for _, _, words in lines for w in words[1:-1])


def check_target():
    texts = json.loads((SOURCE / "classes.json").read_text())["texts"]
    if min(texts[n]["eligible"]["twin_tokens"] for n in DECIDING) != TARGET:
        raise ValueError("the cut is not the smallest deciding text's count")


def p_of(pool, q):
    n = len(pool.null)
    return (1 + n - bisect.bisect_left(pool.null, q - t1600.EPS)) / (1 + n)


def reading(pool, row):
    q = pool.q(row)
    return {"D": row, "Q": q, "p": p_of(pool, q)}


def at_least(q, n=DRAWS, k=PASS_BAR):
    return sum(math.comb(n, i) * q ** i * (1 - q) ** (n - i) for i in range(k, n + 1))


def write(out, name, md):
    (out / name).write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def forecast_text(name, lines, lists):
    rows = t1633.null_rows(lines, lists)
    pool = t1633.Pool(rows)
    rnd = random.Random(f"{SEED}:forecast:{name}")
    found = [reading(pool, [PLANT + rows[rnd.randrange(len(rows))][c] for c in range(len(lists))])
             for _ in range(len(rows))]
    share = sum(f["p"] < SUPPORT for f in found) / len(found)
    return {"classes": list(lists), "lines": len(lines), "twin_tokens": twin_tokens(lines, lists), "sd": pool.sd,
            "null": pool.summary(), "mean_Q": statistics.fmean(f["Q"] for f in found), "q": share,
            "at_least_18": at_least(share), "reachable": share >= REACH}


def run_forecast(dl, out):
    check_target()
    data = {}
    for name in TEXTS:
        _, cut, lists = cut_of(dl, name)
        data[name] = forecast_text(name, cut, lists)
        print(name, f"q {data[name]['q']:.4f}", flush=True)
    t1600.dump(out, "forecast.json", data)
    md = ["# T1646 forecast", "",
          f"From type counts, line contents and line lengths. No position of any word is used. A forecast copy's "
          f"D is {PLANT:+.3f} plus the class's D in one null shuffle, drawn for each class. q is the share of "
          f"10,000 forecast copies with p below .01. A text with q below {REACH:.2f} cannot reach the bar.", "",
          "| Text | Classes | Twin tokens | Null mean Q | Null 99th | Forecast mean Q | q | P(18 or more of 20) | "
          "Reachable |", "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    md += [f"| {n} | {len(r['classes'])} | {r['twin_tokens']:,} | {r['null']['mean']:.2f} | {r['null']['q99']:.2f} "
           f"| {r['mean_Q']:.2f} | {r['q']:.4f} | {r['at_least_18']:.4f} | {'yes' if r['reachable'] else 'no'} |"
           for n, r in data.items()]
    write(out, "forecast.md", md)


def gate(passes):
    return passes["planted"] >= PASS_BAR and passes["whole"] <= FALSE_BAR and passes["own"] <= FALSE_BAR


def copy_row(lines, lists, key, seed, p):
    """D of one class, or of all of them, on one copy planted for key."""
    return t1633.observed_row(t1600.copy_of(lines, key, seed, p), lists)


def control_text(name, lines, lists):
    pool = t1633.Pool(t1633.null_rows(lines, lists))
    keys = list(lists)
    moves = []
    for key, pairs in lists.items():
        t1619.FAMILY[key] = t1619.family_of(pairs)
    for key, pairs in lists.items():
        words = {w for p in pairs for w in p}
        held = [line for line in lines if not words.isdisjoint(line[2][1:-1])]
        p, mean, short = t1600.calibrate(held, pairs, key, PLANT)
        moves.append({"p": p, "calibrated_D": mean, "short": short})
        print(name, key, f"p {p:.4f}", flush=True)
    arms = {arm: [] for arm in ARMS}
    for k in range(DRAWS):
        planted = [copy_row(lines, {key: lists[key]}, key, f"{SEED}:planted:{name}:{key}:{k}", m["p"])[0]
                   for key, m in zip(keys, moves)]
        whole = copy_row(lines, lists, keys[0], f"{SEED}:whole:{name}:{k}", 0.0)
        own = [copy_row(lines, {key: lists[key]}, key, f"{SEED}:own:{name}:{key}:{k}", 0.0)[0] for key in keys]
        for arm, row in zip(ARMS, (planted, whole, own)):
            arms[arm].append(reading(pool, row))
    passes = {arm: sum(d["p"] < SUPPORT for d in draws) for arm, draws in arms.items()}
    return {"classes": keys, "sd": pool.sd, "null": pool.summary(), "moves": moves, "arms": arms, "passes": passes,
            "gate": gate(passes)}


def run_control(dl, out):
    forecast = json.loads((out / "forecast.json").read_text())
    data = {}
    for name in TEXTS:
        if not forecast[name]["reachable"]:
            continue
        _, cut, lists = cut_of(dl, name)
        data[name] = control_text(name, cut, lists)
        print(name, data[name]["passes"], flush=True)
    t1600.dump(out, "control.json", data)
    md = ["# T1646 control", "",
          f"Each text's cut. Planted D {PLANT:+.3f}, each class on its own copy. Counts are copies with p below "
          f".01 of {DRAWS}. Bars: planted {PASS_BAR} or more, each unplanted reading {FALSE_BAR} or fewer. No "
          "observed D is computed.", "",
          "| Text | Planted | Unplanted, whole | Unplanted, own | Lowest planted Q | Median | Highest | Null 99th "
          "| Gate |", "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for name in TEXTS:
        if name not in data:
            md.append(f"| {name} | - | - | - | - | - | - | - | not run: forecast |")
            continue
        r = data[name]
        qs = [d["Q"] for d in r["arms"]["planted"]]
        md.append(f"| {name} | {r['passes']['planted']} | {r['passes']['whole']} | {r['passes']['own']} | "
                  f"{min(qs):.2f} | {statistics.median(qs):.2f} | {max(qs):.2f} | {r['null']['q99']:.2f} | "
                  f"{'passes' if r['gate'] else 'fails'} |")
    for name, r in data.items():
        md += ["", f"## {name}", "", "Signed D is the mean over the 20 planted copies, with its SD across them.", "",
               "| Class | Null SD | Move p | Calibrated D | Signed D, 20 copies | SD |", "|---|---:|---:|---:|---:|---:|"]
        for i, key in enumerate(r["classes"]):
            values = [d["D"][i] for d in r["arms"]["planted"]]
            m = r["moves"][i]
            md.append(f"| `{key}` | {r['sd'][i]:.4f} | {m['p']:.4f}{' (short)' if m['short'] else ''} | "
                      f"{t1600.fmt(m['calibrated_D'])} | {t1600.fmt(statistics.fmean(values))} | "
                      f"{statistics.pstdev(values):.4f} |")
    write(out, "control.md", md)


def decidable(control):
    return [n for n in PROSE if control.get(n, {}).get("gate")]


def verdict(unit_p, prose_ps, unit_gate):
    if not prose_ps:
        return "control-failed"
    if unit_p > REFUTE:
        return "refuted" if unit_gate else "control-failed"
    return "supported" if unit_p < SUPPORT and all(p > REFUTE for p in prose_ps) else "mixed"


def score_text(lines, lists):
    rows = t1633.null_rows(lines, lists)
    pool = t1633.Pool(rows)
    found = reading(pool, t1633.observed_row(lines, lists))
    counts = [0] * (int(pool.null[-1]) + 1)
    for value in pool.null:
        counts[int(value)] += 1
    classes = [{"class": key, "pairs": len(lists[key]), "D": d, "sd": sd, "z": d / sd,
                "share_of_Q": (d / sd) ** 2 / found["Q"]}
               for key, d, sd in zip(lists, found["D"], pool.sd)]
    return {"Q": found["Q"], "Qk": found["Q"] / len(lists), "p": found["p"], "null": pool.summary(),
            "null_counts": counts, "classes": classes, "twin_tokens": twin_tokens(lines, lists)}


def other_cuts(dl, name):
    out = []
    full, t1633.SHUFFLES = t1633.SHUFFLES, OTHER_SHUFFLES
    for k in range(OTHER_CUTS):
        _, cut, lists = cut_of(dl, name, f"other:{k}")
        found = score_text(cut, lists)
        out.append({"Qk": found["Qk"], "p": found["p"]})
    t1633.SHUFFLES = full
    return out


def run_score(dl, out):
    control = json.loads((out / "control.json").read_text())
    prose = decidable(control)
    if not prose:
        raise SystemExit("control-failed: the texts are not scored")
    data = {"reference_Qk": t1637.reference(), "texts": {}, "whole": {}, "other_cuts": {}}
    for name in (UNIT, *prose, REPORTED):
        whole, cut, lists = cut_of(dl, name)
        data["texts"][name] = score_text(cut, lists)
        print(name, f"p {data['texts'][name]['p']:.4f}", flush=True)
        if name in DECIDING and twin_tokens(whole, lists) > TARGET:
            data["whole"][name] = score_text(whole, lists)
            data["other_cuts"][name] = other_cuts(dl, name)
    unit_p = data["texts"][UNIT]["p"]
    unit_gate = bool(control.get(UNIT, {}).get("gate"))
    ps = {n: data["texts"][n]["p"] for n in prose}
    data["decidable_prose"] = prose
    data["verdict"] = verdict(unit_p, list(ps.values()), unit_gate)
    data["verdict_without_dioscorides"] = verdict(unit_p, [p for n, p in ps.items() if n != "dioscorides"], unit_gate)
    t1600.dump(out, "score.json", data)

    md = ["# T1646 score", "", f"Verdict: **{data['verdict']}**. Without the Greek Dioscorides: "
          f"{data['verdict_without_dioscorides']} (not deciding).", "",
          "For a class X/Y, D is mean rightwardness of X words minus Y words within twin pairs. z is D over its "
          "shuffle SD. Q is the sum of z squared.", "",
          "| Text | Deciding | Classes | Twin tokens | Q | Q/k | Null mean | Null 99th | Null max | p |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    rows = [(n, "yes" if n == UNIT or n in prose else "no", r) for n, r in data["texts"].items()]
    rows += [(f"{n}, whole", "no", r) for n, r in data["whole"].items()]
    md += [f"| {n} | {d} | {len(r['classes'])} | {r['twin_tokens']:,} | {r['Q']:.2f} | {r['Qk']:.2f} | "
           f"{r['null']['mean']:.2f} | {r['null']['q99']:.2f} | {r['null']['max']:.2f} | {r['p']:.4f} |"
           for n, d, r in rows]
    md += ["", f"GC2a's Q/k from T1633, 12 classes: {data['reference_Qk']:.2f}.", "",
           f"## {OTHER_CUTS} other cuts, not deciding", "", f"p from {OTHER_SHUFFLES:,} shuffles each.", "",
           "| Text | Lowest Q/k | Median | Highest | Cuts with p below .01 | Cuts with p above .05 |",
           "|---|---:|---:|---:|---:|---:|"]
    for n, found in data["other_cuts"].items():
        qs = [f["Qk"] for f in found]
        md.append(f"| {n} | {min(qs):.2f} | {statistics.median(qs):.2f} | {max(qs):.2f} | "
                  f"{sum(f['p'] < SUPPORT for f in found)} | {sum(f['p'] > REFUTE for f in found)} |")
    for name, result in data["texts"].items():
        md += ["", f"## {name}: classes", "", "| Class X/Y | Twin pairs | D | SD | z | Share of Q |",
               "|---|---:|---:|---:|---:|---:|"]
        ranked = sorted(result["classes"], key=lambda r: (-r["share_of_Q"], r["class"]))
        md += [f"| `{r['class']}` | {r['pairs']} | {t1600.fmt(r['D'])} | {r['sd']:.4f} | {r['z']:+.2f} | "
               f"{100 * r['share_of_Q']:.1f}% |" for r in ranked]
    write(out, "score.md", md)


def check():
    lines = [("", "", ["x", "a", "b", "a", "x"]), ("", "", ["x", "b", None, "x"]), ("", "", ["x", "a", "x"])]
    lists = {"k": [("a", "b")]}
    t1619.FAMILY["k"] = {"a"}
    copy = t1600.copy_of(lines, "k", "s", 1.0)
    assert [sorted(map(str, w)) for _, _, w in copy] == [sorted(map(str, w)) for _, _, w in lines]
    assert t1637.exact_sd(copy, lists) == t1637.exact_sd(lines, lists)
    assert twin_tokens(lines, lists) == 5
    null = [[float(i % 7 - 3), float(i % 5 - 2)] for i in range(350)]
    pool = t1633.Pool(null)
    for row in ([0.0, 0.0], [3.0, 2.0], [9.0, 9.0], null[11]):
        assert p_of(pool, pool.q(row)) == pool.p(row), row
    assert abs(at_least(0.9) - 0.6769268) < 1e-6 and at_least(1.0) == 1.0
    assert verdict(0.001, [0.2, 0.9], True) == "supported"
    assert verdict(0.001, [0.2, 0.05], True) == "mixed"
    assert verdict(0.01, [0.2], True) == "mixed" and verdict(0.05, [0.2], True) == "mixed"
    assert verdict(0.06, [0.001], True) == "refuted"
    assert verdict(0.06, [0.2], False) == "control-failed" and verdict(0.001, [], True) == "control-failed"
    assert gate({"planted": 18, "whole": 1, "own": 1}) and not gate({"planted": 17, "whole": 0, "own": 0})
    assert not gate({"planted": 20, "whole": 0, "own": 2}) and not gate({"planted": 20, "whole": 2, "own": 0})
    assert decidable({"cremma": {"gate": True}, "vulgate": {"gate": True}}) == ["cremma"]
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1646"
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
