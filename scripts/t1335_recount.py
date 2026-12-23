"""Recount of T724's restart pairs after a plant stem; steps are in results/t1335/plan.md."""
import csv
import json
import math
import random
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DATA = Path.home() / "Source/voynich-log/dl/ivtff"
READINGS = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
CLASSES = ["q", "C", "H", "o", "d", "y", "s", "t", "k", "p", "f", "X"]
PAIRS = [("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "C"), ("q", "H")]
PAIR_NAMES = ["y>o", "y>d", "o>q", "d>q", "s>q", "q>ch", "q>sh"]
SEVEN = set(PAIRS)
BENCH = {"ckh": "k", "cth": "t", "cph": "p", "cfh": "f"}
CODE = frozenset({"language", "letters", "bench", "tilde", "latergap", "atstart", "skipempty", "sortpages"})
ROWS = ["post", "open", "own", "openers"]
LOCUS = re.compile(r"^<(f[^.>]+)\.[0-9]+[a-z]?,(.)([^>]+)>\s+(.*?)\s*$")
EXCHANGES = 10000
BOOTSTRAPS = 2000


def words(text):
    return [w for w in re.split(r"[.,\s]+", text) if w]


def clean(text, conv):
    text = text.replace("<~>", "" if "tilde" in conv else ".").replace("<->", "\t")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    text = re.sub(r"@[0-9]+;", "?", text)
    return text.split("\t")


def glyph_class(word, conv):
    if word.startswith("ch"):
        return "C"
    if word.startswith("sh"):
        return "H"
    if "bench" in conv and word[:3] in BENCH:
        return BENCH[word[:3]]
    return word[0] if word[0] in "qodystkpf" else "X"


def opener_and_post(segments, conv):
    """The line's first word, and the first word after the split (None if the line is not split)."""
    parts = [words(s) for s in segments]
    if "letters" in conv:
        parts = [[w for w in part if re.fullmatch("[a-z]+", w)] for part in parts]
    everything = [w for part in parts for w in part]
    opener = everything[0] if everything else None
    if "latergap" in conv:
        before, gap = 0, False
        for i, part in enumerate(parts):
            gap = gap or i > 0
            if part:
                if gap and before:
                    return opener, part[0]
                before, gap = before + len(part), False
        return opener, None
    split = len(parts) > 1 and parts[0] and any(parts[1:])
    return opener, next(w for part in parts[1:] for w in part) if split else None


def parse(path, conv):
    """Paragraph-locus lines in file order as (page, opener, post, starts, ends)."""
    out, tagged = [], set()
    for raw in path.read_text(encoding="utf-8").splitlines():
        header = re.match(r"<(f[^.>]+)>\s.*\$L=[AB]", raw)
        if header:
            tagged.add(header[1])
        m = LOCUS.match(raw)
        if not m or not m[3].startswith("P") or ("language" in conv and m[1] not in tagged):
            continue
        page, locator, text = m[1], m[2], m[4]
        opener, post = opener_and_post(clean(text, conv), conv)
        if opener is None and "skipempty" in conv:
            continue
        starts = "<%>" in text or ("atstart" in conv and locator == "@")
        out.append((page, opener, post, starts, "<$>" in text))
    return out


def units_of(lines, conv):
    """{page: [{row: (upper class, lower class)}]} in file order."""
    pages = {}
    for a, b in zip(lines, lines[1:]):
        if a[0] != b[0] or b[3] or a[4] or a[2] is None or b[2] is None:
            continue
        cls = lambda w: glyph_class(w, conv)
        low = cls(b[2])
        pages.setdefault(a[0], []).append({
            "post": (cls(a[2]), low),
            "open": (cls(a[1]), low),
            "own": (cls(b[1]), low),
            "openers": (cls(a[1]), cls(b[1])),
        })
    return dict(sorted(pages.items())) if "sortpages" in conv else pages


def page_stats(units):
    """One page's observed and exact expected seven-pair and same-glyph counts."""
    n = len(units)
    up = Counter(u for u, _ in units)
    low = Counter(w for _, w in units)
    seen = Counter(units)
    return {
        "o": sum(seen[p] for p in PAIRS),
        "e": sum(up[a] * low[b] for a, b in PAIRS) / n,
        "pair_o": [seen[p] for p in PAIRS],
        "pair_e": [up[a] * low[b] / n for a, b in PAIRS],
        "same_o": [seen[c, c] for c in CLASSES],
        "same_e": [up[c] * low[c] / n for c in CLASSES],
    }


def exchange_null(pages, observed):
    rng = random.Random(724)
    ups = [[u for u, _ in page] for page in pages]
    lows = [[w for _, w in page] for page in pages]
    total = squares = above = 0
    for _ in range(EXCHANGES):
        count = 0
        for up, low in zip(ups, lows):
            shuffled = low[:]
            rng.shuffle(shuffled)
            count += sum(pair in SEVEN for pair in zip(up, shuffled))
        total += count
        squares += count * count
        above += count >= observed
    mean = total / EXCHANGES
    sd = math.sqrt(squares / EXCHANGES - mean * mean)
    return (1 + above) / (EXCHANGES + 1), mean, sd


def percentile(ordered, q):
    at = (len(ordered) - 1) * q
    lo = math.floor(at)
    hi = min(lo + 1, len(ordered) - 1)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (at - lo)


def bootstrap(stats, seed):
    rng = random.Random(seed)
    cells = [(s["o"], s["e"]) for s in stats]
    ratios = []
    for _ in range(BOOTSTRAPS):
        o = e = 0.0
        for a, b in rng.choices(cells, k=len(cells)):
            o += a
            e += b
        ratios.append(o / e)
    ratios.sort()
    return percentile(ratios, 0.025), percentile(ratios, 0.975)


def score(pages, row):
    units = [[u[row] for u in page] for page in pages.values()]
    stats = [page_stats(page) for page in units]
    o = sum(s["o"] for s in stats)
    e = sum(s["e"] for s in stats)
    p, mean, sd = exchange_null(units, o)
    if abs(mean - e) > 4 * sd / math.sqrt(EXCHANGES):
        sys.exit(f"{row}: simulated mean {mean} is not the exact {e}")
    lo, hi = bootstrap(stats, 724)
    spread = [bootstrap(stats, seed) for seed in range(1001, 1021)]
    summed = lambda key, size: [sum(s[key][i] for s in stats) for i in range(size)]
    same_o, same_e = summed("same_o", len(CLASSES)), summed("same_e", len(CLASSES))
    return {
        "o": o, "e": e, "oe": o / e, "p": p, "null_mean": mean, "null_sd": sd,
        "lo": lo, "hi": hi,
        "lo_se": statistics.stdev(x for x, _ in spread),
        "hi_se": statistics.stdev(x for _, x in spread),
        "pair_o": dict(zip(PAIR_NAMES, summed("pair_o", len(PAIRS)))),
        "pair_e": dict(zip(PAIR_NAMES, summed("pair_e", len(PAIRS)))),
        "same_o": dict(zip(CLASSES, same_o)),
        "same_e": dict(zip(CLASSES, same_e)),
        "same_total_o": sum(same_o), "same_total_e": sum(same_e),
        "same_oe": sum(same_o) / sum(same_e),
    }


def call(rows):
    up = {r: rows[r]["o"] > rows[r]["e"] and rows[r]["p"] < 0.05 for r in ("post", "open", "own")}
    if up["post"] and not up["open"] and not up["own"]:
        return "glance"
    if up["open"] and rows["open"]["oe"] >= rows["post"]["oe"]:
        return "recall"
    if up["own"]:
        return "own-line"
    return "mixed"


def recount(conv):
    result = {}
    for name, file in READINGS.items():
        pages = units_of(parse(DATA / file, conv), conv)
        rows = {row: score(pages, row) for row in ROWS}
        result[name] = {"units": sum(map(len, pages.values())), "pages": len(pages),
                        "verdict": call(rows), "rows": rows}
    return result


STEPS = {
    "language": ("only pages with $L=A or B in their header", "every page",
                 "scripts/t328_gap_junction.py:16,27"),
    "letters": ("words with a character outside a-z are dropped", "kept",
                "scripts/t328_gap_junction.py:26"),
    "bench": ("cth ckh cph cfh take class t k p f", "X", "scripts/t658_screen.py:14,20"),
    "tilde": ("<~> is removed, joining the words", "separates words",
              "scripts/t328_gap_junction.py:22"),
    "latergap": ("split at the first <-> with a kept word before it", "at the first <->",
                 "scripts/t328_gap_junction.py:26"),
    "atstart": ("locator @ also starts a paragraph", "only <%> does",
                "scripts/t328_gap_junction.py:21"),
    "skipempty": ("a line with no kept word is skipped, so its neighbors pair",
                  "it stays between them", "scripts/t328_gap_junction.py:27"),
    "sortpages": ("pages sorted by name before the exchanges", "file order",
                  "scripts/t705_break.py:60"),
}


def tallies(conv):
    out = {}
    for name, file in READINGS.items():
        pages = units_of(parse(DATA / file, conv), conv)
        stats = {r: [page_stats([u[r] for u in page]) for page in pages.values()] for r in ROWS}
        out[name] = [sum(map(len, pages.values())), len(pages),
                     *(sum(s["o"] for s in stats[r]) for r in ROWS),
                     *(sum(sum(s["same_o"]) for s in stats[r]) for r in ROWS)]
    return out


def unstated(path):
    code, plan = tallies(CODE), tallies(frozenset())
    head = ["units", "pages", *(f"O {r}" for r in ROWS), *(f"same O {r}" for r in ROWS)]

    def moved(before, after):
        return "; ".join(f"{name} {h} {x}>{y}" for name in READINGS
                         for h, x, y in zip(head, before[name], after[name]) if x != y) or "none"

    def own_p(conv):
        return " ".join(f"{name} {exact_tail(units_of(parse(DATA / file, conv), conv), 'own')[1]:.4f}"
                        for name, file in READINGS.items())

    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "T724 code", "plan", "source", "added alone to the plan reading",
                    "removed alone from the code reading", "exact p (iii), added alone",
                    "exact p (iii), removed alone"])
        for step, (theirs, mine, source) in STEPS.items():
            w.writerow([step, theirs, mine, source, moved(plan, tallies(frozenset({step}))),
                        moved(code, tallies(CODE - {step})), own_p(frozenset({step})),
                        own_p(CODE - {step})])
        w.writerow(["bootstrap", "numpy default_rng(724)", "random.Random(724)",
                    "scripts/t721_post.py:54", "interval bounds only", "not run: standard library only",
                    "none", "none"])


