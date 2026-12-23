"""Judge T072's printed values under the reviewed conventions. Writes checks.csv and unstated.csv."""
import argparse
import csv
import math
import random
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
from t1417_recount import D, draws, load, measure, mi  # noqa: E402

REVIEWED = dict(braces="delete", types="P", compound=True, gap="clear", strict=True, numbered=True, tags=True)
SHUFFLES, SUBSAMPLES = 5, 1  # as the reviewed script runs them

REPORT = {"A": {"n": 793, "clear": (0.113, 0.08), "uncertain": (0.479, 0.34), "ratio": 4.2},
          "B": {"n": 1614, "clear": (0.221, 0.14), "uncertain": (0.581, 0.36), "ratio": 2.6}}


def tolerances(r):
    out = {}
    for name in ("clear", "uncertain"):
        g = r[name]
        target = math.sqrt(g["vs"] / SUBSAMPLES + g["vp"] / (SUBSAMPLES * SHUFFLES))
        se = math.sqrt(target ** 2 + g["se"] ** 2)
        out[name] = (4 * se + 0.0005, 4 * se / r["within"] + 0.005, se)
    rel = math.hypot(*(out[k][2] / r[k]["excess"] for k in ("clear", "uncertain")))
    out["ratio"] = 4 * r["ratio"] * rel + 0.05
    return out


def checks(result):
    rows = []

    def exact(name, target, own, deciding="yes"):
        rows.append([name, target, own, "exact", deciding, "yes" if target == own else "no"])

    def near(name, target, own, tol, places, deciding="yes"):
        rows.append([name, target, f"{own:.{places}f}", f"{tol:.{places}f}", deciding,
                     "yes" if abs(target - own) <= tol else "no"])

    tol = {L: tolerances(result[L]) for L in "AB"}
    for L in "AB":
        r, t, want = result[L], tol[L], REPORT[L]
        for name in ("clear", "uncertain"):
            exact(f"t072.md {L} {name} pairs", want["n"], r["n"])
            near(f"t072.md {L} {name} excess", want[name][0], r[name]["excess"], t[name][0], 4)
            near(f"t072.md {L} {name} R", want[name][1], r[name]["R"], t[name][1], 3)
        near(f"t072.md {L} ratio", want["ratio"], r["ratio"], t["ratio"], 2)
    for L in "AB":
        r, t, want = result[L], tol[L], REPORT[L]
        exact(f"F067 {L} pairs each", want["n"], r["n"])
        near(f"F067 {L} clear excess", want["clear"][0], r["clear"]["excess"], t["clear"][0], 4)
        near(f"F067 {L} uncertain excess", want["uncertain"][0], r["uncertain"]["excess"], t["uncertain"][0], 4)
    for name, L, target, kind in (("ratio low", "B", 2.6, "ratio"), ("ratio high", "A", 4.2, "ratio")):
        near(f"F067 {name}", target, result[L]["ratio"], tol[L][kind], 2)
    for name, L, group, target in (("uncertain R low", "A", "uncertain", 0.34), ("uncertain R high", "B", "uncertain", 0.36),
                                   ("clear R low", "A", "clear", 0.08), ("clear R high", "B", "clear", 0.14)):
        near(f"F067 {name}", target, result[L][group]["R"], tol[L][group][1], 3)
    for L, want in (("A", "yes"), ("B", "no")):
        r = result[L]
        met = "yes" if r["uncertain_total"] >= 500 and r["uncertain"]["R"] >= 3 * r["clear"]["R"] else "no"
        exact(f"call {L} uncertain spaces stream-like (3x and >= 500)", want, met)
    overall = "yes" if rows[-1][2] == rows[-2][2] == "yes" else "no"
    exact("F067 status refuted (not stream-like in both)", "refuted", "supported" if overall == "yes" else "refuted")
    top = 0.09  # highest language R in results/t071.md
    exact("F067 B clear R above every language in t071.md", "yes",
          "yes" if result["B"]["clear"]["R"] > top else "no", "no")
    return rows


VARIANTS = [("reviewed", "", {}),
            ("rosettes", "paragraph lines of fRos (Currier B) included", {"numbered": False}),
            ("braces", "letters inside {} kept", {"braces": "keep"}),
            ("drawing_gap", "<-> and <~> end the chain instead of <-> counting as a clear space and <~> as nothing", {"gap": "end"}),
            ("odd_words", "apostrophes dropped and @nnn; kept as a glyph instead of rejecting the word", {"strict": False}),
            ("loci", "all locus types instead of paragraph lines", {"types": ""}),
            ("glyphs", "one character per glyph instead of ch sh cth ckh cph cfh", {"compound": False})]

