#!/usr/bin/env python3
"""Independent recount of T596 on Voynich B. Usage: t1558_recount.py ZL3b-n.txt OUTDIR [--seeds N]"""
import argparse
import json
import math
import random
import re
from collections import Counter

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
SHUFFLES, BOOT, BOOT_SHUFFLES = 200, 1000, 20
DOSES = (("2%", 0.02), ("5%", 0.05))


def load(path):
    """Lines of words from the paragraph loci of the Currier B pages."""
    lines, lang = [], None
    for raw in open(path, encoding="utf-8"):
        page = re.match(r"<f[0-9]+[rv][0-9]*>\s*<!(.*)>", raw)
        if page:
            m = re.search(r"\$L=(\w)", page.group(1))
            lang = m.group(1) if m else None
            continue
        locus = re.match(r"<f[^.>]+\.[^,>]+,[@+*=&~/!](\w\w)[^>]*>\s*(.*)", raw)
        if not locus or lang != "B" or not locus.group(1).startswith("P"):
            continue
        text = re.sub(r"<![^>]*>|<%>|<\$>", "", locus.group(2).strip())
        text = re.sub(r"<[-~]>", ".", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"@\d+;?", "", text).replace("{", "").replace("}", "")
        words = [w for w in re.split(r"[.,]", text.lower()) if w]
        if words:
            lines.append(words)
    return lines


def glyphs(word):
    return GLYPH.findall(word)


def mi(xs, ys):
    """Plug-in mutual information in bits."""
    n = len(xs)
    px, py, pxy = Counter(xs), Counter(ys), Counter(zip(xs, ys))
    return sum(c / n * math.log2(c * n / (px[x] * py[y])) for (x, y), c in pxy.items())


def excess(pairs, rng, shuffles):
    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    observed = mi(xs, ys)
    null = []
    for _ in range(shuffles):
        rng.shuffle(ys)
        null.append(mi(xs, ys))
    return observed - sum(null) / shuffles, null


def sd(values):
    mean = sum(values) / len(values)
    return math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1))


def split_oneoffs(lines):
    """One-off types that cut into two common types, with the chosen cut."""
    counts = Counter(w for line in lines for w in line)
    common = {w for w, c in counts.items() if c >= 5}
    found, multi = {}, 0
    for word, c in counts.items():
        if c != 1:
            continue
        g = glyphs(word)
        if "".join(g) != word:
            g = None
        best, cuts = None, 0
        for i in range(1, len(g) if g else 0):
            a, b = "".join(g[:i]), "".join(g[i:])
            if a in common and b in common:
                cuts += 1
                score = counts[a] * counts[b]
                if best is None or score > best[0]:
                    best = (score, a, b)
        if best:
            found[word] = (best[1], best[2])
            multi += cuts > 1
    return found, common, multi


def cut_pair(a, b):
    return glyphs(a)[-1], glyphs(b)[0]


def spaces(lines, common):
    return [cut_pair(a, b) for line in lines for a, b in zip(line, line[1:])
            if a in common and b in common]


def score(pairs, space_pairs):
    s, null_s = excess(pairs, random.Random(596), SHUFFLES)
    e, null_e = excess(space_pairs, random.Random(596), SHUFFLES)
    return {"n": len(pairs), "S": s, "E": e, "D": s - e,
            "SE_S": sd(null_s) / math.sqrt(SHUFFLES), "SE_E": sd(null_e) / math.sqrt(SHUFFLES)}


def bootstrap(pairs, boot):
    rng = random.Random(5961)
    values = [excess(rng.choices(pairs, k=len(pairs)), rng, BOOT_SHUFFLES)[0] for _ in range(boot)]
    mean = sum(values) / boot
    s = sd(values)
    m4 = sum((v - mean) ** 4 for v in values) / boot
    return s, s * math.sqrt((m4 / s ** 4 - 1) / (4 * boot))


