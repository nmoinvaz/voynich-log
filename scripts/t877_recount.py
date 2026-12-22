"""T877: recount of T865. Plan: results/t877/plan.md.
Usage: t877_recount.py DL OUT recount|check
recount never reads a stored T865 value; check compares its CSVs with them."""
import csv, itertools, random, re, sys, xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import numpy as np

STORED = Path(__file__).resolve().parent.parent / "results/t865"
SHUFFLES, MEDSHUFFLES, PDRAWS, PAIRDRAWS = 20000, 2000, 10000, 2000
TOL, MEDIAN = .0005, -.1555
SIZES = {"A": 11200, "B": 23000}
FRACS = (.05, .25, .45, .65, .85)
PAGE = 400
PICK = ("English", "Finnish", "German", "Latin")
LANGS = sorted(("Afrikaans", "Albanian", "Bulgarian", "Croatian", "Czech", "Dutch", "English", "Finnish", "French",
                "German", "Hungarian", "Italian", "Latin", "Lithuanian", "Polish", "Portuguese", "Romanian",
                "Spanish", "Swedish"))


def rng_for(label): return np.random.default_rng(random.Random(f"877:{label}").getrandbits(64))


def read_cells(path):
    """{language: (pages, stats)}; a page is a list of lines, a line a list of tokens."""
    lang, pages = {}, {"A": {}, "B": {}}
    stats = {"gap_marks": 0, "dropped": 0}
    for raw in path.read_text(encoding="utf-8").splitlines():
        head = re.match(r"<([^.,>]+)>\s*<!(.*)>", raw)
        if head:
            found = re.search(r"\$L=(\w)", head[2])
            lang[head[1]] = found[1] if found else None
            continue
        locus = re.match(r"<([^.,>]+)\.[^,>]+,[^A-Za-z]*([A-Za-z]\w*)>(.*)", raw)
        if not locus or locus[2][0] != "P" or lang.get(locus[1]) not in pages:
            continue
        text, gaps = re.subn(r"<->|<~>", ".", locus[3])
        text = re.sub(r"\[([^]:]*)(?::[^]]*)?\]", r"\1", text)
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1", text)
        parts = [p for p in re.split(r"[.,\s]+", text) if p]
        words = [p for p in parts if re.fullmatch("[a-z]+", p)]
        stats["gap_marks"] += gaps
        stats["dropped"] += len(parts) - len(words)
        pages[lang[locus[1]]].setdefault(locus[1], []).append(words)
    return {k: list(v.values()) for k, v in pages.items()}, stats


def midrank(values):
    _, inverse, count = np.unique(values, return_inverse=True, return_counts=True)
    return (np.cumsum(count) - (count - 1) / 2)[inverse]


class Cell:
    def __init__(self, pages):
        words = [w for page in pages for line in page for w in line]
        count = Counter(words)
        z = midrank(np.array([count[w] for w in words]))
        self.z = z - z.mean()
        self.tokens, self.types, self.pages = len(words), len(count), len(pages)
        self.lines = sum(len(page) for page in pages)
        self.spans, left, start = [], [], 0
        for page in pages:
            pos, mine = start, []
            for line in page:
                mine += range(pos, pos + len(line) - 1)
                pos += len(line)
            self.spans.append((start, pos, len(mine)))
            left += mine
            start = pos
        self.left = np.array(left)
        self.pairs = len(left)
        self.norm = self.pairs * float(np.mean(self.z ** 2))

    def rho(self, z): return (z[..., self.left] * z[..., self.left + 1]).sum(-1) / self.norm

    def exact_mean(self):
        total = 0.0
        for start, end, pairs in self.spans:
            page = self.z[start:end]
            if pairs:
                total += pairs * (page.sum() ** 2 - (page ** 2).sum()) / (len(page) * (len(page) - 1))
        return total / self.norm

    def shuffles(self, label, draws, batch=250):
        rng = rng_for(label)
        for i in range(0, draws, batch):
            block = np.tile(self.z, (min(batch, draws - i), 1))
            for start, end, _ in self.spans:
                rng.permuted(block[:, start:end], axis=1, out=block[:, start:end])
            yield block

    def null(self, label, draws): return np.concatenate([self.rho(b) for b in self.shuffles(label, draws)])

    def pair_spearman(self, label, draws):
        """Ordinary Spearman over the pairs, minus its shuffle mean."""
        values, codes = np.unique(self.z, return_inverse=True)

        def rho(c):
            sides = []
            for side in (c[self.left], c[self.left + 1]):
                count = np.bincount(side, minlength=len(values))
                rank = np.cumsum(count) - (count - 1) / 2
                sides.append(rank[side] - (self.pairs + 1) / 2)
            a, b = sides
            return float(a @ b / np.sqrt((a @ a) * (b @ b)))

        null = [rho(np.searchsorted(values, row)) for block in self.shuffles(label, draws) for row in block]
        return rho(codes) - float(np.mean(null))


def bible(dl, lang):
    """Words of a Bible as (verse index, word)."""
    root = ET.parse(dl / f"bible-corpus/bibles/{lang}.xml").getroot()
    out, verse = [], 0
    for el in root.iter():
        if el.tag.rsplit("}", 1)[-1] != "seg" or not el.get("id", "").startswith("b."):
            continue
        text = "".join(el.itertext()).lower()
        for alpha, run in itertools.groupby(text, str.isalpha):
            if alpha:
                word = "".join(run)
                out.append((verse, word.replace("j", "i").replace("v", "u") if lang == "Latin" else word))
        verse += 1
    return out


