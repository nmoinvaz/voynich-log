import argparse
import math
import random
import re
import statistics
import xml.etree.ElementTree as ET
from collections import Counter

DRAWS = 200


def clean_words(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<%>", "").replace("<$>", "").replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    return [w for w in re.split(r"[.,\s]+", text) if w and "?" not in w]


def voynich(path):
    pages = []
    with open(path, encoding="latin-1") as handle:
        for line in handle:
            if line.startswith("#"):
                continue
            head = re.match(r"<(f\w+)>\s*<!(.*)>", line)
            if head:
                meta = dict(re.findall(r"\$(\w)=(\w)", head.group(2)))
                pages.append({"meta": meta, "paras": []})
                current = None
                continue
            locus = re.match(r"<f\w+\.\w+,.(\w)\w*>\s*(.*)", line)
            if not locus or locus.group(1) != "P":
                continue
            text = locus.group(2)
            if "<%>" in text or current is None:
                current = []
                pages[-1]["paras"].append(current)
            current.extend(clean_words(text))
            if "<$>" in text:
                current = None
    return pages


def chunk_pages(words, stratum):
    pages = []
    for start in range(0, len(words) - 199, 200):
        paras = [words[start + 40 * k:start + 40 * (k + 1)] for k in range(5)]
        pages.append({"stratum": stratum, "paras": paras})
    return pages


def latin(path):
    pages = []
    for book in ET.parse(path).getroot().iter("div"):
        if book.get("type") != "book":
            continue
        words = []
        for seg in book.iter("seg"):
            words += re.findall(r"[^\W\d_]+", (seg.text or "").lower())
        pages += chunk_pages(words, book.get("id"))
    return pages


def timm(path):
    words = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if not line.startswith("#"):
                words += line.split()
    return chunk_pages(words, "one")


def jsd(a, b):
    ca, cb = Counter(a), Counter(b)
    na, nb = len(a), len(b)
    total = 0.0
    for word in dict.fromkeys([*ca, *cb]):
        p, q = ca[word] / na, cb[word] / nb
        m = (p + q) / 2
        if p:
            total += p * math.log2(p / m) / 2
        if q:
            total += q * math.log2(q / m) / 2
    return total


def measure(pages, keep, seed):
    last = {i: p["paras"][-1] for i, p in enumerate(pages)
            if keep(p) and p["paras"] and len(p["paras"][-1]) >= 20}
    first = {i: p["paras"][0] for i, p in enumerate(pages)
             if keep(p) and p["paras"] and len(p["paras"][0]) >= 20}
    turns = [i for i in last if i + 1 in first]
    pool_x, pool_y = {}, {}
    for i in last:
        pool_x.setdefault(pages[i]["stratum"], []).append(i)
    for i in first:
        pool_y.setdefault(pages[i]["stratum"], []).append(i)
    observed = statistics.fmean(jsd(last[i], first[i + 1]) for i in turns)
    rng = random.Random(seed)
    cache = {}
    means = []
    for _ in range(DRAWS):
        values = []
        for i in turns:
            xs = pool_x[pages[i]["stratum"]]
            ys = pool_y[pages[i + 1]["stratum"]]
            if all(abs(x - y) <= 1 for x in xs for y in ys):
                continue
            while True:
                x, y = rng.choice(xs), rng.choice(ys)
                if abs(x - y) > 1:
                    break
            if (x, y) not in cache:
                cache[x, y] = jsd(last[x], first[y])
            values.append(cache[x, y])
        means.append(statistics.fmean(values))
    hits = sum(m <= observed for m in means)
    return (len(turns), observed, statistics.fmean(means), statistics.stdev(means),
            (1 + hits) / (DRAWS + 1))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("ivtff")
    parser.add_argument("latin")
    parser.add_argument("timm")
    parser.add_argument("--seed", type=int, default=1521)
    args = parser.parse_args()

    vpages = voynich(args.ivtff)
    for page in vpages:
        page["stratum"] = (page["meta"].get("I"), page["meta"].get("H"))
    texts = [
        ("latin", latin(args.latin), lambda p: True),
        ("timm", timm(args.timm), lambda p: True),
        ("voynich_a", vpages, lambda p: p["meta"].get("L") == "A"),
        ("voynich_b", vpages, lambda p: p["meta"].get("L") == "B"),
    ]
    print("text,turns,observed,null_mean,null_sd,p")
    for name, pages, keep in texts:
        turns, observed, mean, sd, p = measure(pages, keep, args.seed)
        print(f"{name},{turns},{observed:.6f},{mean:.6f},{sd:.6f},{p:.6f}")


if __name__ == "__main__":
    main()
