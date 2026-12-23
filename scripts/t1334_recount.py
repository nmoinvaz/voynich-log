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
WINDOW, DRAWS, SEED = 150, 200, 1334


def words(path):
    out = {"A": [], "B": []}
    lang = None
    with open(path, encoding="latin-1") as handle:
        for line in handle:
            line = line.rstrip("\n")
            header = re.match(r"<([^.>,]+)>\s*(<!.*>)?\s*$", line)
            if header:
                found = re.search(r"\$L=(\w)", header.group(2) or "")
                lang = found.group(1) if found else None
                continue
            locus = re.match(r"<[^>]*\.[^>]*>\s*(.*)$", line)
            if not locus or lang not in out:
                continue
            text = re.sub(r"<![^>]*>|<%>|<\$>", "", locus.group(1))
            text = re.sub(r"<[^>]*>", ".", text)
            text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
            text = re.sub(r"[{}']", "", text)
            for word in re.split(r"[.,\s]+", text):
                word = word.lower()
                if re.fullmatch("[a-z]+", word):
                    symbols = SYMBOL.findall(word)
                    if len(symbols) >= 2:
                        out[lang].append(symbols)
    return out


def lock(window):
    final = Counter(w[-1] for w in window)
    every = Counter(s for w in window for s in w)
    return sum(n * final[s] / every[s] for s, n in final.items()) / len(window)


def measure(stream):
    rng = random.Random(SEED)
    top = len(stream) - WINDOW
    values = [lock(stream[i:i + WINDOW]) for i in (rng.randint(0, top) for _ in range(DRAWS))]
    exact = statistics.fmean(lock(stream[i:i + WINDOW]) for i in range(top + 1))
    return statistics.fmean(values), statistics.stdev(values) / DRAWS ** 0.5, exact


def main():
    rows, got = [], {}
    for tr, name in FILES.items():
        for lang, stream in words(os.path.join(DATA, name)).items():
            mean, se, exact = measure(stream)
            got[tr, lang] = mean, se, exact
            print(tr, lang, "words", len(stream), "mean %.5f se %.5f exact %.5f" % (mean, se, exact))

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

    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "results", "t1334", "checks.csv")
    with open(out, "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["name", "T402", "recount", "tolerance", "deciding", "pass", "tolerance_3se", "pass_3se"])
        writer.writerows(rows)


main()