CODE = "scripts/t072_uncertain.py"
WHERE = {"reviewed": CODE, "rosettes": CODE + ":20", "braces": CODE + ":24", "drawing_gap": CODE + ":23-24",
         "odd_words": CODE + ":28", "loci": CODE + ":20", "glyphs": CODE + ":29 (scripts/song_check.py:22)"}
# steps with no alternative count in the table: (key, reviewed convention, place, effect)
NOTES = [("subsample", "one subsample of the clear pairs, seed 2", CODE + ":37",
          "clear values are a single draw; see run.log for how often the 3x bar is met"),
         ("shuffles", "baseline is the mean of 5 shuffles, seeds 0 to 4", CODE + ":10", "covered by the tolerance"),
         ("baseline", "right-word first glyphs shuffled among the group's own pairs; T071 shuffles words within pages",
          CODE + ":11 (scripts/t045_separators.py:15)", "R here is not the same estimator as T071's; not quantified"),
         ("within_mi", "within-word MI over all adjacent glyph pairs, not only the cells seen across spaces",
          CODE + ":31", "one denominator per language for both groups"),
         ("lines", "pairs never cross a line; T071 joins the lines of a page", CODE + ":17",
          "not quantified")]


def replay(data):
    """Seeded as the reviewed script: subsample seed 2, shuffle seeds 0 to 4."""
    out = []
    for L, (clear, unsure, within) in data.items():
        base = mi(within)
        for name, pairs in (("clear", random.Random(2).sample(clear, min(len(clear), len(unsure)))),
                            ("uncertain", unsure)):
            shuffled = []
            for s in range(SHUFFLES):
                firsts = [b for _, b in pairs]
                random.Random(s).shuffle(firsts)
                shuffled.append(mi([(a, b) for (a, _), b in zip(pairs, firsts)]))
            e = mi(pairs) - sum(shuffled) / SHUFFLES
            out.append(f"replay {L} {name}: pairs {len(pairs)} excess {e:+.3f} R {e / base:.2f}")
        u, c = (float(line.split()[-3]) for line in (out[-1], out[-2]))
        out.append(f"replay {L} ratio from rounded excesses {u / c:.2f}")
    return out


def call_spread(data, trials=4000, seed=7):
    """Share of runs, each with one subsample and five shuffles, in which the 3x bar is met."""
    out = []
    for L, (clear, unsure, _) in data.items():
        rng = random.Random(seed + (L == "B"))
        hits = 0
        for _ in range(trials):
            value = []
            for pairs in (clear, unsure):
                sample = rng.sample(pairs, len(unsure)) if len(pairs) > len(unsure) else pairs
                lefts, firsts = [a for a, _ in sample], [b for _, b in sample]
                base = 0.0
                for _ in range(SHUFFLES):
                    rng.shuffle(firsts)
                    base += mi(list(zip(lefts, firsts)))
                value.append(mi(sample) - base / SHUFFLES)
            hits += value[1] >= 3 * value[0]
        out.append(f"exploratory {L}: 3x bar met in {hits} of {trials} runs")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("ivtff")
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    unstated, data0 = [], None
    for key, text, change in VARIANTS:
        data = load(args.ivtff, **{**REVIEWED, **change})
        result = measure(data)
        if key == "reviewed":
            data0 = data
            rows = checks(result)
            with open(args.out / "checks.csv", "w", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(["name", "T072", "recount", "tolerance", "deciding", "pass"])
                w.writerows(rows)
        for L in "AB":
            r = result[L]
            unstated.append([key, text, WHERE[key], "", L, r["n"], f"{r['clear']['excess']:.4f}", f"{r['uncertain']['excess']:.4f}",
                             f"{r['clear']['R']:.3f}", f"{r['uncertain']['R']:.3f}", f"{r['ratio']:.2f}"])
    with open(args.out / "unstated.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "change_from_reviewed_or_convention", "where", "effect", "language", "pairs", "clear_excess",
                    "uncertain_excess", "clear_R", "uncertain_R", "ratio"])
        w.writerows(unstated)
        w.writerows([*note] + [""] * 7 for note in NOTES)
    print(f"draws {D}")
    for line in replay(data0) + call_spread(data0):
        print(line)
    print(f"deciding rows {sum(r[4] == 'yes' for r in rows)} failing {sum(r[4] == 'yes' and r[5] == 'no' for r in rows)}")
    print(f"other rows {sum(r[4] == 'no' for r in rows)} failing {sum(r[4] == 'no' and r[5] == 'no' for r in rows)}")
