"""T1633: do T1619's substitution classes drift along the line when pooled? Method: results/t1633/plan.md.

Usage: t1633.py check | control DL | score DL  [--out DIR]
"""
import json
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1619  # noqa: E402

t1600 = t1619.t1600
SEED, PLANT = 1633, t1619.PLANT
t1600.SEED = SEED
SHUFFLES, DRAWS, PASS_BAR, FALSE_BAR = 10_000, 20, 18, 1
SUPPORT, REFUTE = 0.01, 0.05
CALIBRATION, ROUNDS = 200, 6
T1619_OUT = ROOT / "results" / "t1619"
STROKES = {"e": 1, "a": 2, "o": 2, "d": 2, "l": 2, "r": 2, "y": 2, "ch": 3, "k": 3, "sh": 4, "ckh": 6, "cth": 7}
THREE_PAIR_GLYPHS = {"ch", "sh", "k", "ckh", "cth"}


def null_rows(lines, lists):
    """Per shuffle, the D of every class in list order."""
    t1600.shuffled_totals.__defaults__ = (SHUFFLES,)
    tracked = {w for pairs in lists.values() for p in pairs for w in p}
    return [[t1600.statistic(pairs, shuffle["all"])[0] for pairs in lists.values()]
            for shuffle in t1600.shuffled_totals(lines, tracked, {"all": (None, None)})]


def observed_row(lines, lists):
    sums = t1600.totals(lines)
    return [t1600.statistic(pairs, sums)[0] for pairs in lists.values()]


class Pool:
    """Q over the classes in keep, read against the same shuffles."""

    def __init__(self, null, keep=None):
        self.sd = [statistics.pstdev(column) for column in zip(*null)]
        self.keep = range(len(self.sd)) if keep is None else keep
        self.null = sorted(map(self.q, null))

    def q(self, row):
        return sum((row[i] / self.sd[i]) ** 2 for i in self.keep)

    def p(self, row):
        q = self.q(row)
        return (1 + sum(v >= q - t1600.EPS for v in self.null)) / (1 + len(self.null))

    def cut(self, level):
        """Largest null Q that still has this share of the null at or above it."""
        return self.null[-int(level * (1 + len(self.null)))]

    def summary(self):
        return {"mean": statistics.fmean(self.null), "q95": self.cut(REFUTE), "q99": self.cut(SUPPORT),
                "max": self.null[-1]}


def signs(arm, k, n):
    rnd = random.Random(f"{SEED}:sign:{arm}:{k}")
    return [rnd.choice((-1, 1)) for _ in range(n)]


def joint_copy(lines, moves, seed):
    """t1600.copy_of with several (class, p, sign) plants in turn; sign -1 moves a family leftwards."""
    rnd = random.Random(seed)
    out = []
    for lang, hand, words in lines:
        mid = words[1:-1]
        rnd.shuffle(mid)
        for key, p, sign in moves:
            if sign < 0:
                mid.reverse()
            movers = [i for i, w in enumerate(mid) if t1600.family(key, w)]
            for i in reversed(movers):
                move, pick = rnd.random(), rnd.random()
                if move >= p:
                    continue
                free = [j for j in range(i + 1, len(mid)) if not t1600.family(key, mid[j])]
                if free:
                    j = free[int(pick * len(free))]
                    mid[i], mid[j] = mid[j], mid[i]
            if sign < 0:
                mid.reverse()
        out.append((lang, hand, [words[0], *mid, words[-1]]))
    return out


def achieved(lines, lists, ps):
    """Mean of sign x D per class over the calibration copies."""
    total = [0.0] * len(lists)
    for k in range(CALIBRATION):
        s = signs("calibrate", k, len(lists))
        row = observed_row(joint_copy(lines, list(zip(lists, ps, s)), f"{SEED}:calibrate:{k}"), lists)
        total = [t + sign * d for t, sign, d in zip(total, s, row)]
    return [t / CALIBRATION for t in total]


def calibrate(lines, lists, ps):
    means = achieved(lines, lists, ps)
    for _ in range(ROUNDS):
        ps = [min(1.0, p * PLANT / mean) if mean > 0 else 1.0 for p, mean in zip(ps, means)]
        means = achieved(lines, lists, ps)
    return ps, means


def run_arm(lines, lists, pool, arm, ps):
    draws = []
    for k in range(DRAWS):
        s = signs("planted", k, len(lists))
        moves = [] if ps is None else list(zip(lists, ps, s))
        row = observed_row(joint_copy(lines, moves, f"{SEED}:{arm}:{k}"), lists)
        draws.append({"Q": pool.q(row), "p": pool.p(row), "signs": None if ps is None else s, "D": row})
    out = {"passes": sum(d["p"] < SUPPORT for d in draws), "draws": draws}
    if ps is not None:
        out["mean_signed_D"] = [sum(d["signs"][i] * d["D"][i] for d in draws) / DRAWS for i in range(len(lists))]
    return out