def report_targets():
    """(reading, row, quantity, printed value, line) for every number in T724's two observed sections."""
    path = REPO / "results/t724/t724.md"
    reading = table = None
    for n, line in enumerate(path.read_text().splitlines(), 1):
        if line.startswith("#"):
            m = re.match(r"###? (ZL3b|IT2a): (.*)", line)
            reading, table = (m[1], m[2].split(" (")[0]) if m else (None, None)
            continue
        if not reading or not line.startswith("|") or line.startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        row = {"(i)": "post", "(ii)": "open", "(iii)": "own", "Beside:": "openers",
               "Openers,": "openers"}.get(cells[0].split(" ")[0])
        at = f"results/t724/t724.md:{n}"
        if table == "observed" and row:
            units, pages, o, e, oe, interval, p = cells[1:]
            lo, hi = interval.split(" to ")
            for key, value in zip(("units", "pages", "o", "e", "oe", "lo", "hi", "p"),
                                  (units, pages, o, e, oe, lo, hi, p)):
                yield reading, row, key, value, at
        elif table == "O/E per pair" and row:
            for pair, cell in zip(PAIR_NAMES, cells[1:]):
                o, e, oe = re.match(r"(\d+)/([\d.]+) = ([\d.]+)", cell).groups()
                yield reading, row, f"pair_o {pair}", o, at
                yield reading, row, f"pair_e {pair}", e, at
                yield reading, row, f"pair_oe {pair}", oe, at
        elif table == "same-glyph pairs" and row:
            for key, value in zip(("same_total_o", "same_total_e", "same_oe"), cells[1:]):
                yield reading, row, key, value, at
        elif table == "same-glyph pairs" and cells[0] in CLASSES:
            for r, cell in zip(ROWS, cells[1:]):
                o, e = cell.split(" / ")
                yield reading, r, f"same_o {cells[0]}", o, at
                yield reading, r, f"same_e {cells[0]}", e, at