def plant(lines, dose, seed):
    """Lines with common neighbors joined, and the joined strings mapped to their true cut."""
    common = split_oneoffs(lines)[1]
    spots = [(i, j) for i, line in enumerate(lines) for j in range(len(line) - 1)
             if line[j] in common and line[j + 1] in common]
    target = round(dose * len(spots))
    order = spots[:]
    random.Random(seed).shuffle(order)
    used, chosen = set(), []
    for i, j in order:
        if len(chosen) == target:
            break
        if (i, j) not in used and (i, j + 1) not in used:
            used.update(((i, j), (i, j + 1)))
            chosen.append((i, j))
    starts = set(chosen)
    out, joins = [], []
    for i, line in enumerate(lines):
        new, j = [], 0
        while j < len(line):
            if (i, j) in starts:
                new.append(line[j] + line[j + 1])
                joins.append((line[j], line[j + 1]))
                j += 2
            else:
                new.append(line[j])
                j += 1
        out.append(new)
    return out, joins, len(spots)


def planted(lines, dose, seed, boot):
    text, joins, spots = plant(lines, dose, seed)
    found, common, multi = split_oneoffs(text)
    space_pairs = spaces(text, common)
    counts = Counter(w for line in text for w in line)
    truth = {a + b: (a, b) for a, b in joins}
    own = [w for w in found if w in truth]
    all_row = score([cut_pair(*found[w]) for w in found], space_pairs)
    own_row = score([cut_pair(*found[w]) for w in own], space_pairs)
    all_row["multi"] = multi / len(found)
    groups = {
        "all joins": [cut_pair(a, b) for a, b in joins],
        "joins that are one-offs": [cut_pair(a, b) for a, b in joins if counts[a + b] == 1 and a + b in found],
        "other joins": [cut_pair(a, b) for a, b in joins if not (counts[a + b] == 1 and a + b in found)],
    }
    explore = {}
    for name, pairs in groups.items():
        value, null = excess(pairs, random.Random(596), SHUFFLES)
        explore[name] = {"n": len(pairs), "excess": value, "SE": sd(null) / math.sqrt(SHUFFLES)}
    if boot:
        all_row["SE"], all_row["SE_SE"] = bootstrap([cut_pair(*found[w]) for w in found], boot)
        own_row["SE"], own_row["SE_SE"] = bootstrap([cut_pair(*found[w]) for w in own], boot)
    return {"joins": len(joins), "spots": spots, "spaces": len(space_pairs), "all": all_row, "own": own_row,
            "cut_is_join": sum(found[w] == truth[w] for w in own) / len(own), "explore": explore}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zl")
    ap.add_argument("out")
    ap.add_argument("--seeds", type=int, default=200)
    args = ap.parse_args()

    lines = load(args.zl)
    found, common, multi = split_oneoffs(lines)
    pairs = [cut_pair(*found[w]) for w in found]
    space_pairs = spaces(lines, common)
    base = score(pairs, space_pairs)
    base["SE"], base["SE_SE"] = bootstrap(pairs, BOOT)
    base.update(multi=multi / len(found), spaces=len(space_pairs),
                words=sum(map(len, lines)), lines=len(lines))
    out = {"unplanted": base, "doses": {}, "spread": {}}
    sign = 1 if base["D"] > 0 else -1

    for name, dose in DOSES:
        row = planted(lines, dose, 5960, BOOT)
        row["shift"] = (row["all"]["D"] - base["D"]) * -sign
        row["se"] = max(base["SE"], row["all"]["SE"])
        row["shift_over_se"] = row["shift"] / row["se"]
        out["doses"][name] = row

        runs = [planted(lines, dose, seed, 0) for seed in range(args.seeds)]
        if not runs:
            continue
        shifts = [(r["all"]["D"] - base["D"]) * -sign for r in runs]
        out["spread"][name] = {
            "seeds": len(runs),
            "n": sd([r["all"]["n"] for r in runs]),
            "D": sd([r["all"]["D"] for r in runs]),
            "own_n": sd([r["own"]["n"] for r in runs]),
            "own_D": sd([r["own"]["D"] for r in runs]),
            "shift_over_se": sd(shifts) / row["se"],
            "pass_share": sum(s >= 2 * row["se"] for s in shifts) / len(runs),
            "shift_over_se_mean": sum(shifts) / len(runs) / row["se"],
            "explore": {g: {k: sd([r["explore"][g][k] for r in runs]) for k in ("n", "excess")}
                        for g in row["explore"]},
        }

    out["pass"] = out["doses"]["5%"]["shift_over_se"] >= 2
    with open(f"{args.out}/counts.json", "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps({"unplanted": base, "doses": out["doses"], "pass": out["pass"]}, indent=1))


if __name__ == "__main__":
    main()
