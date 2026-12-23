import csv
import os
import random
import re
import statistics
import sys
import unicodedata
from collections import Counter
from operator import eq

ZL = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")
MACER = os.path.expanduser(
    "~/Source/voynich-research/research/2026-11-18-opcheor-paralleles/latin/vers.tsv")
FOLDS = ("F1", "F2", "F3", "F4")
FIELDS = ("pairs", "mirror", "distance", "position", "diff", "pct1")
RERUNS = 200
RESAMPLES = 1000
RATE = 0.15


def voynich(keep_braced):
    pages, lines = [], None
    with open(ZL, encoding="ascii", errors="replace") as handle:
        for raw in handle:
            if raw.startswith("#"):
                continue
            if re.match(r"<f[0-9a-zA-Z]+>", raw):
                lines = []
                pages.append(lines)
                continue
            found = re.match(r"<f[^.>]+\.[^,>]+,.([A-Za-z])[^>]*>\s*(.*)", raw.rstrip("\n"))
            if not found or found.group(1) != "P":
                continue
            text = re.sub(r"<!.*?>", "", found.group(2)).replace("<->", ".")
            text = re.sub(r"<[^>]*>", "", text)
            text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
            if keep_braced:
                text = text.replace("{", "").replace("}", "")
            else:
                text = re.sub(r"\{[^}]*\}", "", text)
            words = []
            for chunk in re.split(r"[.,]", text):
                glyphs = re.findall(r"@\d+;|[A-Za-z]", chunk)
                if glyphs:
                    words.append(tuple(glyphs))
            if words:
                lines.append(words)
    return [page for page in pages if page]


def macer():
    pages = {}
    with open(MACER, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
            text = row["texte_edite"].lower().replace("æ", "ae").replace("œ", "oe")
            text = "".join(c for c in unicodedata.normalize("NFKD", text)
                           if not unicodedata.combining(c))
            words = [tuple(w) for w in re.findall(r"[a-z]+", text)]
            if words:
                pages.setdefault(row["notice"], []).append(words)
    return list(pages.values())


def units(pages, fold):
    out = []
    for p, page in enumerate(pages):
        if fold == "F1":
            out.extend((p, word) for line in page for word in line)
        elif fold == "F2":
            out.extend((p, tuple(line)) for line in page)
        elif fold == "F3":
            out.extend((p, tuple(g for word in line for g in word)) for line in page)
        else:
            out.append((p, tuple(frozenset(line) for line in page)))
    return out


def jaccard(a, b):
    both = len(a & b)
    return both / (len(a) + len(b) - both)


def plant(items, rng):
    out = []
    for p, unit in items:
        seq = list(unit)
        n = len(seq)
        for i in range(n // 2):
            if rng.random() < RATE:
                seq[n - 1 - i] = seq[i]
        out.append((p, tuple(seq)))
    return out


def distance_null(items, sim):
    wanted = {len(u) - 1 - 2 * i for _, u in items for i in range(len(u) // 2)}
    out = {}
    for d in sorted(wanted):
        hits, count = 0, 0
        for _, u in items:
            n = len(u)
            if n <= d:
                continue
            hits += sum(map(sim, u, u[d:]))
            count += n - d
            if (n - 1 - d) % 2 == 0:
                i = (n - 1 - d) // 2
                hits -= sim(u[i], u[i + d])
                count -= 1
        if count:
            out[d] = hits / count
    return out


def position_null(items, sim):
    by_length = {}
    for _, u in items:
        by_length.setdefault(len(u), []).append(u)
    out = {}
    for n, group in by_length.items():
        size = len(group)
        if size < 2:
            continue
        for i in range(n // 2):
            j = n - 1 - i
            if sim is eq:
                left = Counter(u[i] for u in group)
                right = Counter(u[j] for u in group)
                total = sum(c * right[s] for s, c in left.items())
            else:
                total = sum(sim(a[i], b[j]) for a in group for b in group)
            total -= sum(sim(u[i], u[j]) for u in group)
            out[n, i] = total / (size * (size - 1))
    return out


def tally(items, pages, sim):
    """Per-page sums: hits, pairs, distance-null sum and count, position-null sum and count."""
    dist = distance_null(items, sim)
    pos = position_null(items, sim)
    sums = [[0] * pages for _ in range(6)]
    for p, u in items:
        n = len(u)
        for i in range(n // 2):
            d = n - 1 - 2 * i
            sums[0][p] += sim(u[i], u[n - 1 - i])
            sums[1][p] += 1
            if d in dist:
                sums[2][p] += dist[d]
                sums[3][p] += 1
            if (n, i) in pos:
                sums[4][p] += pos[n, i]
                sums[5][p] += 1
    used = [p for p in range(pages) if sums[1][p]]
    return [[column[p] for p in used] for column in sums]


def difference(totals):
    hits, pairs, dsum, dcount, psum, pcount = totals
    return hits / pairs - max(dsum / dcount, psum / pcount)


def percentile(sums, rng, resamples):
    size = len(sums[0])
    everyone = range(size)
    getters = [column.__getitem__ for column in sums]
    values = []
    for _ in range(resamples):
        picked = rng.choices(everyone, k=size)
        values.append(difference([sum(map(get, picked)) for get in getters]))
    values.sort()
    return values[resamples // 100]


def measure(sums, rng):
    hits, pairs, dsum, dcount, psum, pcount = (sum(column) for column in sums)
    return {"pairs": pairs, "mirror": hits / pairs, "distance": dsum / dcount,
            "position": psum / pcount, "diff": hits / pairs - max(dsum / dcount, psum / pcount),
            "pct1": percentile(sums, rng, RESAMPLES)}


def run(text, pages, fold, planted):
    """Each value's mean and standard deviation over the reruns."""
    sim = jaccard if fold == "F4" else eq
    items = units(pages, fold)
    fixed = None if planted else tally(items, len(pages), sim)
    runs = []
    for k in range(RERUNS):
        rng = random.Random(f"t1440 {text} {fold} {k}")
        sums = tally(plant(items, rng), len(pages), sim) if planted else fixed
        runs.append(measure(sums, rng))
    return {f: (statistics.fmean(r[f] for r in runs), statistics.stdev(r[f] for r in runs))
            for f in FIELDS}


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    latin = macer()
    texts = (("voynich", voynich(True), False), ("voynich_braces_deleted", voynich(False), False),
             ("latin", latin, False), ("planted", latin, True))
    with open(os.path.join(out, "values.csv"), "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["text", "fold", "field", "mean", "sd"])
        for name, pages, planted in texts:
            words = sum(len(line) for page in pages for line in page)
            print(name, "pages", len(pages), "lines", sum(map(len, pages)), "words", words,
                  flush=True)
            for fold in FOLDS:
                result = run(name, pages, fold, planted)
                for field, (mean, sd) in result.items():
                    writer.writerow([name, fold, field, f"{mean:.6f}", f"{sd:.6f}"])
                handle.flush()
                print(" ", fold, " ".join(f"{f}={result[f][0]:.4f}" for f in FIELDS), flush=True)


if __name__ == "__main__":
    main()
