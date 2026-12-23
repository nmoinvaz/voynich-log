"""Recount of T188: word-pair MI excess across line breaks against within lines."""
import argparse
import csv
import hashlib
import json
import math
import random
import re
import statistics
import time
from collections import Counter
from pathlib import Path

DRAWS = 20
INFO_DRAWS = 1000


def words_of(text):
    text = re.sub(r"<![^>]*>|<%>|<\$>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    text = re.sub(r"@(\d+);", r"@\1", text)
    return [w for w in re.split(r"[.,\s]+", text) if w]


def voynich(path):
    """Paragraphs per language: lists of (page, [line words])."""
    out = {"A": [], "B": [], "both": []}
    page = lang = None
    para = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        if raw.startswith("#"):
            continue
        head = re.match(r"<(f\w+)>\s*<!(.*)>", raw)
        if head:
            page = head[1]
            found = re.search(r"\$L=(\w)", head[2])
            lang = found[1] if found else None
            para = None
            continue
        locus = re.match(r"<(f\w+)\.\w+,.(\w\w)>\s+(.*)", raw)
        if not locus or lang not in out or not locus[2].startswith("P"):
            continue
        body = locus[3]
        if para is None or "<%>" in body:
            para = (page, [])
            out[lang].append(para)
            out["both"].append(para)
        para[1].append(words_of(body))
        if "<$>" in body:
            para = None
    return out


def latin(path, shapes, total):
    text = path.read_text(encoding="utf-8")
    words = []
    for seg in re.findall(r"<seg[^>]*>(.*?)</seg>", text, re.S):
        words += re.findall(r"[^\W\d_]+", seg.lower())
    words = words[:total]
    paras, at, i = [], 0, 0
    while at < len(words):
        lines = []
        for width in shapes[i % len(shapes)]:
            if at >= len(words):
                break
            lines.append(words[at:at + width])
            at += width
        paras.append((None, lines))
        i += 1
    return paras


def pairs(paras, by_page=False):
    within, across = [], []
    last_page, prev = None, None
    for page, lines in paras:
        if not by_page or page != last_page:
            prev = None
        last_page = page
        for line in lines:
            within += [(a, b) for a, b in zip(line, line[1:]) if "?" not in a + b]
            if prev and line and "?" not in prev + line[0]:
                across.append((prev, line[0]))
            prev = line[-1] if line else None
    return within, across


def entropy(items):
    counts = Counter(items)
    n = len(items)
    return math.log2(n) - sum(c * math.log2(c) for c in counts.values()) / n


def excess(sample, rng):
    """MI minus shuffled MI; the marginal entropies cancel."""
    second = [b for _, b in sample]
    rng.shuffle(second)
    return entropy([(a, s) for (a, _), s in zip(sample, second)]) - entropy(sample)


def measure(within, across, seed, draws):
    rng = random.Random(seed)
    n = len(across)
    ea = [excess(across, rng) for _ in range(draws)]
    ew = [excess(rng.sample(within, n), rng) for _ in range(draws)]
    a, w = statistics.fmean(ea), statistics.fmean(ew)
    sa, sw = (statistics.stdev(x) / math.sqrt(draws) for x in (ea, ew))
    ratio = a / w
    sr = math.sqrt(sa ** 2 / w ** 2 + a ** 2 * sw ** 2 / w ** 4)
    return {"pairs_across": n, "pairs_within": len(within), "excess_across": a,
            "se_across": sa, "excess_within": w, "se_within": sw, "ratio": ratio,
            "se_ratio": sr}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dl", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--probe", action="store_true")
    args = ap.parse_args()
    zl, bible = args.dl / "ivtff/ZL3b-n.txt", args.dl / "bible/Latin.xml"
    sha = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (zl, bible)}
    v = voynich(zl)
    shapes = [[len(line) for line in lines] for _, lines in v["both"]]
    total = sum(map(sum, shapes))
    texts = {"Latin": latin(bible, shapes, total), "A": v["A"], "B": v["B"]}

    if args.probe:
        start = time.perf_counter()
        within, across = pairs(texts["A"])
        print(len(within), len(across), measure(within, across, "probe", 2))
        print(f"{time.perf_counter() - start:.2f} s")
        return

    variants = {"Voynich A, across by page": pairs(v["A"], by_page=True),
                "Voynich B, across by page": pairs(v["B"], by_page=True),
                "Latin, N = 60000": pairs(latin(bible, shapes, 60000))}
    result = {"sha256": sha, "paragraph_words": total, "primary": {}, "info_draws": {},
              "variants": {}}
    for name, paras in texts.items():
        within, across = pairs(paras)
        result["primary"][name] = measure(within, across, f"t1381-{name}", DRAWS)
        result["info_draws"][name] = measure(within, across, f"t1381-{name}-info", INFO_DRAWS)
    for name, (within, across) in variants.items():
        result["variants"][name] = measure(within, across, f"t1381-{name}", DRAWS)

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "blind.json").write_text(json.dumps(result, indent=1) + "\n")
    keys = list(result["primary"]["A"])
    with (args.out / "blind.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["kind", "text", "draws", *keys])
        for kind, draws in (("primary", DRAWS), ("info_draws", INFO_DRAWS), ("variants", DRAWS)):
            for name, row in result[kind].items():
                w.writerow([kind, name, draws,
                            *(row[k] if k.startswith("pairs") else f"{row[k]:.6f}" for k in keys)])
    print((args.out / "blind.csv").read_text())


if __name__ == "__main__":
    main()