def finding_targets():
    line = next(n for n, text in enumerate((REPO / "findings.csv").read_text().splitlines(), 1)
                if text.startswith("F814,"))
    values = {"post": {"units": "452", "o": "49", "e": "31.4", "oe": "1.56", "p": ".0001", "same_oe": ".60"},
              "open": {"o": "33", "e": "37.6", "oe": ".88", "same_oe": ".98"},
              "own": {"o": "58", "e": "49.8", "oe": "1.16", "p": ".058", "same_oe": "1.18"},
              "openers": {"oe": "1.76", "lo": "1.55", "hi": "1.98"}}
    for row, quantities in values.items():
        for key, value in quantities.items():
            yield "ZL3b", row, key, value, f"findings.csv:{line}"


def decides(row, key):
    if key in ("units", "pages"):
        return True
    if row == "openers":
        return key in ("oe", "lo", "hi")
    return key in ("o", "e", "oe", "same_oe") or (key == "p" and row != "open")


def lookup(reading, row, key):
    if key in ("units", "pages"):
        return reading[key]
    values = reading["rows"][row]
    name, _, part = key.partition(" ")
    if name == "pair_oe":
        return values["pair_o"][part] / values["pair_e"][part]
    return values[name][part] if part else values[name]


def compare(path, result):
    rows = []
    for source_name, targets in (("F814", finding_targets()), ("t724.md", report_targets())):
        for name, row, key, target, at in targets:
            mine = lookup(result[name], row, key)
            digits = len(target.partition(".")[2])
            half = 0.5 * 10 ** -digits
            shown = f"{mine:.{digits}f}"
            if key == "p":
                tolerance = 4 * math.sqrt(2 * mine * (1 - mine) / EXCHANGES) + half
            elif key in ("lo", "hi"):
                tolerance = 4 * math.sqrt(2) * result[name]["rows"][row][f"{key}_se"] + half
            else:
                tolerance = None
            if tolerance is None:
                ok = float(shown) == float(target)
            else:
                shown = f"{mine:.{digits + 1}f}"
                ok = abs(mine - float(target)) <= tolerance
            rows.append([f"{source_name} {name} {row} {key}", target, shown,
                         "exact" if tolerance is None else f"{tolerance:.5f}", ok, decides(row, key), at])
    for name, at in (("ZL3b", "results/t724/t724.md:3"), ("IT2a", None)):
        at = at or next(f"results/t724/t724.md:{n}" for n, line in
                        enumerate((REPO / "results/t724/t724.md").read_text().splitlines(), 1)
                        if line.startswith("## IT2a: observed"))
        got = result[name]["verdict"]
        rows.append([f"t724.md {name} verdict", "glance", got, "exact", got == "glance", True, at])
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T724", "recount", "tolerance", "pass", "deciding", "source"])
        w.writerows(rows)
    failed = [r for r in rows if not r[4]]
    print(f"checks {len(rows)}, deciding {sum(r[5] for r in rows)}, failed {len(failed)}")
    for r in failed:
        print("FAIL", *r)


