"""T1526: recount of T496 (hands inside Currier B), following results/t1526/plan.md."""

import argparse
import hashlib
import json
import math
import random
import re
import statistics
from collections import Counter
from pathlib import Path

SHA = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
STRENGTHS = (0.0, 0.01, 0.02, 0.05, 0.10, 0.20)
DRAWS = 20
RELABELINGS = 20000
BENCHED = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")
LETTERS = re.compile("[a-z]")


def read_pages(path, keep_braces, split_tilde=True):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA:
        raise SystemExit("unexpected transcription file")
    pages = {}
    for line in data.decode("latin-1").splitlines():
        header = re.match(r"<(f\w+)>\s+<!(.*)>", line)
        if header:
            fields = dict(re.findall(r"\$(\w)=(\S+)", header.group(2)))
            pages[header.group(1)] = {"fields": fields, "words": []}
            continue
        locus = re.match(r"<(f\w+)\.\w+,[^>]*?(\w)\w>\s+(.*)", line)
        if not locus or locus.group(2) != "P":
            continue
        text = locus.group(3).replace("<->", ".")
        if split_tilde:
            text = text.replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"\{([^}]*)\}", r"\1" if keep_braces else "", text)
        pages[locus.group(1)]["words"] += [w for w in re.split(r"[.,\s]+", text)
                                           if re.fullmatch("[a-z]+", w)]
    return pages


def page_table(pages):
    table = Counter()
    for page in pages.values():
        fields = page["fields"]
        if fields.get("L") == "B" and page["words"]:
            table[fields.get("I"), fields.get("H"), fields.get("Q")] += 1
    return {"/".join(key): table[key] for key in sorted(table)}


def design(pages):
    names, hands, quires, words = [], [], [], []
    for name, page in pages.items():
        fields = page["fields"]
        if (fields.get("L") == "B" and fields.get("I") == "H"
                and fields.get("H") in ("2", "3", "5") and page["words"]):
            names.append(name)
            hands.append(fields["H"])
            quires.append(fields["Q"])
            words.append(page["words"])
    return names, hands, quires, words


def features(glyph_words):
    total = sum(len(w) for w in glyph_words)
    rate_o = sum(w.count("o") for w in glyph_words) / total
    rate_a = sum(w.count("a") for w in glyph_words) / total
    bigrams = Counter()
    for word in glyph_words:
        padded = ["^", *word, "$"]
        bigrams.update(zip(padded, padded[1:]))
    n = sum(bigrams.values())
    return rate_o, rate_a, {key: count / n for key, count in bigrams.items()}


def jsd(p, q):
    total = 0.0
    for key, x in p.items():
        y = q.get(key, 0.0)
        total += x * math.log2(2 * x / (x + y))
    for key, y in q.items():
        x = p.get(key, 0.0)
        total += y * math.log2(2 * y / (x + y))
    return total / 2


class Scorer:
    def __init__(self, rows):
        self.n = len(rows)
        self.rates = [[row[k] for row in rows] for k in (0, 1)]
        self.squares = [[v * v for v in column] for column in self.rates]
        self.sums = [sum(column) for column in self.rates]
        self.square_sums = [sum(column) for column in self.squares]
        self.dist = [[0.0] * self.n for _ in range(self.n)]
        for i in range(self.n):
            for j in range(i + 1, self.n):
                self.dist[i][j] = self.dist[j][i] = jsd(rows[i][2], rows[j][2])
        self.row_sum = [sum(row) for row in self.dist]
        self.total = sum(self.row_sum) / 2

    def stats(self, y):
        """Frequency and bigram statistics with the pages in y against all the others."""
        ny = len(y)
        nx = self.n - ny
        freq = 0.0
        for column, squares, total, square_total in zip(self.rates, self.squares,
                                                        self.sums, self.square_sums):
            sy = sum(map(column.__getitem__, y))
            qy = sum(map(squares.__getitem__, y))
            sx, qx = total - sy, square_total - qy
            vy = (qy - sy * sy / ny) / (ny - 1)
            vx = (qx - sx * sx / nx) / (nx - 1)
            freq += (sx / nx - sy / ny) ** 2 / (vx / nx + vy / ny)
        within_y = 0.0
        for k, i in enumerate(y):
            row = self.dist[i]
            for j in y[k + 1:]:
                within_y += row[j]
        between = sum(map(self.row_sum.__getitem__, y)) - 2 * within_y
        within_x = self.total - within_y - between
        bigram = between / (nx * ny) - (within_x / (nx * (nx - 1) / 2)
                                        + within_y / (ny * (ny - 1) / 2)) / 2
        return freq, bigram


