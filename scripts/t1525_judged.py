"""T1525: per-hand recount under the reviewed code's parse conventions, and the checks table.

Usage: t1525_judged.py IVTFF OUTDIR
"""
import csv
import math
import random
import re
import statistics
import sys
from pathlib import Path

from t1525_recount import GLYPH, HANDS, edge_mi, neighbors, relative_share

PAGE = r"<(f\d+[rv]\d?)"
OWN, TARGET = 200, 5
# hand: languages, pages, words, edge MI excess, neighbor-relative excess (%), line in results/t065.md
LOGGED = {
    "1": ("A", 112, 10481, 0.117, 2.3, 3),
    "2": ("B", 46, 10796, 0.227, 3.3, 4),
    "3": ("?AB", 31, 11705, 0.235, 2.2, 5),
    "4": ("?", 9, 504, 0.120, 1.4, 6),
    "5": ("B", 7, 873, 0.143, 2.9, 7),
}


def load(path, braces):
    """Return {hand: (languages, [page word lists])} from paragraph loci."""
    hand, lang, pages = {}, {}, {}
    with open(path, encoding="utf-8") as f:
        for raw in f:
            head = re.match(PAGE + r">\s", raw)
            if head:
                h, l = re.search(r"\$H=(\d)", raw), re.search(r"\$L=([AB])", raw)
                if h:
                    hand[head[1]] = h[1]
                if l:
                    lang[head[1]] = l[1]
                continue
            m = re.match(PAGE + r"\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
            if not m or m[1] not in hand:
                continue
            t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
            t = re.sub(r"<[^>]*>", "", t)
            t = re.sub(r"\{[^}]*\}", "", t) if braces == "delete" else re.sub(r"\{([^}]*)\}", r"\1", t)
            words = [tuple(GLYPH.findall(w)) for w in re.split(r"[.,]", t.strip()) if re.fullmatch(r"[a-z]+", w)]
            if words:
                pages.setdefault(m[1], []).extend(words)
    out = {}
    for h in HANDS:
        names = [p for p in pages if hand[p] == h]
        out[h] = ("".join(sorted({lang.get(p, "?") for p in names})), [pages[p] for p in names])
    return out


def letters(page):
    return [tuple("".join(w)) for w in page]


def measures(pages, near):
    """Edge MI in bits and share (%) of words with a relative in the 10 before, both within a page."""
    mi = edge_mi([[p] for p in pages])
    hits = sum(relative_share(letters(p), near) * len(p) for p in pages)
    return mi, 100 * hits / sum(map(len, pages))


def excess(pages, near, rngs):
    real = measures(pages, near)
    draws = [measures([rng.sample(p, len(p)) for p in pages], near) for rng in rngs]
    return [(real[i] - statistics.mean(d[i] for d in draws), statistics.stdev(d[i] for d in draws)) for i in (0, 1)]


def seeded(pages, near):
    """The logged draw scheme: one generator per seed 0 to 4, sampling page by page."""
    real = measures(pages, near)
    draws = []
    for seed in range(TARGET):
        rng = random.Random(seed)
        draws.append(measures([rng.sample(p, len(p)) for p in pages], near))
    return [real[i] - sum(d[i] for d in draws) / TARGET for i in (0, 1)]


def recount(path, braces):
    hands = load(path, braces)
    near = neighbors(list(dict.fromkeys(w for _, pages in hands.values() for p in pages for w in letters(p))))
    out = {}
    for h, (langs, pages) in hands.items():
        rng = random.Random(1525 + int(h))
        out[h] = dict(lang=langs, pages=len(pages), words=sum(map(len, pages)),
                      excess=excess(pages, near, [rng] * OWN), seeded=seeded(pages, near))
    return out


def write(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    ivtff, outdir = sys.argv[1], Path(sys.argv[2])
    results = {b: recount(ivtff, b) for b in ("delete", "keep")}
    write(outdir / "judged.csv",
          ["braces", "hand", "lang", "pages", "words", "mi_excess", "mi_sd", "near_excess", "near_sd",
           "mi_excess_seeds0to4", "near_excess_seeds0to4"],
          [[b, h, r["lang"], r["pages"], r["words"], f"{r['excess'][0][0]:.6f}", f"{r['excess'][0][1]:.6f}",
            f"{r['excess'][1][0]:.4f}", f"{r['excess'][1][1]:.4f}", f"{r['seeded'][0]:.6f}", f"{r['seeded'][1]:.4f}"]
           for b, res in results.items() for h, r in res.items()])

    judge, other = results["delete"], results["keep"]
    rows = []

    def add(name, logged, got, tol, deciding, ok, kept, line):
        rows.append([name, logged, got, tol, deciding, "yes" if ok else "no", kept, f"results/t065.md:{line}"])

    for h, (lang, npages, words, mi, near, line) in LOGGED.items():
        r, k = judge[h], other[h]
        add(f"hand{h}_words", words, r["words"], "exact", "yes", r["words"] == words, k["words"], line)
        add(f"hand{h}_pages", npages, r["pages"], "exact", "no", r["pages"] == npages, k["pages"], line)
        add(f"hand{h}_language", lang, r["lang"], "exact", "no", r["lang"] == lang, k["lang"], line)
        for i, (label, logged, half, fmt) in enumerate(
                (("mi_excess", mi, 0.0005, ".4f"), ("near_excess_pct", near, 0.05, ".3f"))):
            value, sd = r["excess"][i]
            tol = 4 * sd * math.sqrt(1 / TARGET + 1 / OWN) + half
            add(f"hand{h}_{label}", logged, format(value, fmt), format(tol, fmt), "yes",
                abs(value - logged) <= tol, format(k["excess"][i][0], fmt), line)

    def call(res):
        big = [h for h in res if res[h]["words"] >= 2000]
        ratios = [min(res[h]["excess"][i][0] for h in big) / max(res[h]["excess"][i][0] for h in big)
                  for i in (0, 1)]
        return ("text-wide" if min(ratios) >= 0.3 else "scribe-specific"), ratios, "".join(big)

    verdict, ratios, big = call(judge)
    add("call", "text-wide", verdict, "exact", "yes", verdict == "text-wide", call(other)[0], 3)
    for i, label in enumerate(("mi", "near")):
        add(f"min_over_max_{label}_hands_{big}", ">=0.30", f"{ratios[i]:.3f}", "bound", "no", ratios[i] >= 0.3,
            f"{call(other)[1][i]:.3f}", 3)
    for i, label, bounds, digits in ((0, "F060_mi_range", (0.12, 0.24), 2), (1, "F060_near_range_pct", (1.4, 3.3), 1)):
        def span(res, d=digits, j=i):
            values = [res[h]["excess"][j][0] for h in res]
            return f"{min(values):.{d}f} to {max(values):.{d}f}"
        add(label, f"{bounds[0]:.{digits}f} to {bounds[1]:.{digits}f}", span(judge), "printed digits", "no",
            span(judge) == f"{bounds[0]:.{digits}f} to {bounds[1]:.{digits}f}", span(other), 3)
    positive = all(v > 0 for r in judge.values() for v, _ in r["excess"])
    add("F060_every_hand_positive", "yes", "yes" if positive else "no", "sign", "no", positive,
        "yes" if all(v > 0 for r in other.values() for v, _ in r["excess"]) else "no", 3)
    for h in "23":
        ratio = judge[h]["excess"][0][0] / judge["1"]["excess"][0][0]
        add(f"F060_mi_hand{h}_over_hand1", "about 2 (doubles)", f"{ratio:.2f}", "1.5 to 2.5", "no",
            1.5 <= ratio < 2.5, f"{other[h]['excess'][0][0] / other['1']['excess'][0][0]:.2f}", 3)
    write(outdir / "checks.csv",
          ["name", "T065", "recount", "tolerance", "deciding", "pass", "kept_braces", "where"], rows)
    failed = [r[0] for r in rows if r[5] == "no"]
    print(f"checks {len(rows)}, deciding {sum(r[4] == 'yes' for r in rows)}, failed {failed}")


if __name__ == "__main__":
    main()
