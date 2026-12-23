"""T1489 blind pass, Part 2: page keywords and permutation means. usage: t1489_keywords.py DL TIMM [DRAWS] [BRACE] [COMMA] [TYPES]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1489_load as L

DL, TIMM = sys.argv[1], sys.argv[2]
DRAWS = int(sys.argv[3]) if len(sys.argv) > 3 else 400
BRACE = sys.argv[4] if len(sys.argv) > 4 else "keep"
COMMA = sys.argv[5] if len(sys.argv) > 5 else "sep"
TYPES = sys.argv[6] if len(sys.argv) > 6 else "P"
MINW, MINUSE, FRAC = 30, 4, 0.5


def cut(words, sizes):
    pages, i = [], 0
    for n in sizes:
        if i + n > len(words):
            break
        pages.append(words[i:i + n])
        i += n
    return pages


def keywords(pages_ids, totals):
    keys = set()
    for page in pages_ids:
        cnt = {}
        for w in page:
            cnt[w] = cnt.get(w, 0) + 1
        for w, c in cnt.items():
            if totals[w] >= MINUSE and c >= FRAC * totals[w]:
                keys.add(w)
    return len(keys)


def analyse(label, pages):
    vocab = {}
    ids = [[vocab.setdefault(w, len(vocab)) for w in p] for p in pages]
    totals = [0] * len(vocab)
    flat = []
    for p in ids:
        for w in p:
            totals[w] += 1
            flat.append(w)
    sizes = [len(p) for p in ids]
    obs = keywords(ids, totals)
    rng = random.Random("1489:kw:" + label)
    vals = []
    for _ in range(DRAWS):
        rng.shuffle(flat)
        i, pp = 0, []
        for n in sizes:
            pp.append(flat[i:i + n])
            i += n
        vals.append(keywords(pp, totals))
    mean = sum(vals) / DRAWS
    sd = math.sqrt(sum((v - mean) ** 2 for v in vals) / (DRAWS - 1))
    se = sd / math.sqrt(DRAWS)
    print("%s\tpages=%d\twords=%d\tkeywords=%d\tmean=%.3f\tsd=%.3f\tse=%.3f\tse_t20=%.3f\texcess=%.3f" %
          (label, len(pages), sum(sizes), obs, mean, sd, se, sd / math.sqrt(20), obs / mean))


zl = L.zl_pages(os.path.join(DL, "ivtff", "ZL3b-n.txt"), types=TYPES, brace=BRACE, comma=COMMA)
pl = L.pliny_words(os.path.join(DL, "pliny", "phi0978.phi001.perseus-lat2.xml"))
tm = L.timm_words(TIMM)
print("config\tbrace=%s\tcomma=%s\ttypes=%s\tdraws=%d\tpliny_words=%d\ttimm_words=%d" % (BRACE, COMMA, TYPES, DRAWS, len(pl), len(tm)))
for lang in "AB":
    vp = [p["words"] for p in zl if p["attrs"].get("$L") == lang and len(p["words"]) >= MINW]
    sizes = [len(p) for p in vp]
    analyse("Voynich " + lang, vp)
    analyse("Pliny %s sizes" % lang, cut(pl, sizes))
    analyse("Timm %s sizes" % lang, cut(tm, sizes))
