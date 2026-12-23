"""T1424 judged recount of T063. Usage: t1424_recount.py ZL3b-n.txt OUTDIR"""

import csv
import math
import random
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

REPLICATES = 200
DRAWS = 2000
TARGET = {"A": (11, "-0.48", "0.135"), "B": (52, "-0.26", "0.060")}
TARGET_LINE = {"A": "results/t063.md:3", "B": "results/t063.md:4"}
JUDGED = {"braces": "drop", "gap": "split", "unit": "glyph", "pairs": "page", "ties": "ordinal"}
VARIANTS = {
    "committed loader, brace letters kept": {"braces": "keep"},
    "<-> joins words": {"gap": "join"},
    "edge unit is one EVA letter": {"unit": "letter"},
    "edge pairs within lines only": {"pairs": "line"},
    "average ranks for ties": {"ties": "average"},
}
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def load(path, conv):
    """Pages in file order: (name, language, list of lines of words)."""
    lang, pages = {}, {}
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
            if head:
                lang[head[1]] = head[2]
                continue
            locus = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
            if not locus:
                continue
            text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", locus[2])
            text = text.replace("<->", "." if conv["gap"] == "split" else "")
            text = re.sub(r"<[^>]*>", "", text)
            text = re.sub(r"\{([^}]*)\}", r"\1" if conv["braces"] == "keep" else "", text)
            words = [w for w in text.replace(",", ".").split(".") if re.fullmatch(r"[a-z]+", w)]
            if words:
                pages.setdefault(locus[1], []).append(words)
    return [(name, lang.get(name), lines) for name, lines in pages.items()]


def near(a, b):
    """Edit distance exactly 1."""
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b):
        a, b = b, a
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))


class Page:
    def __init__(self, name, lines, conv):
        self.name = name
        self.words = [w for line in lines for w in line]
        types = set(self.words)
        self.near = {w: {v for v in types if near(w, v)} for w in types}
        unit = GLYPH.findall if conv["unit"] == "glyph" else list
        self.ends = {w: (unit(w)[0], unit(w)[-1]) for w in types}
        self.lengths = [len(line) for line in lines] if conv["pairs"] == "line" else [len(self.words)]

    def hits(self, words):
        return sum(not self.near[w].isdisjoint(words[max(0, i - 10):i]) for i, w in enumerate(words))

    def mi(self, words):
        pairs, start = [], 0
        for length in self.lengths:
            part = words[start:start + length]
            pairs += [(self.ends[a][1], self.ends[b][0]) for a, b in zip(part, part[1:])]
            start += length
        n = len(pairs)
        left = Counter(a for a, _ in pairs)
        right = Counter(b for _, b in pairs)
        return sum(c / n * math.log2(c * n / (left[a] * right[b]))
                   for (a, b), c in Counter(pairs).items())

    def measure(self, shuffles):
        n = len(self.words)
        real, counts = self.hits(self.words), [self.hits(s) for s in shuffles]
        real_mi, shuffled_mi = self.mi(self.words), [self.mi(s) for s in shuffles]
        return {
            "page": self.name,
            "words": n,
            "hits": real,
            "shuffled_hits": sum(counts),
            "share": real / n,
            "shuffled_share": sum(c / n for c in counts) / len(counts),
            # float arithmetic in the reviewed order, so near-ties rank as they did there
            "rel": real / n - sum(c / n for c in counts) / len(counts),
            "rel_exact": Fraction(len(counts) * real - sum(counts), len(counts) * n),
            "mi": real_mi,
            "edge": real_mi - sum(shuffled_mi) / len(shuffled_mi),
        }


def centered_ranks(values, ties):
    """Integer ranks summing to zero: twice the rank less n - 1."""
    n = len(values)
    if ties == "average":
        return [2 * sum(v < x for v in values) + sum(v == x for v in values) - n for x in values]
    out = [0] * n
    for k, i in enumerate(sorted(range(n), key=values.__getitem__)):
        out[i] = 2 * k - (n - 1)
    return out


def spearman_test(rel, edge, rnd, ties):
    rx, ry = centered_ranks(rel, ties), centered_ranks(edge, ties)
    observed = sum(a * b for a, b in zip(rx, ry))
    rho = observed / math.sqrt(sum(a * a for a in rx) * sum(b * b for b in ry))
    hits = 0
    for _ in range(DRAWS):
        rnd.shuffle(ry)
        hits += abs(sum(a * b for a, b in zip(rx, ry))) >= abs(observed)
    return rho, hits


def call(result):
    if all(rho > 0.3 and (hits + 1) / (DRAWS + 1) < 0.01 for rho, hits in result):
        return "one process"
    if all(abs(rho) < 0.1 for rho, _ in result):
        return "independent"
    return "undecided"


def chosen_pages(loaded, group, conv):
    return [Page(name, lines, conv) for name, lang, lines in loaded
            if lang == group and sum(map(len, lines)) >= 150]


def judged_run(data, conv):
    loaded = load(data, conv)
    out = {}
    for group in "AB":
        pages = chosen_pages(loaded, group, conv)
        rows = [p.measure([random.Random(s).sample(p.words, len(p.words)) for s in range(5)])
                for p in pages]
        rho, hits = spearman_test([r["rel"] for r in rows], [r["edge"] for r in rows],
                                  random.Random(0), conv["ties"])
        out[group] = {"pages": len(pages), "rows": rows, "rho": rho, "hits": hits,
                      "p": (hits + 1) / (DRAWS + 1)}
    out["call"] = call([(out[g]["rho"], out[g]["hits"]) for g in "AB"])
    return out


