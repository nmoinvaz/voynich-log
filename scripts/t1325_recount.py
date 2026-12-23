"""Recount of T377 under results/t1325/plan.md. Usage: t1325_recount.py IVTFF_DIR OUT_DIR"""
import collections
import hashlib
import json
import math
import os
import random
import re
import sys

DRAWS = 5000
TARGET_DRAWS = 500
TEXTS = (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt"))
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
LOCUS = re.compile(r"<[^>]*,.P\w[^>]*>\s*(.*)")
PAGE = re.compile(r"<f[^.,>]+>")
CLASSES = ("par", "line")


def words(text):
    end = "<$>" in text
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<->", ".")
    text = re.sub(r"<.*?>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}']", "", text)
    return [w for w in re.split(r"[.,\s]+", text) if w], end


def parse(path):
    """Return (language, class, head, last glyph) for every kept word."""
    rows = []
    lang = "-"
    with open(path, encoding="latin-1") as f:
        for line in f:
            if PAGE.match(line):
                m = re.search(r"\$L=(\w)", line)
                lang = m.group(1) if m else "-"
                continue
            m = LOCUS.match(line)
            if not m:
                continue
            toks, end = words(m.group(1))
            for i, w in enumerate(toks):
                if i == len(toks) - 1:
                    cls = "par" if end else "line"
                elif i == 0:
                    cls = "first"
                else:
                    cls = "mid"
                if not re.fullmatch(r"[a-z]+", w):
                    continue
                g = GLYPH.findall(w)
                rows.append((lang, cls, "".join(g[:-1]), g[-1]))
    return rows


def pearson(a, b):
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den


def moments(xs):
    mean = sum(xs) / len(xs)
    return mean, math.sqrt(sum((x - mean) ** 2 for x in xs) / (len(xs) - 1))


def analyze(rows, seed):
    mid = collections.defaultdict(collections.Counter)
    for _, cls, head, g in rows:
        if cls == "mid":
            mid[head][g] += 1
    glyphs = sorted({g for _, cls, _, g in rows if cls in ("mid",) + CLASSES})
    index = {g: i for i, g in enumerate(glyphs)}

    out = {"glyphs": glyphs}
    excess = {}
    heads = {}
    for cls in CLASSES:
        by_head = collections.defaultdict(list)
        for _, c, head, g in rows:
            if c == cls:
                by_head[head].append(index[g])
        total = sum(map(len, by_head.values()))
        e = [0.0] * len(glyphs)
        unseen = 0
        for head, lasts in by_head.items():
            m = sum(mid[head].values()) if head in mid else 0
            for i in lasts:
                e[i] += 1
            if not m:
                unseen += len(lasts)
                continue
            for g, c in mid[head].items():
                e[index[g]] -= len(lasts) * c / m
        excess[cls] = [x / total for x in e]
        heads[cls] = by_head
        out[cls + "_tokens"] = total
        out[cls + "_tokens_unseen_head"] = unseen
        out[cls + "_excess"] = dict(zip(glyphs, excess[cls]))

    # A null draw is base plus, for each drawn glyph, the weight of its head.
    base = [0.0] * len(glyphs)
    pools = []
    total = out["par_tokens"]
    for head in sorted(heads["par"]):
        lasts = heads["par"][head]
        n = len(lasts)
        counts = mid.get(head)
        if not counts:
            for i in lasts:
                base[i] += 1
            continue
        m = sum(counts.values())
        pool = lasts + [index[g] for g in sorted(counts) for _ in range(counts[g])]
        for i in pool:
            base[i] -= n / m
        pools.append((pool, n, (n + m) / m))

    rng = random.Random(seed)
    sums = [0.0] * len(glyphs)
    squares = [0.0] * len(glyphs)
    rs = []
    for _ in range(DRAWS):
        e = base[:]
        for pool, n, weight in pools:
            for i in rng.sample(pool, n):
                e[i] += weight
        e = [x / total for x in e]
        for i, x in enumerate(e):
            sums[i] += x
            squares[i] += x * x
        rs.append(pearson(e, excess["line"]))

    z = {}
    null_mean = {}
    for g, i in index.items():
        mean = sums[i] / DRAWS
        var = (squares[i] - DRAWS * mean * mean) / (DRAWS - 1)
        null_mean[g] = mean
        z[g] = (excess["par"][i] - mean) / math.sqrt(var) if var > 1e-18 else 0.0
    out["par_z"] = z
    out["par_null_mean"] = null_mean
    out["r"] = pearson(excess["par"], excess["line"])
    mean, sd = moments(rs)
    out["r_null_mean"] = mean
    out["r_null_sd"] = sd
    out["r_z"] = (out["r"] - mean) / sd
    forms = [g for g in glyphs if out["par_excess"][g] >= 0.02 and z[g] >= 5]
    out["forms"] = forms
    out["line_end_forms"] = bool(forms) and out["r_z"] >= 3 and all(
        out["line_excess"][g] >= 0.02 for g in forms)
    return out


def main():
    source, dest = sys.argv[1], sys.argv[2]
    os.makedirs(dest, exist_ok=True)
    result = {"draws": DRAWS}
    seed = 1325
    for text, name in TEXTS:
        path = os.path.join(source, name)
        with open(path, "rb") as f:
            result[text + "_sha256"] = hashlib.sha256(f.read()).hexdigest()
        rows = parse(path)
        for part in ("A+B", "A", "B"):
            sub = rows if part == "A+B" else [r for r in rows if r[0] == part]
            seed += 1
            result[f"{text} {part}"] = analyze(sub, seed)
            res = result[f"{text} {part}"]
            top = sorted(res["glyphs"], key=lambda g: -res["par_excess"][g])
            print(text, part, "tokens", res["par_tokens"], "unseen", res["par_tokens_unseen_head"],
                  "top", [(g, round(res["par_excess"][g], 3), round(res["par_z"][g], 1))
                          for g in top[:3]],
                  "bottom", [(g, round(res["par_excess"][g], 3), round(res["par_z"][g], 1))
                             for g in top[::-1][:3]],
                  "r", round(res["r"], 2), "rz", round(res["r_z"], 1),
                  "forms", res["forms"], res["line_end_forms"], flush=True)
    with open(os.path.join(dest, "values.json"), "w") as f:
        json.dump(result, f, indent=1, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