def page_distribution(units):
    """Exact distribution of one page's seven-pair count over all exchanges of its lower classes."""
    scoring = {b for _, b in PAIRS}
    lows = Counter(w if w in scoring else "-" for _, w in units)
    kinds = sorted(lows)
    states = {(tuple(lows[k] for k in kinds), 0): 1}
    for up, _ in units:
        following = Counter()
        for (left, hits), ways in states.items():
            for i, k in enumerate(kinds):
                if left[i]:
                    rest = left[:i] + (left[i] - 1,) + left[i + 1:]
                    following[rest, hits + ((up, k) in SEVEN)] += ways * left[i]
        states = following
    total = math.factorial(len(units))
    return {hits: ways / total for (_, hits), ways in states.items()}


def exact_tail(pages, row):
    mass, observed = {0: 1.0}, 0
    for page in pages.values():
        units = [u[row] for u in page]
        observed += page_stats(units)["o"]
        joined, here = Counter(), page_distribution(units)
        for x, a in mass.items():
            for y, b in here.items():
                joined[x + y] += a * b
        mass = joined
    return observed, math.fsum(v for x, v in sorted(mass.items()) if x >= observed)


def exact_p(path):
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["convention", "reading", "row", "O", "exact upper-tail p"])
        for convention, conv in (("plan", frozenset()), ("code", CODE)):
            for name, file in READINGS.items():
                pages = units_of(parse(DATA / file, conv), conv)
                for row in ROWS:
                    observed, tail = exact_tail(pages, row)
                    w.writerow([convention, name, row, observed, f"{tail:.6g}"])


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for file, conv in (("recount.json", frozenset()), ("code.json", CODE)):
        result = recount(conv)
        (out / file).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        print(file)
        for name, r in result.items():
            print(name, r["units"], r["pages"], r["verdict"])
            for row in ROWS:
                x = r["rows"][row]
                print(f"  {row:8} {x['o']:4} {x['e']:.2f} {x['oe']:.3f} {x['lo']:.3f}-{x['hi']:.3f} "
                      f"p {x['p']:.4f} same {x['same_total_o']}/{x['same_total_e']:.1f} {x['same_oe']:.3f}")
    unstated(out / "unstated.csv")
    exact_p(out / "exact_p.csv")
    compare(out / "checks.csv", json.loads((out / "code.json").read_text()))


if __name__ == "__main__":
    main(sys.argv[1])