def p_values(scorer, y, relabelings, null_scorer):
    observed = scorer.stats(y)
    hits = [0, 0]
    for other in relabelings:
        null = null_scorer.stats(other)
        for k in (0, 1):
            hits[k] += null[k] >= observed[k] - 1e-12
    return [(1 + h) / (len(relabelings) + 1) for h in hits]


def plant(glyph_words, share, rng):
    return [["a" if g == "o" and rng.random() < share else g for g in word]
            for word in glyph_words]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ivtff")
    parser.add_argument("--braces", choices=("keep", "delete"), default="keep")
    parser.add_argument("--glyphs", choices=("benched", "letters"), default="benched")
    parser.add_argument("--reviewed", nargs="*", choices=("tilde", "null", "seeds"),
                        help="take T496's choice for these steps, or for all three if none is named")
    parser.add_argument("--draws", type=int, default=DRAWS)
    parser.add_argument("--strengths", type=float, nargs="+", default=STRENGTHS)
    args = parser.parse_args()
    steps = set() if args.reviewed is None else set(args.reviewed or ("tilde", "null", "seeds"))

    pages = read_pages(args.ivtff, args.braces == "keep", "tilde" not in steps)
    names, hands, quires, words = design(pages)
    pattern = BENCHED if args.glyphs == "benched" else LETTERS
    glyph_pages = [[pattern.findall(w) for w in page] for page in words]
    base = [features(page) for page in glyph_pages]
    n = len(names)
    ny = sum(h != "2" for h in hands)

    out = {
        "braces": args.braces,
        "glyphs": args.glyphs,
        "page_table": page_table(pages),
        "pages": n,
        "hand_counts": dict(sorted(Counter(hands).items())),
        "hand_quire": dict(sorted(Counter(f"{h}/{q}" for h, q in zip(hands, quires)).items())),
        "spread": {
            key: {"sample": statistics.stdev(row[k] for row in base),
                  "population": statistics.pstdev(row[k] for row in base),
                  "mean": statistics.fmean(row[k] for row in base)}
            for k, key in enumerate(("o", "a"))},
        "glyph_total": sum(len(g) for page in glyph_pages for g in page),
        "word_total": sum(len(page) for page in words),
    }

    rng = random.Random("t1526 null")
    relabelings = [sorted(rng.sample(range(n), ny)) for _ in range(RELABELINGS)]
    # rows are scored in `order`; planting always walks the pages in file order
    order = sorted(range(n), key=names.__getitem__) if "seeds" in steps else list(range(n))
    groups = [sorted(random.Random(496000 + d if "seeds" in steps else f"t1526 group {d}")
                     .sample(range(n), ny))
              for d in range(args.draws)]
    base_scorer = Scorer([base[i] for i in order])
    median = statistics.median_high if steps else statistics.median
    out["control"] = []
    for share in args.strengths:
        p_freq, p_bigram = [], []
        for d, y in enumerate(groups):
            changed = random.Random(49600 + d if "seeds" in steps else f"t1526 plant {d} {share}")
            rows = list(base)
            if share:
                for i in sorted(order[k] for k in y):
                    rows[i] = features(plant(glyph_pages[i], share, changed))
            scorer = Scorer([rows[i] for i in order])
            freq, bigram = p_values(scorer, y, relabelings,
                                    base_scorer if "null" in steps else scorer)
            p_freq.append(freq)
            p_bigram.append(bigram)
        low = [min(pair) for pair in zip(p_freq, p_bigram)]
        out["control"].append({
            "f": share,
            "detected_rule": sum(p < 0.005 for p in low),
            "freq_p01": sum(p < 0.01 for p in p_freq),
            "bigram_p01": sum(p < 0.01 for p in p_bigram),
            "below_05": sum(p < 0.05 for p in low),
            "median_p_freq": median(p_freq),
            "median_p_bigram": median(p_bigram),
            "p_freq": p_freq,
            "p_bigram": p_bigram,
        })
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
