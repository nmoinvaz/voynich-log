"""T1589: recount of T408, size-matched paragraph-last lines. Steps as in results/t1589/plan.md.
Usage: t1589_recount.py DL OUT.json [quick]"""
import json
import math
import random
import re
import sys
from collections import Counter

DL, OUT = sys.argv[1], sys.argv[2]
QUICK = len(sys.argv) > 3
DRAWS = 500
SUBS = 10 if QUICK else 500
PLANTS = 2 if QUICK else 200


def words_of(text, loader):
    if loader == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    text = re.sub(r"<[-~]>", " ", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"@\d+;", "", text)
    words = (re.sub(r"[^A-Za-z]", "", w) for w in re.split(r"[.,\s]+", text))
    return [w for w in words if w]


def load(name, loader):
    """All paragraph lines in order, and the paragraphs as (language, line indices)."""
    lines, paras, cur, lang = [], [], None, None

    def close():
        nonlocal cur
        if cur and cur[1]:
            paras.append(cur)
        cur = None

    for raw in open(f"{DL}/ivtff/{name}", encoding="utf-8", errors="replace"):
        head = re.match(r"<(f[0-9]+[rv][0-9]*)>\s*(<!(.*)>)?", raw)
        if head:
            close()
            found = re.search(r"\$L=(\w)", head.group(3) or "")
            lang = found.group(1) if found else None
            continue
        locus = re.match(r"<f[^.>]+\.[^,>]+,.(\w)\w>\s+(.*)", raw.rstrip("\n"))
        if not locus or locus.group(1) != "P":
            continue
        text = locus.group(2)
        if "<%>" in text:
            close()
            cur = (lang, [])
        lines.append(words_of(text, loader))
        if cur is not None:
            cur[1].append(len(lines) - 1)
        if "<$>" in text:
            close()
    close()
    return lines, paras


def select(lines, paras, lang=None):
    out = []
    for plang, idx in paras:
        if (lang and plang != lang) or len(idx) < 3:
            continue
        inner = [lines[i][1:-1] for i in idx]
        if inner[-1]:
            out.append(inner)
    return out


class Text:
    def __init__(self, paras):
        self.paras = paras
        self.total = Counter(w for p in paras for line in p for w in line)
        self.total_len = Counter()
        for w, c in self.total.items():
            self.total_len[len(w)] += c

    def js(self, whole, target):
        """JS of the target words against all lines but the whole target lines."""
        removed = Counter()
        removed_len = Counter()
        for line in whole:
            for w in line:
                removed[w] += 1
                removed_len[len(w)] += 1
        bins = {}
        for line in target:
            for w in line:
                bins.setdefault(len(w), {}).setdefault(w, 0)
                bins[len(w)][w] += 1
        score, weight = 0.0, 0
        for length in sorted(bins):
            counts = bins[length]
            other = self.total_len[length] - removed_len[length]
            if not other:
                continue
            size = sum(counts.values())
            div, seen = 0.0, 0.0
            for w, c in counts.items():
                p = c / size
                q = (self.total[w] - removed[w]) / other
                mid = (p + q) / 2
                div += 0.5 * p * math.log2(p / mid)
                if q:
                    div += 0.5 * q * math.log2(q / mid)
                    seen += q
            score += size * (div + 0.5 * (1 - seen))
            weight += size
        return score / weight

    def cut(self, line, k, rng):
        return rng.sample(line, k) if len(line) > k else line

    def null(self, rng, draws=DRAWS):
        values = []
        for _ in range(draws):
            whole, target = [], []
            for p in self.paras:
                line = p[rng.randrange(1, len(p) - 1)]
                whole.append(line)
                target.append(self.cut(line, len(p[-1]), rng))
            values.append(self.js(whole, target))
        return values

    def first(self, rng):
        return self.js([p[0] for p in self.paras],
                       [self.cut(p[0], len(p[-1]), rng) for p in self.paras])

    def last(self):
        lasts = [p[-1] for p in self.paras]
        return self.js(lasts, lasts)


def summary(values):
    mean = sum(values) / len(values)
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1))
    return mean, sd


def score(text, tag):
    out = {"paragraphs": len(text.paras),
           "inner_words": sum(len(line) for p in text.paras for line in p),
           "last_inner_words": sum(len(p[-1]) for p in text.paras)}
    for row, real in (("last", text.last()),
                      ("first", text.first(random.Random(f"{tag} first real")))):
        null = text.null(random.Random(f"{tag} {row} null"))
        hits = sum(v >= real for v in null)
        out[row] = {"js": real, "null": summary(null)[0], "null_sd": summary(null)[1],
                    "hits": hits, "draws": DRAWS, "p": (1 + hits) / (DRAWS + 1)}
    subs = [text.first(random.Random(f"{tag} sub {i}")) for i in range(SUBS)]
    out["first_js_spread"] = summary(subs)
    return out


def latin_words():
    xml = open(f"{DL}/bible/Latin.xml", encoding="utf-8").read()
    segs = re.findall(r"<seg[^>]*>(.*?)</seg>", xml, re.S)
    return re.findall(r"[^\W\d_]+", " ".join(segs).lower())


def pour(lines, words):
    out, at = [], 0
    for line in lines:
        out.append(words[at:at + len(line)])
        at += len(line)
    return out


def plant(paras, pool, rng):
    return [p[:-1] + [[rng.choice(pool) if rng.random() < 0.3 else w for w in p[-1]]]
            for p in paras]


def controls(lines, paras):
    bible = latin_words()
    poured = select(pour(lines, bible), paras)
    types = sorted(set(bible[-10000:]))

    def planted(seed):
        rng = random.Random(seed)
        return Text(plant(poured, rng.sample(types, 300), rng))

    out = {"latin": score(Text(poured), "latin"),
           "planted": score(planted("plant"), "planted")}
    spread = {(row, key): [] for row in ("last", "first") for key in ("js", "null", "p")}
    for i in range(PLANTS):
        text = planted(f"plant {i}")
        for row, real in (("last", text.last()),
                          ("first", text.first(random.Random(f"spread {i} first")))):
            null = text.null(random.Random(f"spread {i} {row}"))
            spread[row, "js"].append(real)
            spread[row, "null"].append(summary(null)[0])
            spread[row, "p"].append((1 + sum(v >= real for v in null)) / (DRAWS + 1))
    out["plant_spread"] = {f"{row}_{key}": summary(v) for (row, key), v in spread.items()}
    last = spread["last", "p"]
    out["plant_spread"]["gate_pass"] = [sum(p <= 0.01 for p in last), PLANTS]
    return out


result = {}
for loader in ("delete", "keep"):
    res = {}
    lines, paras = load("ZL3b-n.txt", loader)
    res.update(controls(lines, paras))
    for short, name in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")):
        lines, paras = load(name, loader)
        for lang in "AB":
            res[f"{short} {lang}"] = score(Text(select(lines, paras, lang)), f"{short} {lang}")
    result[loader] = res

with open(OUT, "w") as handle:
    json.dump(result, handle, indent=1, sort_keys=True)
    handle.write("\n")
for loader, res in result.items():
    for name, r in res.items():
        if name == "plant_spread":
            print(loader, name, r)
            continue
        l, f = r["last"], r["first"]
        print(f"{loader:6} {name:8} n={r['paragraphs']} last {l['js']:.4f} {l['null']:.4f} "
              f"{l['p']:.3f} first {f['js']:.4f} {f['null']:.4f} {f['p']:.3f}")
