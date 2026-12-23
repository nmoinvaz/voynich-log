"""T1388 judged recount under T060's conventions, checked against results/t060.md and F071.

usage: t1388_checks.py DL REPORT OUT [--draws N]
"""
import argparse
import csv
import math
import random
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1388_recount import CELLS, maxdev, mi  # noqa: E402

REVIEWED = {"braces": "deleted", "words": "drop", "folio": "numbered", "drawing": "join",
            "glyph": "compound"}
BLIND = {"braces": "kept", "words": "strip", "folio": "any", "drawing": "split", "glyph": "letter"}
UNIT = {"compound": re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]"), "letter": re.compile(r"[a-z]")}
F071_DEV = {"A": 25, "B": 23}
F071_RANGE = {"A": (0.114, 0.163), "B": (0.186, 0.284)}


def split_words(text, how):
    text = text.replace("<->", ".")
    if how["drawing"] == "split":
        text = text.replace("<~>", ".")
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    text = re.sub(r"<[^>]*>", "", text)
    if how["braces"] == "deleted":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = re.sub(r"\{([^}]*)\}", r"\1", text)
    words = re.split(r"[.,]", text.strip())
    if how["words"] == "strip":
        words = [re.sub(r"[^a-z]", "", re.sub(r"@\d+;", "", w).lower()) for w in words]
        return [w for w in words if w]
    return [w for w in words if re.fullmatch(r"[a-z]+", w)]


