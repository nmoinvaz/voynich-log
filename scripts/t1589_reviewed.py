"""T1589 second pass, written after the blind counts were pushed and the reviewed code was read.
Own implementation of the reviewed conventions, with own seeds, a replay with the reviewed seeds,
and each unstated step switched back to the plan's reading one at a time.
Usage: t1589_reviewed.py DL OUT.json"""
import html
import json
import math
import random
import re
import sys
import unicodedata
from collections import Counter

DL, OUT = sys.argv[1], sys.argv[2]
DRAWS, SUBS, PLANTS = 500, 500, 200
# Each entry is True when the reviewed code's convention is in force.
STEPS = ["glyphs", "cap10", "weights", "at_start", "drop_odd", "splits", "lang_first",
         "latin_fold", "sorted_pool"]
ON = dict.fromkeys(STEPS, True)
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def voynich_lines(name, how):
    """(language, words, paragraph start, paragraph end) for each paragraph line."""
    langs, out = {}, []
    for raw in open(f"{DL}/ivtff/{name}", encoding="utf-8"):
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            langs[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        if not how["splits"]:
            text = text.replace("<~>", ".")
        start = "<%>" in text or (how["at_start"] and m[3] == "@")
        end = "<$>" in text
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1", text).replace(",", ".")
        if not how["splits"]:
            text = re.sub(r"\s+", ".", text)
        if not how["drop_odd"]:
            text = re.sub(r"@\d+;", "", text)
            text = re.sub(r"[^A-Za-z.]", "", text).lower()
        words = [w for w in text.split(".") if re.fullmatch(r"[a-z]+", w)]
        words = [tuple(GLYPH.findall(w)) if how["glyphs"] else tuple(w) for w in words]
        if words and (m[1] in langs or not how["lang_first"]):
            out.append((langs.get(m[1]), words, start, end))
    return out


def paragraphs(lines):
    out, cur = [], []
    for _, words, start, end in lines:
        if start and cur:
            out.append(cur)
            cur = []
        cur.append(words)
        if end:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return [p for p in out if len(p) >= 3]


def latin_words(how):
    xml = open(f"{DL}/bible/Latin.xml", encoding="utf-8").read()
    found = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", xml, re.S):
        found += re.findall(r"[^\W\d_]+", html.unescape(seg).lower())
    if not how["latin_fold"]:
        return found
    folds = {"æ": "ae", "œ": "oe", "ð": "d", "þ": "th", "ł": "l", "ß": "ss", "ø": "o"}
    out = []
    for word in found:
        t = "".join(c for c in unicodedata.normalize("NFD", word)
                    if unicodedata.category(c) != "Mn")
        t = "".join(folds.get(c, c) for c in t.lower())
        t = "".join(c for c in t if c.isalpha())
        t = t.replace("w", "uu").replace("j", "i").replace("k", "c")
        if t:
            out.append(t)
    return out


def pour(lines, words):
    it = iter(words)
    return [(lang, [tuple(next(it)) for _ in ws], start, end) for lang, ws, start, end in lines]


class Text:
    def __init__(self, paras, how):
        self.how = how
        self.paras = [p for p in paras if len(p[-1]) > 2]
        self.total = Counter(w for p in self.paras for line in p for w in line[1:-1])
        self.bins = Counter()
        for w, c in self.total.items():
            self.bins[self.bin(w)] += c
        self.words = sum(self.bins.values())

    def bin(self, word):
        return min(len(word), 10) if self.how["cap10"] else len(word)

    def score(self, pick):
        """pick: per paragraph (target line, size or None); the target words may be subsampled."""
        target, removed, removed_bins = {}, Counter(), Counter()
        dropped = 0
        for p, (line, take) in zip(self.paras, pick):
            inner = p[line][1:-1]
            for w in inner:
                removed[w] += 1
                removed_bins[self.bin(w)] += 1
            if take is not None:
                dropped += len(inner) - len(take)
                inner = take
            for w in inner:
                counts = target.setdefault(self.bin(w), {})
                counts[w] = counts.get(w, 0) + 1
        score, weight = 0.0, 0
        kept = self.words - dropped
        for length in sorted(target):
            counts = target[length]
            other = self.bins[length] - removed_bins[length]
            if not other:
                continue
            size = sum(counts.values())
            div, seen = 0.0, 0.0
            for w, c in counts.items():
                p = c / size
                q = (self.total[w] - removed[w]) / other
                mid = (p + q) / 2
                div += p / 2 * math.log2(p / mid)
                if q:
                    div += q / 2 * math.log2(q / mid)
                    seen += q
            div += (1 - seen) / 2
            if self.how["weights"]:
                score += (size + other) / kept * div
            else:
                score += size * div
                weight += size
        return score if self.how["weights"] else score / weight

    def chosen(self, which, rng):
        """One subsample per paragraph of the picked line down to the last line's inner count."""
        pick = []
        for p, line in zip(self.paras, which):
            inner, size = p[line][1:-1], len(p[-1]) - 2
            pick.append((line, rng.sample(inner, size) if len(inner) > size else None))
        return pick

    def null(self, rng, draws=DRAWS):
        return [self.score(self.chosen([rng.randrange(1, len(p) - 1) for p in self.paras], rng))
                for _ in range(draws)]

    def last(self):
        return self.score([(len(p) - 1, None) for p in self.paras])

    def first(self, rng):
        return self.score(self.chosen([0] * len(self.paras), rng))


def mean_sd(values):
    mean = sum(values) / len(values)
    return mean, math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1))