def replicate_run(data):
    loaded = load(data, JUDGED)
    pages = {g: chosen_pages(loaded, g, JUDGED) for g in "AB"}
    out = []
    for rep in range(REPLICATES):
        result = []
        for group in "AB":
            rel, edge = [], []
            for p in pages[group]:
                rnd = random.Random(f"t1424:{rep}:{p.name}")
                row = p.measure([rnd.sample(p.words, len(p.words)) for _ in range(5)])
                rel.append(row["rel"])
                edge.append(row["edge"])
            result.append(spearman_test(rel, edge, random.Random(f"t1424p:{rep}:{group}"),
                                        "ordinal"))
        out.append((rep, *result[0], *result[1], call(result)))
    return out


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def p_tolerance(target):
    p = float(target)
    return 4 * math.sqrt(2 * p * (1 - p) / DRAWS) + 0.0005


def main():
    data, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    judged = judged_run(data, JUDGED)
    checks = []

    def check(name, where, target, value, tolerance, ok, deciding):
        checks.append((name, where, target, value, tolerance, "yes" if ok else "no",
                       "yes" if deciding else "no"))

    def compare(label, result, deciding):
        for group in "AB":
            pages, rho, p = TARGET[group]
            where, got = TARGET_LINE[group], result[group]
            check(f"{label}: {group} pages", where, pages, got["pages"], "exact",
                  got["pages"] == pages, deciding)
            check(f"{label}: {group} rho", where, rho, f"{got['rho']:.4f}", "0.005",
                  abs(got["rho"] - float(rho)) <= 0.005, deciding)
            check(f"{label}: {group} p", where, p, f"{got['p']:.4f}", f"{p_tolerance(p):.4f}",
                  abs(got["p"] - float(p)) <= p_tolerance(p), deciding)
        check(f"{label}: call", "findings.csv:57", "undecided", result["call"], "exact",
              result["call"] == "undecided", deciding)

    compare("judged", judged, True)
    for name, change in VARIANTS.items():
        compare(name, judged_run(data, {**JUDGED, **change}), False)

    reps = replicate_run(data)
    summary = []
    for group, column in (("A", 1), ("B", 3)):
        _, target_rho, target_p = TARGET[group]
        rhos = [r[column] for r in reps]
        ps = [(r[column + 1] + 1) / (DRAWS + 1) for r in reps]
        for name, values, target, fmt in (("rho", rhos, target_rho, "{:.2f}"),
                                          ("p", ps, target_p, "{:.3f}")):
            mean = math.fsum(values) / len(values)
            sd = math.sqrt(math.fsum((v - mean) ** 2 for v in values) / (len(values) - 1))
            same = sum(fmt.format(v) == fmt.format(float(target)) for v in values)
            below = sum(v < float(target) for v in values)
            summary.append(f"{group} {name}: target {target}, mean {mean:.4f}, sd {sd:.4f}, "
                           f"range {min(values):.4f} to {max(values):.4f}, "
                           f"prints as target {same}/{len(values)}, below target {below}/{len(values)}")
    calls = Counter(r[5] for r in reps)
    summary.append("calls: " + ", ".join(f"{k} {v}/{len(reps)}" for k, v in sorted(calls.items())))

    page_rows, notes = [], []
    for group in "AB":
        got = judged[group]
        for r in got["rows"]:
            page_rows.append((group, r["page"], r["words"], r["hits"], r["shuffled_hits"],
                              f"{r['rel']:.6f}", f"{r['mi']:.6f}", f"{r['edge']:.6f}"))
        exact = centered_ranks([r["rel_exact"] for r in got["rows"]], "ordinal")
        as_float = centered_ranks([r["rel"] for r in got["rows"]], "ordinal")
        repeated = len(got["rows"]) - len({r["rel_exact"] for r in got["rows"]})
        moved = sum(a != b for a, b in zip(exact, as_float))
        notes.append(f"{group}: {repeated} repeated exact relative excesses, "
                     f"{moved} pages rank differently in exact and float arithmetic")
        notes.append(f"{group}: hits {got['hits']}/{DRAWS}, rho {got['rho']:.6f}, p {got['p']:.6f}")

    verdict = "supported" if all(c[5] == "yes" for c in checks if c[6] == "yes") else "refuted"
    write_csv(out / "checks.csv",
              ("check", "target_at", "target", "recount", "tolerance", "match", "deciding"), checks)
    write_csv(out / "pages.csv",
              ("group", "page", "words", "hits", "shuffled_hits_of_5", "rel_excess", "edge_mi",
               "edge_excess"), page_rows)
    write_csv(out / "replicates.csv",
              ("replicate", "A_rho", "A_hits", "B_rho", "B_hits", "call"),
              [(r[0], f"{r[1]:.6f}", r[2], f"{r[3]:.6f}", r[4], r[5]) for r in reps])
    with open(out / "recount.txt", "w", newline="\n", encoding="utf-8") as fh:
        fh.write("\n".join([f"verdict: {verdict}", f"call: {judged['call']}", *notes,
                            "own-seed replicates:", *summary]) + "\n")
    print((out / "recount.txt").read_text(encoding="utf-8"), end="")
    for c in checks:
        print(*c, sep=" | ")


if __name__ == "__main__":
    main()