def cells(path, how):
    page_re = r"f\d+[rv]\d?" if how["folio"] == "numbered" else r"f\w+"
    lang = {}
    out = {a: {c: [] for c in CELLS} for a in "AB"}
    unit = UNIT[how["glyph"]]
    for raw in path.read_text(encoding="utf-8").splitlines():
        head = re.match(rf"<({page_re})>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        locus = re.match(rf"<({page_re})\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not locus or locus[1] not in lang:
            continue
        units = [unit.findall(w) for w in split_words(locus[2], how)]
        n = len(units)
        for i in range(n - 1):
            key = "first" if i == 0 else "last" if i == n - 2 else str(i + 1) if i < 5 else "6+"
            out[lang[locus[1]]][key].append((units[i][-1], units[i + 1][0]))
    return out


def excess(sample, rngs):
    left = [a for a, _ in sample]
    null = []
    for rng in rngs:
        right = [b for _, b in sample]
        rng.shuffle(right)
        null.append(mi(left, right))
    return mi(left, [b for _, b in sample]) - sum(null) / len(null)


def replay(pairs):
    """The five fixed seeds of the reviewed script."""
    values = []
    for j in range(5):
        sample = random.Random(j).sample(pairs, min(1000, len(pairs)))
        values.append(excess(sample, [random.Random(s) for s in range(5)]))
    return sum(values) / 5


def independent(pairs, seed, draws):
    rng = random.Random(seed)
    return [excess(rng.sample(pairs, min(1000, len(pairs))), [rng] * 5) for _ in range(draws)]


def report_rows(path):
    pairs, values, dev = {}, {}, {}
    names = {"first pair": "first", "last pair": "last"}
    for line in path.read_text(encoding="utf-8").splitlines():
        f = [x.strip() for x in line.strip("|").split("|")]
        if len(f) < 4 or not f[0].startswith("Voynich"):
            continue
        lang = f[0][-1]
        if f[1].startswith("max"):
            dev[lang] = int(f[3].split("%")[0])
            continue
        cell = names.get(f[1], f[1].removeprefix("pair "))
        pairs[lang, cell] = int(f[2].replace(",", ""))
        values[lang, cell] = float(f[3])
    return pairs, values, dev


def write(path, header, rows):
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dl", type=Path)
    ap.add_argument("report", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--draws", type=int, default=1000)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    zl = args.dl / "ivtff" / "ZL3b-n.txt"
    t_pairs, t_values, t_dev = report_rows(args.report)
    assert len(t_pairs) == 14 and t_dev == F071_DEV

    checks, values, tables5 = [], [], []

    def check(name, target, own, tol, deciding, fmt):
        checks.append([name, fmt % target, fmt % own, "exact" if tol is None else fmt % tol,
                       "yes" if deciding else "no",
                       "pass" if (own == target if tol is None else abs(own - target) <= tol)
                       else "FAIL"])

    for loader in ("deleted", "kept"):
        judged = loader == "deleted"
        tag = "" if judged else " [committed loader]"
        tables = cells(zl, {**REVIEWED, "braces": loader})
        for lang, table in tables.items():
            per = {c: independent(table[c], f"{lang}-{c}", args.draws) for c in CELLS}
            mean = {c: statistics.fmean(per[c]) for c in CELLS}
            tol = {}
            for c in CELLS:
                sd = statistics.stdev(per[c])
                tol[c] = 4 * sd * math.sqrt(1 / args.draws + 1 / 5) + 0.0005
                fixed = replay(table[c])
                values.append([loader, lang, c, len(table[c]), f"{mean[c]:.5f}", f"{sd:.5f}",
                               f"{fixed:+.3f}"])
                check(f"{lang} {c} pairs{tag}", t_pairs[lang, c], len(table[c]), None, judged, "%d")
                check(f"{lang} {c} excess{tag}", t_values[lang, c], mean[c], tol[c], judged, "%.4f")
                check(f"{lang} {c} excess, reviewed seeds{tag}", t_values[lang, c],
                      float(f"{fixed:.3f}"), None, False, "%.3f")
            for end, pick, target in (("min", min, F071_RANGE[lang][0]),
                                      ("max", max, F071_RANGE[lang][1])):
                c = pick(CELLS, key=lambda k: t_values[lang, k])
                check(f"{lang} F071 range {end}{tag}", target, pick(mean.values()), tol[c],
                      judged, "%.4f")
            small = [maxdev([statistics.fmean(per[c][k:k + 5]) for c in CELLS])
                     for k in range(0, args.draws - 4, 5)]
            se = statistics.stdev(small)
            tables5.append([loader, lang, len(small), f"{100 * statistics.fmean(small):.1f}",
                            f"{100 * se:.1f}", f"{sum(d > 0.30 for d in small) / len(small):.3f}"])
            dtol = 100 * 4 * se * math.sqrt(1 + 5 / args.draws) + 0.5
            dev = 100 * maxdev(list(mean.values()))
            check(f"{lang} max deviation %{tag}", t_dev[lang], dev, dtol, judged, "%.2f")
            seeds = 100 * maxdev([replay(table[c]) for c in CELLS])
            check(f"{lang} max deviation %, reviewed seeds{tag}", t_dev[lang], float(f"{seeds:.0f}"),
                  None, False, "%.0f")
            checks.append([f"{lang} call: all within 30%{tag}", "yes",
                           "yes" if dev <= 30 else "no", "exact", "yes" if judged else "no",
                           "pass" if dev <= 30 else "FAIL"])

    write(args.out / "checks.csv",
          ["name", "T060", "recount", "tolerance", "deciding", "pass"], checks)
    write(args.out / "values.csv",
          ["loader", "lang", "cell", "pairs", "excess", "sd_per_draw", "reviewed_seeds"], values)
    # Exploratory: how often a rerun of the five-draw table would cross the 30% bar.
    write(args.out / "tables5.csv",
          ["loader", "lang", "tables", "mean_maxdev_percent", "sd", "share_above_30"], tables5)

    # Each unstated step switched alone back to the blind reading.
    base = cells(zl, REVIEWED)
    steps = []
    for step in REVIEWED:
        other = cells(zl, {**REVIEWED, step: BLIND[step]})
        for lang in "AB":
            means = {c: statistics.fmean(independent(other[lang][c], f"{lang}-{c}", args.draws))
                     for c in CELLS}
            ref = {c: statistics.fmean(independent(base[lang][c], f"{lang}-{c}", args.draws))
                   for c in CELLS}
            shift = max(CELLS, key=lambda c: abs(means[c] - ref[c]))
            steps.append([step, REVIEWED[step], BLIND[step], lang,
                          sum(map(len, other[lang].values())) - sum(map(len, base[lang].values())),
                          shift, f"{means[shift] - ref[shift]:+.4f}",
                          f"{100 * maxdev(list(means.values())):.1f}"])
    write(args.out / "toggles.csv",
          ["step", "reviewed", "blind", "lang", "pair_count_change", "cell_moved_most",
           "excess_change", "maxdev_percent"], steps)
    deciding = [c for c in checks if c[4] == "yes"]
    print(f"deciding {sum(c[5] == 'pass' for c in deciding)}/{len(deciding)}")


if __name__ == "__main__":
    main()