def row(real, null):
    mean, sd = mean_sd(null)
    hits = sum(v >= real for v in null)
    return {"js": real, "null": mean, "null_sd": sd, "hits": hits, "p": (1 + hits) / (DRAWS + 1)}


def score_text(text, rng_for):
    """rng_for(part) gives the generator for one part."""
    out = {"paragraphs": len(text.paras)}
    out["last"] = row(text.last(), text.null(rng_for("last null")))
    real = text.first(rng_for("first real"))
    out["first"] = row(real, text.null(rng_for("first null")))
    return out


def plant(paras, pool, rng):
    out = []
    for p in paras:
        line = p[-1]
        if len(line) > 2:
            inner = [rng.choice(pool) if rng.random() < 0.30 else w for w in line[1:-1]]
            line = [line[0]] + inner + line[-1:]
        out.append(p[:-1] + [line])
    return out


def build(how):
    zl = voynich_lines("ZL3b-n.txt", how)
    latin = latin_words(how)
    poured = paragraphs(pour(zl, latin))
    types = sorted(set(map(tuple, latin[-10000:])))
    pool = types[:300] if how["sorted_pool"] else random.Random("pool").sample(types, 300)
    voynich = {}
    for short, lines in (("ZL", zl), ("IT", voynich_lines("IT2a-n.txt", how))):
        for lang in "AB":
            voynich[f"{short} {lang}"] = paragraphs([ln for ln in lines if ln[0] == lang])
    return poured, pool, voynich


def texts_of(how, seed):
    poured, pool, voynich = build(how)
    texts = {"latin": poured, "planted": plant(poured, pool, random.Random(seed))}
    texts.update(voynich)
    return {name: Text(p, how) for name, p in texts.items()}, poured, pool


result = {}

texts, poured, pool = texts_of(ON, "own plant")
own = {n: score_text(t, lambda part, n=n: random.Random(f"{n} {part}")) for n, t in texts.items()}
for name, text in texts.items():
    own[name]["first_js_sd"] = mean_sd(
        [text.first(random.Random(f"{name} sub {i}")) for i in range(SUBS)])
result["own"] = own

values = {}
for i in range(PLANTS):
    text = Text(plant(poured, pool, random.Random(f"plant {i}")), ON)
    for name, real in (("last", text.last()),
                       ("first", text.first(random.Random(f"spread {i} first")))):
        r = row(real, text.null(random.Random(f"spread {i} {name}")))
        for key in ("js", "null", "p"):
            values.setdefault(f"{name}_{key}", []).append(r[key])
result["plant_spread"] = {k: mean_sd(v) for k, v in values.items()}
result["plant_gate_pass"] = [sum(p <= 0.01 for p in values["last_p"]), PLANTS]

texts, _, _ = texts_of(ON, 405)
shared = random.Random(408)
result["replay"] = {n: score_text(t, lambda part: shared) for n, t in texts.items()}

steps = {}
for step in STEPS:
    how = dict(ON, **{step: False})
    texts, _, _ = texts_of(how, "own plant")
    steps[step] = {n: score_text(t, lambda part, n=n: random.Random(f"{n} {part}"))
                   for n, t in texts.items()}
result["steps"] = steps

with open(OUT, "w") as handle:
    json.dump(result, handle, indent=1, sort_keys=True)
    handle.write("\n")
for key in ("own", "replay"):
    for name, r in result[key].items():
        l, f = r["last"], r["first"]
        print(f"{key:6} {name:8} n={r['paragraphs']} last {l['js']:.4f} {l['null']:.4f} "
              f"{l['p']:.3f} first {f['js']:.4f} {f['null']:.4f} {f['p']:.3f}")
print("plant spread", result["plant_spread"])
print("plant gate", result["plant_gate_pass"])