def gate(planted, unplanted):
    return planted >= PASS_BAR and unplanted <= FALSE_BAR


def verdict(p):
    if p < SUPPORT:
        return "supported"
    return "refuted" if p > REFUTE else "mixed"


def run_control(dl, out):
    lines, lists = t1619.checked_pairs(dl, T1619_OUT, "GC2a")
    logged = json.loads((T1619_OUT / "control.json").read_text())["classes"]
    for key, pairs in lists.items():
        t1619.FAMILY[key] = t1619.family_of(pairs)
    pool = Pool(null_rows(lines, lists))
    solo = [logged[key]["p"] for key in lists]
    ps, means = calibrate(lines, lists, solo)
    arms = {"planted": run_arm(lines, lists, pool, "planted", ps),
            "unplanted": run_arm(lines, lists, pool, "unplanted", None),
            "planted at T1619 p": run_arm(lines, lists, pool, "planted", solo)}
    passed = gate(arms["planted"]["passes"], arms["unplanted"]["passes"])
    data = {"classes": list(lists), "shuffles": SHUFFLES, "p_floor": 1 / (1 + SHUFFLES), "sd": pool.sd,
            "null": pool.summary(), "move_p": ps, "move_p_T1619": solo, "calibrated_signed_D": means,
            "arms": arms, "gate": passed}
    t1600.dump(out, "control.json", data)

    n = data["null"]
    md = ["# T1633 control", "",
          f"GC2a, {len(lists)} classes, {SHUFFLES:,} within-line shuffles (seed {SEED}). Smallest reachable p "
          f"{data['p_floor']:.5f}, bar .01. No observed D is computed.", "",
          f"Null Q: mean {n['mean']:.2f}, 95th percentile {n['q95']:.2f}, 99th {n['q99']:.2f}, max {n['max']:.2f}.",
          "", f"**Gate: {'passes' if passed else 'control-failed'}.**", "",
          "| Arm | Copies with p below .01 | Bar | Lowest Q | Median Q | Highest Q |", "|---|---:|---|---:|---:|---:|"]
    bars = {"planted": f"{PASS_BAR} or more", "unplanted": f"{FALSE_BAR} or fewer",
            "planted at T1619 p": "not deciding"}
    for arm, row in arms.items():
        qs = [d["Q"] for d in row["draws"]]
        md.append(f"| {arm} | {row['passes']} of {DRAWS} | {bars[arm]} | {min(qs):.2f} | "
                  f"{statistics.median(qs):.2f} | {max(qs):.2f} |")
    md += ["", "Planted size per class. `Signed D` is the mean of the planted sign times D, target +.030.", "",
           "| Class | Null sd | Move p, T1619 | Move p, joint | Signed D, 200 calibration copies | "
           "Signed D, 20 planted copies |", "|---|---:|---:|---:|---:|---:|"]
    md += [f"| `{key}` | {pool.sd[i]:.4f} | {solo[i]:.4f} | {ps[i]:.4f} | {means[i]:+.4f} | "
           f"{arms['planted']['mean_signed_D'][i]:+.4f} |" for i, key in enumerate(lists)]
    (out / "control.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def fewer_strokes(key):
    x, y = key.split("/")
    if STROKES[x] == STROKES[y]:
        return None
    return x if STROKES[x] < STROKES[y] else y


def score_file(lines, lists):
    null = null_rows(lines, lists)
    row = observed_row(lines, lists)
    pool = Pool(null)
    q = pool.q(row)
    keys = list(lists)
    sums = t1600.totals(lines)
    classes = {}
    for i, key in enumerate(keys):
        x, y = key.split("/")
        rest = Pool(null, [j for j in range(len(keys)) if j != i])
        further = x if row[i] > 0 else y
        classes[key] = {"D": row[i], "sd": pool.sd[i], "z": row[i] / pool.sd[i],
                        "share_of_Q": (row[i] / pool.sd[i]) ** 2 / q, "Q_without": rest.q(row),
                        "p_without": rest.p(row), "further_right": further, "fewer_strokes": fewer_strokes(key),
                        "strata": t1600.stratified(lists[key], sums), "twins": len(lists[key])}
    subsets = {}
    for name, inside in (("holding ch, sh, k, ckh or cth", True), ("holding none of them", False)):
        keep = [i for i, key in enumerate(keys) if bool(THREE_PAIR_GLYPHS & set(key.split("/"))) == inside]
        part = Pool(null, keep)
        subsets[name] = {"classes": [keys[i] for i in keep], "Q": part.q(row), "p": part.p(row)}
    ranked = [r for r in classes.values() if r["fewer_strokes"]]
    counts = [0] * (int(pool.null[-1]) + 1)
    for value in pool.null:
        counts[int(value)] += 1
    return {"Q": q, "p": pool.p(row), "null": pool.summary(), "null_counts": counts, "classes": classes,
            "subsets": subsets, "fewer_strokes_right": sum(r["further_right"] == r["fewer_strokes"] for r in ranked),
            "fewer_strokes_ranked": len(ranked)}


def score_table(result, title):
    n = result["null"]
    md = [f"## {title}", "",
          f"Q = {result['Q']:.2f}, p = {result['p']:.4f}. Null Q: mean {n['mean']:.2f}, 95th percentile "
          f"{n['q95']:.2f}, 99th {n['q99']:.2f}, max {n['max']:.2f}.", "",
          "| Class | Twins | D | Null sd | z | Share of Q | p without it | Further right | Fewer strokes | "
          "Length-stratified |", "|---|---:|---:|---:|---:|---:|---:|---|---|---:|"]
    md += [f"| `{key}` | {r['twins']} | {t1600.fmt(r['D'])} | {r['sd']:.4f} | {r['z']:+.2f} | "
           f"{100 * r['share_of_Q']:.1f}% | {r['p_without']:.4f} | `{r['further_right']}` | "
           f"{'`' + r['fewer_strokes'] + '`' if r['fewer_strokes'] else 'tie'} | {t1600.fmt(r['strata'])} |"
           for key, r in result["classes"].items()]
    md += ["", "| Classes, not deciding | Count | Q | p |", "|---|---:|---:|---:|"]
    md += [f"| {name}: {', '.join(f'`{k}`' for k in s['classes'])} | {len(s['classes'])} | {s['Q']:.2f} | "
           f"{s['p']:.4f} |" for name, s in result["subsets"].items()]
    md += ["", f"Form with fewer strokes further right: {result['fewer_strokes_right']} of "
           f"{result['fewer_strokes_ranked']} classes that differ in stroke count.", ""]
    return md


def run_score(dl, out):
    if not json.loads((out / "control.json").read_text())["gate"]:
        raise SystemExit("control-failed: the manuscript is not scored")
    data = {}
    for name in t1619.NAMES:
        data[name] = score_file(*t1619.checked_pairs(dl, T1619_OUT, name))
    data["verdict"] = verdict(data["GC2a"]["p"])
    t1600.dump(out, "score.json", data)
    md = ["# T1633 score", "", f"Verdict: **{data['verdict']}**.", "",
          "For a class X/Y, D is mean rightwardness of X words minus Y words within twin pairs. z is D over its "
          "shuffle SD. Q is the sum of z squared.", ""]
    md += score_table(data["GC2a"], "GC2a (deciding)")
    md += score_table(data["IT2a"], "IT2a (exploratory, no control)")
    (out / "score.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def check():
    t1619.FAMILY["t"], t1619.FAMILY["u"] = {"a"}, {"b"}
    lines = [("A", "1", ["x", "a", "b", "c", "d", "x"])] * 50
    for p in (0.0, 0.5, 1.0):
        assert joint_copy(lines, [("t", p, 1)], "s") == t1600.copy_of(lines, "t", "s", p)

    def mean_place(copy, word):
        return sum(words.index(word) for _, _, words in copy) / len(copy)

    plain, right, left = (mean_place(joint_copy(lines, m, "s"), "a")
                          for m in ([], [("t", 1.0, 1)], [("t", 1.0, -1)]))
    assert left < plain < right, (left, plain, right)
    both = joint_copy(lines, [("t", 1.0, 1), ("u", 1.0, -1)], "s")
    assert all(sorted(w) == sorted(lines[0][2]) and w[0] == w[-1] == "x" for _, _, w in both)
    null = [[float(i % 3 - 1), float(i % 5 - 2)] for i in range(150)]
    pool = Pool(null)
    assert abs(pool.q([pool.sd[0], 2 * pool.sd[1]]) - 5) < 1e-9
    assert pool.p([9.0, 9.0]) == 1 / 151 and pool.p([0.0, 0.0]) == 1.0
    ramp = Pool([[float(v)] for v in range(1, 10_001)])
    for level in (SUPPORT, REFUTE):
        at = [ramp.cut(level)]
        above = [at[0] + ramp.sd[0] ** 2]
        row = lambda q: [ramp.sd[0] * q[0] ** 0.5]
        assert ramp.p(row(at)) > level > ramp.p(row(above)), level
    assert [verdict(0.009), verdict(0.01), verdict(0.05), verdict(0.0501)] == ["supported", "mixed", "mixed", "refuted"]
    assert gate(18, 1) and not gate(17, 0) and not gate(20, 2)
    assert [fewer_strokes(k) for k in ("ch/d", "d/e", "k/sh", "a/o")] == ["d", "e", "k", None]
    assert signs("x", 0, 12) == signs("x", 0, 12) and set(signs("x", 0, 40)) == {-1, 1}
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1633"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    {"control": run_control, "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()
