import csv
import os
import random
import re
import statistics
import sys
from collections import Counter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATA = os.environ.get("T1334_DATA", os.path.expanduser("~/Source/voynich-log/dl/ivtff"))
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
TARGETS = {("ZL", "A"): 0.777, ("ZL", "B"): 0.807, ("IT", "A"): 0.770, ("IT", "B"): 0.808}
SYMBOL = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")
WINDOW, DRAWS, SEED, T402_SEED = 150, 200, 1334, 402
# the plan's first readings, and the conventions of the reviewed code
FIRST = dict(paragraph=False, other_tag_breaks=True, apostrophe_removed=True, lowercased=True,
             rosettes=True, last_start=True, benches=True)
CODE = dict(paragraph=True, other_tag_breaks=False, apostrophe_removed=False, lowercased=False,
            rosettes=False, last_start=False, benches=True)


def words(path, rule):
    out = {"A": [], "B": []}
    langs = {}
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            line = line.rstrip("\n")
            header = re.match(r"<([^.>,]+)>\s*(<!.*>)?\s*$", line)
            if header:
                found = re.search(r"\$L=(\w)", header.group(2) or "")
                langs[header.group(1)] = found.group(1) if found else None
                continue
            locus = re.match(r"<([^.>]+)\.[^,>]*,([^>]*)>\s*(.*)$", line)
            if not locus:
                continue
            page, kind, text = locus.groups()
            lang = langs.get(page)
            if lang not in out:
                continue
            if rule["paragraph"] and not re.fullmatch(r"[@+*=~&]?P\w?", kind):
                continue
            if not rule["rosettes"] and not re.fullmatch(r"f\d+[rv]\d?", page):
                continue
            text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text).replace("<->", ".")
            text = re.sub(r"<![^>]*>|<%>|<\$>", "", text)
            text = re.sub(r"<[^>]*>", "." if rule["other_tag_breaks"] else "", text)
            text = re.sub(r"[{}']" if rule["apostrophe_removed"] else r"[{}]", "", text)
            for word in re.split(r"[.,\s]+", text):
                if rule["lowercased"]:
                    word = word.lower()
                if re.fullmatch("[a-z]+", word):
                    symbols = SYMBOL.findall(word) if rule["benches"] else list(word)
                    if len(symbols) >= 2:
                        out[lang].append(symbols)
    return out


def lock(window):
    final = Counter(w[-1] for w in window)
    every = Counter(s for w in window for s in w)
    return sum(n * final[s] / every[s] for s, n in final.items()) / len(window)


def drawn(stream, rule, rng):
    top = len(stream) - WINDOW + (1 if rule["last_start"] else 0)
    values = [lock(stream[i:i + WINDOW]) for i in (rng.randrange(top) for _ in range(DRAWS))]
    return statistics.fmean(values), statistics.stdev(values) / DRAWS ** 0.5


def exact(stream):
    return statistics.fmean(lock(stream[i:i + WINDOW]) for i in range(len(stream) - WINDOW + 1))


def streams(rule):
    return {(tr, lang): s for tr, name in FILES.items()
            for lang, s in words(os.path.join(DATA, name), rule).items()}


def write(path, header, rows):
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def checks(rule):
    data = streams(rule)
    got = {}
    for key, stream in data.items():
        mean, se = drawn(stream, rule, random.Random(SEED))
        got[key] = mean, se, exact(stream)
        print(*key, "words", len(stream), "mean %.5f se %.5f exact %.5f" % got[key])
    rows = []

    def row(name, target, mean, se, extra=True):
        tol = 4 * 2 ** 0.5 * se + 0.0005
        diff = abs(mean - target)
        rows.append([name, "%.3f" % target, "%.5f" % mean, "%.5f" % tol, "yes",
                     "pass" if diff <= tol and extra else "FAIL",
                     "%.5f" % (3 * se), "pass" if diff <= 3 * se and extra else "FAIL"])

    for key, target in TARGETS.items():
        row("end_lock %s %s" % key, target, *got[key][:2])
    a, b = got["ZL", "A"], got["ZL", "B"]
    row("V = lower of ZL A, ZL B", 0.777, *min(a, b)[:2], extra=a[0] <= b[0])
    for key, target in TARGETS.items():
        rows.append(["exact_mean %s %s" % key, "%.3f" % target, "%.5f" % got[key][2], "", "no", "", "", ""])
    return data, got, rows


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "results", "t1334")
    head = ["name", "T402", "recount", "tolerance", "deciding", "pass", "tolerance_3se", "pass_3se"]
    print("first readings")
    write(os.path.join(out, "first_pass_checks.csv"), head, checks(FIRST)[2])
    print("reviewed code conventions")
    data, got, rows = checks(CODE)
    rng = random.Random(T402_SEED)
    for key, target in TARGETS.items():
        mean = drawn(data[key], CODE, rng)[0]
        rows.append(["seed_402_replay %s %s" % key, "%.3f" % target, "%.5f" % mean, "0.0005", "no",
                     "pass" if abs(mean - target) <= 0.0005 else "FAIL", "", ""])
    write(os.path.join(out, "checks.csv"), head, rows)

    steps = [
        ("text types", "paragraph", "paragraph (P) loci only", "every locus type"),
        ("non-gap tags such as <~>", "other_tag_breaks", "removed, halves joined", "word break"),
        ("apostrophe", "apostrophe_removed", "word holding it dropped", "apostrophe removed"),
        ("capital letters", "lowercased", "word holding one dropped", "lowercased"),
        ("page names", "rosettes", "f<number><r|v> pages only (no fRos)", "every page with $L"),
        ("last window start", "last_start", "never drawn: randrange(n-150)", "drawn: 0 to n-150"),
        ("symbol unit", "benches", "cth ckh cph cfh ch sh are one symbol", "every EVA letter"),
    ]
    out_rows = []
    for step, flag, code, other in steps:
        changed = dict(CODE, **{flag: not CODE[flag]})
        alt = data if flag == "last_start" else streams(changed)
        cells = []
        for key in TARGETS:
            if flag == "last_start":
                base = statistics.fmean(lock(alt[key][i:i + WINDOW]) for i in range(len(alt[key]) - WINDOW))
                cells.append("%+.5f" % (got[key][2] - base))
            else:
                cells.append("%+.5f" % (exact(alt[key]) - got[key][2]))
        out_rows.append([step, code, other, *cells])
    write(os.path.join(out, "unstated.csv"),
          ["step", "reviewed_code", "other_reading", *("effect_%s_%s" % k for k in TARGETS)], out_rows)


main()