def pseudo_pages(stretch):
    pages = []
    for i in range(0, len(stretch), PAGE):
        pages.append([[w for _, w in line] for _, line in itertools.groupby(stretch[i:i + PAGE], key=lambda t: t[0])])
    return pages


def write(path, header, rows):
    with open(path, "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)


def recount(dl, out):
    rows = []
    for reading in ("IT2a", "ZL3b"):
        pages, stats = read_cells(dl / f"ivtff/{reading}-n.txt")
        for language in ("A", "B"):
            name, cell = f"{reading}-{language}", Cell(pages[language])
            rho, exact = float(cell.rho(cell.z)), cell.exact_mean()
            null = cell.null(f"cell:{name}", SHUFFLES)
            head = null[:PDRAWS]
            rows.append([name, cell.tokens, cell.pairs, cell.pages, cell.lines, cell.types, stats["gap_marks"], stats["dropped"],
                         f"{rho:.6f}", f"{null.mean():.6f}", f"{exact:.6f}", f"{rho - null.mean():.6f}",
                         f"{null.std():.6f}", f"{(1 + np.sum(head >= rho)) / (PDRAWS + 1):.5f}",
                         f"{(1 + np.sum(head <= rho)) / (PDRAWS + 1):.5f}",
                         f"{cell.pair_spearman(f'pair:{name}', PAIRDRAWS):.6f}"])
            print(*rows[-1], flush=True)
    write(out / "cells.csv", ["cell", "tokens", "pairs", "pages", "lines", "types", "gap_marks", "dropped", "rho",
                              "null_mean", "null_mean_exact", "delta", "null_sd", "p_pos", "p_neg", "delta_pair_spearman"], rows)
    picked, median = [], []
    for lang in LANGS:
        words = bible(dl, lang)
        for size, n in SIZES.items():
            for i, frac in enumerate(FRACS):
                start = int(frac * len(words))
                stretch = words[start:start + n]
                assert len(stretch) == n, (lang, size, i)
                cell, label = Cell(pseudo_pages(stretch)), f"{lang}:{size}:{i}"
                rho = float(cell.rho(cell.z))
                median.append([lang, size, i, f"{rho - cell.null(f'median:{label}', MEDSHUFFLES).mean():.6f}"])
                if size == "A" and lang in PICK:
                    null = cell.null(f"bible:{label}", SHUFFLES)
                    picked.append([lang, size, i, cell.pairs, f"{rho - null.mean():.6f}", f"{rho - cell.exact_mean():.6f}"])
                    print(*picked[-1], flush=True)
        print("done", lang, flush=True)
    write(out / "bible20.csv", ["lang", "size", "stretch", "pairs", "delta", "delta_exact"], picked)
    write(out / "bible190.csv", ["lang", "size", "stretch", "delta"], median)


def stored(name, *key):
    """{key: (line number, row)}"""
    with open(STORED / name, newline="") as f:
        return {tuple(r[k] for k in key): (i, r) for i, r in enumerate(csv.DictReader(f), 2)}


def check(out):
    rows = []

    def add(name, case, theirs, mine, bar, ok, where):
        rows.append([name, case, theirs, mine, bar, "pass" if ok else "FAIL", where])

    def read(name):
        with open(out / name, newline="") as f:
            return list(csv.DictReader(f))

    scores = stored("scores.csv", "cell")
    for r in read("cells.csv"):
        line, theirs = scores[(r["cell"],)]
        where = f"results/t865/scores.csv:{line}"
        for key in ("tokens", "pairs"):
            add(key, r["cell"], theirs[key], r[key], "equal", theirs[key] == r[key], where)
        add("delta", r["cell"], theirs["delta"], r["delta"], f"<= {TOL}", abs(float(theirs["delta"]) - float(r["delta"])) <= TOL, where)
    stretches = stored("controls_stretches.csv", "lang", "size", "stretch")
    for r in read("bible20.csv"):
        line, theirs = stretches[(r["lang"], r["size"], r["stretch"])]
        add("bible-delta", f"{r['lang']}:{r['size']}:{r['stretch']}", theirs["delta"], r["delta"], f"<= {TOL}",
            abs(float(theirs["delta"]) - float(r["delta"])) <= TOL, f"results/t865/controls_stretches.csv:{line}")
    median = float(np.median([float(r["delta"]) for r in read("bible190.csv")]))
    add("bible-median", "190 stretches", f"{MEDIAN}", f"{median:.6f}", f"<= {TOL}", abs(median - MEDIAN) <= TOL,
        "results/t865/README.md:3")
    for r in read("code_review.csv"):
        rows.append([r["check"], r["case"], "", r["finding"], r["bar"], r["result"], r["where"]])
    write(out / "checks.csv", ["check", "case", "stored", "recomputed", "bar", "result", "where"], rows)
    bad = [r for r in rows if r[5] == "FAIL"]
    ran = sum(r[5] in ("pass", "FAIL") for r in rows)
    print(f"{ran - len(bad)} of {ran} pass")
    for r in bad:
        print(*r)


if __name__ == "__main__":
    dl, out, step = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    out.mkdir(parents=True, exist_ok=True)
    if step == "recount":
        recount(dl, out)
    else:
        check(out)
