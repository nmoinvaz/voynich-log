"""Count label tokens and distinct pages under the initial specification."""
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import argparse
import csv
import hashlib
import re

ROOT = Path(__file__).resolve().parents[1]
GROUPS = ("Zodiac", "Other")
BANDS = ("3-5", "6+", "all")


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def write(out, name, header, rows):
    out.mkdir(parents=True, exist_ok=True)
    with (out/(name+".csv")).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)


def labels(text):
    classes = {}
    for line_number, row in enumerate(text.splitlines(), 1):
        h = re.match(r"<(f[0-9]+[rv]\d*)>", row)
        if h:
            classes[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", row)).get("I", "")
            continue
        match = re.match(r"<(f[0-9]+[rv]\d*)\.(\d+),([@+*=~&/!]?)L\w*>\s*(.*)", row)
        if not match:
            continue
        page, index, marker, value = match.groups()
        value = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", value)
        value = re.sub(r"<[^>]*>|[{}]", "", re.sub(r"<[-~]>", ".", value))
        tokens = [w for w in re.split("[.,]", value) if re.fullmatch("[a-z]+", w)]
        yield line_number, page, index, classes.get(page, ""), tokens


def passes(x, n, y, m):
    return n > 0 and m > 0 and x*m >= 2*y*n


def measure(records):
    counts = {group: defaultdict(Counter) for group in GROUPS}
    pages = defaultdict(lambda: [0, 0])
    loci = []
    for line, page, locus, illustration, words in records:
        group = "Zodiac" if illustration == "Z" else "Other"
        pages[group, page, illustration][0] += 1
        pages[group, page, illustration][1] += len(words)
        loci.append((line, group, page, locus, illustration, len(words)))
        for word in words:
            counts[group][word][page] += 1
    summaries, recurring, ranking = [], [], []
    totals = {}
    for group, types in counts.items():
        number = sum(bool(n) for (g, p, kind), (l, n) in pages.items() if g == group)
        ordered = sorted(types, key=lambda word: -sum(types[word].values()))
        buckets = defaultdict(list)
        for rank, word in enumerate(ordered, 1):
            where = types[word]
            freq = sum(where.values())
            if group == "Zodiac" and rank <= 8:
                ranking.append((rank, word, freq))
            if freq < 3:
                continue
            band = "3-5" if freq <= 5 else "6+"
            buckets[band].append(len(where))
            buckets["all"].append(len(where))
            coverage = " ".join(f"{p}={n}" for p, n in where.items())
            recurring.append((group, word, freq, len(where), int(len(where) >= 3), band, coverage))
        for band in BANDS:
            n = len(buckets[band])
            hits = sum(span >= 3 for span in buckets[band])
            pct = f"{hits/n:.0%}" if n else ""
            summaries.append((group, number, band, n, hits, pct))
            totals[group, band] = (hits, n)
    decisions = []
    for band in BANDS:
        x, n = totals["Zodiac", band]
        y, m = totals["Other", band]
        if n and m:
            decisions.append((band, str(Fraction(x, n)), str(Fraction(y, m)),
                              str(Fraction(2*y, m)), int(2*y <= m),
                              "supported" if passes(x, n, y, m) else "refuted"))
    return dict(loci=("source group page locus I tokens", loci),
                pages=("group page I loci tokens", [(*key, *val) for key, val in pages.items()]),
                types=("group type tokens pages hit band page_counts", recurring),
                ranking=("rank type tokens", ranking), summary=("group pages band types hits share", summaries),
                decisions=("band zodiac other threshold reachable call", decisions))


def record(out, results):
    for name, (header, entries) in results.items():
        write(out, name, header, entries)
    print(out.name, results["summary"][1], results["ranking"][1], results["decisions"][1])


def run(data, out):
    raw = (data/"ZL3b-n.txt").read_bytes()
    write(out, "input", "file sha256", [("ZL3b-n.txt", hashlib.sha256(raw).hexdigest())])
    record(out, measure(labels(raw.decode("utf-8"))))


def verify(mutate):
    toy = ("<f1v2> <! $I=Z>\n<f1v2.1,@L0> {xy}.xy,[xz:xx].a?\n"
           "<f1v2.2,+P0> xy\n<f2r> <! $I=Z>\n<f2r.1,=L1> xy\n"
           "<f3r> <! $I=H>\n<f3r.1,+L> xy.xy.xy")
    facts = measure(labels(toy))
    first = facts["types"][1][0]
    require(first[:5] == ("Zodiac", "xy", 3, 2, int(mutate)), "token count versus page count")
    require(facts["types"][1][1][3] == 1, "separate populations")
    require(passes(2, 3, 1, 3) and not passes(3, 3, 2, 3), "twofold rule")
    sample = [(i, "f"+str(i)+"v", "1", "Z", ["zz", "ab"]) for i in range(3)]
    facts = measure(sample)
    require(facts["ranking"][1][0] == (1, "zz", 3), "ties")
    require(facts["summary"][1][0] == ("Zodiac", 3, "3-5", 2, 2, "100%"), "inclusive limits")


def cli(main, check):
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--mutate", action="store_true")
    parser.add_argument("paths", type=Path, nargs="*")
    args = parser.parse_args()
    check(args.mutate)
    if args.verify:
        print("fixtures passed")
    elif len(args.paths) == 2:
        main(*args.paths)
    else:
        parser.error("supply input and output directories")


if __name__ == "__main__":
    cli(run, verify)
