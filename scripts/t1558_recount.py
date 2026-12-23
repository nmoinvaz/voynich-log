#!/usr/bin/env python3
"""Independent recount of T596 on Voynich B.
Usage: t1558_recount.py ZL3b-n.txt OUTDIR [--seeds N] [--effects]
The plan-only counts in counts_plan.json come from this file at commit 72fd4223."""
import argparse
import json
import math
import random
import re
from collections import Counter

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
SHUFFLES, BOOT, BOOT_SHUFFLES = 200, 1000, 20
DOSES = (("2%", 0.02), ("5%", 0.05))
MATCHED = 200
# Steps the report leaves open, each set to the reviewed code's convention (False: the plan's first pass).
CONV = {"drop_nonletter_words": True, "tilde_joins": True, "shuffle_by_sample": True,
        "plant_by_sample": True, "join_glyph_lists": True,
        "skip_rosettes": True, "joins_in_draw_order": True}


def load(path):
    """Lines of words from the paragraph loci of the Currier B pages; bridged holds pairs that skip a dropped word."""
    lines, bridged, lang = [], set(), None
    for raw in open(path, encoding="utf-8"):
        page = re.match(r"<f[0-9]+[rv][0-9]*>\s*<!(.*)>", raw)
        if page:
            m = re.search(r"\$L=(\w)", page.group(1))
            lang = m.group(1) if m else None
            continue
        locus = re.match(r"<f[^.>]+\.[^,>]+,[@+*=&~/!](\w\w)[^>]*>\s*(.*)", raw)
        if CONV["skip_rosettes"] and raw.startswith("<fRos"):
            continue
        if not locus or lang != "B" or not locus.group(1).startswith("P"):
            continue
        text = locus.group(2).strip().replace("<->", ".")
        if not CONV["tilde_joins"]:
            text = text.replace("<~>", ".")
        text = re.sub(r"<![^>]*>|<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("{", "").replace("}", "")
        if not CONV["drop_nonletter_words"]:
            text = re.sub(r"@\d+;?", "", text)
        words, skipped = [], False
        for w in re.split(r"[.,]", text):
            if not w:
                continue
            if CONV["drop_nonletter_words"] and not re.fullmatch(r"[a-z]+", w):
                skipped = True
                continue
            if skipped and words:
                bridged.add((len(lines), len(words) - 1))
            words.append(w.lower())
            skipped = False
        if words:
            lines.append([tuple(GLYPH.findall(w)) if "".join(GLYPH.findall(w)) == w else (w,) for w in words])
    return lines, bridged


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
    moved = ys[:]
    for _ in range(shuffles):
        if CONV["shuffle_by_sample"]:
            moved = rng.sample(ys, len(ys))
        else:
            rng.shuffle(moved)
        null.append(mi(xs, moved))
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
        best, cuts = None, 0
        for i in range(1, len(word)):
            a, b = word[:i], word[i:]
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
    return a[-1], b[0]


def spaces(lines, common):
    return [cut_pair(a, b) for line in lines for a, b in zip(line, line[1:])
            if a in common and b in common]


def reference(space_pairs):
    return excess(space_pairs, random.Random(596), SHUFFLES)


def matched(space_pairs, n):
    """E recomputed on as many across-space pairs as there are cuts."""
    rng = random.Random(596)
    return sum(excess(rng.sample(space_pairs, n), rng, BOOT_SHUFFLES)[0] for _ in range(MATCHED)) / MATCHED


def score(pairs, ref):
    s, null_s = excess(pairs, random.Random(596), SHUFFLES)
    e, null_e = ref
    return {"n": len(pairs), "S": s, "E": e, "D": s - e,
            "SE_S": sd(null_s) / math.sqrt(SHUFFLES), "SE_E": sd(null_e) / math.sqrt(SHUFFLES)}


def bootstrap(pairs, boot):
    rng = random.Random(5961)
    values = [excess(rng.choices(pairs, k=len(pairs)), rng, BOOT_SHUFFLES)[0] for _ in range(boot)]
    mean = sum(values) / boot
    s = sd(values)
    m4 = sum((v - mean) ** 4 for v in values) / boot
    return s, s * math.sqrt((m4 / s ** 4 - 1) / (4 * boot))


def join(a, b):
    if CONV["join_glyph_lists"]:
        return a + b
    return tuple(GLYPH.findall("".join(a + b)))


def plant(lines, dose, seed):
    """Lines with common neighbors joined, and the joined strings mapped to their true cut."""
    common = split_oneoffs(lines)[1]
    spots = [(i, j) for i, line in enumerate(lines) for j in range(len(line) - 1)
             if line[j] in common and line[j + 1] in common]
    target = round(dose * len(spots))
    if CONV["plant_by_sample"]:
        order = random.Random(seed).sample(spots, len(spots))
    else:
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
    drawn = [(lines[i][j], lines[i][j + 1]) for i, j in chosen]
    for i, line in enumerate(lines):
        new, j = [], 0
        while j < len(line):
            if (i, j) in starts:
                new.append(join(line[j], line[j + 1]))
                joins.append((line[j], line[j + 1]))
                j += 2
            else:
                new.append(line[j])
                j += 1
        out.append(new)
    return out, drawn if CONV["joins_in_draw_order"] else joins, len(spots)


def planted(lines, dose, seed, boot, at_n=False):
    text, joins, spots = plant(lines, dose, seed)
    found, common, multi = split_oneoffs(text)
    space_pairs = spaces(text, common)
    counts = Counter(w for line in text for w in line)
    truth = {join(a, b): (a, b) for a, b in joins}
    own = [w for w in found if w in truth]
    ref = reference(space_pairs)
    all_row = score([cut_pair(*found[w]) for w in found], ref)
    own_row = score([cut_pair(*found[w]) for w in own], ref)
    if at_n:
        all_row["E_at_n"] = matched(space_pairs, len(found))
        own_row["E_at_n"] = matched(space_pairs, len(own))
        own_row["multi"] = sum(sum(w[:i] in common and w[i:] in common for i in range(1, len(w))) > 1
                               for w in own) / len(own)
    all_row["multi"] = multi / len(found)
    groups = {
        "all joins": [cut_pair(a, b) for a, b in joins],
        "joins that are one-offs": [cut_pair(a, b) for a, b in joins if join(a, b) in found],
        "other joins": [cut_pair(a, b) for a, b in joins if join(a, b) not in found],
    }
    explore = {}
    for name, pairs in groups.items():
        value, null = excess(pairs, random.Random(596), SHUFFLES)
        explore[name] = {"n": len(pairs), "excess": value, "SE": sd(null) / math.sqrt(SHUFFLES)}
    if boot:
        all_row["SE"], all_row["SE_SE"] = bootstrap([cut_pair(*found[w]) for w in found], boot)
        own_row["SE"], own_row["SE_SE"] = bootstrap([cut_pair(*found[w]) for w in own], boot)
    others = [(a, b) for a, b in joins if join(a, b) not in found]
    parts = {"seen once": [p for p in others if counts[join(*p)] == 1],
             "seen twice or more": [p for p in others if counts[join(*p)] > 1]}
    before = Counter(p for line in lines for p in zip(line, line[1:]))
    by_count = {name: {"n": len(v), "excess": excess([cut_pair(*p) for p in v], random.Random(596), SHUFFLES)[0],
                       "neighbor pair seen twice or more before joining": sum(before[p] > 1 for p in v)}
                for name, v in parts.items()} if at_n else {}
    return {"other_joins_by_count": by_count,
            "joins": len(joins), "spots": spots, "spaces": len(space_pairs), "all": all_row, "own": own_row,
            "cut_is_join": sum(found[w] == truth[w] for w in own) / len(own), "explore": explore}


def summary():
    """The unplanted and 5% values that a convention can move."""
    lines = load(ZL)[0]
    found, common, _ = split_oneoffs(lines)
    space_pairs = spaces(lines, common)
    base = score([cut_pair(*found[w]) for w in found], reference(space_pairs))
    five = planted(lines, 0.05, 5960, 0)
    return {"n": base["n"], "positions": len(space_pairs), "S": base["S"], "E": base["E"], "D": base["D"],
            "n5": five["all"]["n"], "D5": five["all"]["D"], "shift5": five["all"]["D"] - base["D"]}


def main():
    global ZL
    ap = argparse.ArgumentParser()
    ap.add_argument("zl")
    ap.add_argument("out")
    ap.add_argument("--seeds", type=int, default=200)
    ap.add_argument("--effects", action="store_true", help="only write what each convention changes")
    args = ap.parse_args()
    ZL = args.zl

    if args.effects:
        effects = {"reviewed": summary()}
        for step in CONV:
            CONV[step] = False
            effects[step] = summary()
            CONV[step] = True
        write(f"{args.out}/effects.json", effects)
        return

    lines, bridged = load(args.zl)
    found, common, multi = split_oneoffs(lines)
    pairs = [cut_pair(*found[w]) for w in found]
    space_pairs = spaces(lines, common)
    base = score(pairs, reference(space_pairs))
    base["SE"], base["SE_SE"] = bootstrap(pairs, BOOT)
    base.update(multi=multi / len(found), spaces=len(space_pairs), E_at_n=matched(space_pairs, len(found)),
                words=sum(map(len, lines)), lines=len(lines))
    out = {"unplanted": base, "doses": {}, "spread": {}}
    sign = 1 if base["D"] > 0 else -1

    real = [cut_pair(line[j], line[j + 1]) for i, line in enumerate(lines) for j in range(len(line) - 1)
            if (i, j) not in bridged and line[j] in common and line[j + 1] in common]
    e_real = reference(real)[0]
    out["bridged"] = {"pairs": len(space_pairs) - len(real), "E_without": e_real, "D_without": base["S"] - e_real}

    for name, dose in DOSES:
        row = planted(lines, dose, 5960, BOOT, at_n=True)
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
            **{f"{who}_{k}": sd([r[row_name][k] for r in runs])
               for who, row_name in (("all", "all"), ("own", "own")) for k in ("S", "E")},
            "shift": sd(shifts),
            "cut_is_join": sd([r["cut_is_join"] for r in runs]),
            "shift_over_se": sd(shifts) / row["se"],
            "pass_share": sum(s >= 2 * row["se"] for s in shifts) / len(runs),
            "shift_over_se_mean": sum(shifts) / len(runs) / row["se"],
            "explore": {g: {k: sd([r["explore"][g][k] for r in runs]) for k in ("n", "excess")}
                        for g in row["explore"]},
        }

    out["pass"] = out["doses"]["5%"]["shift_over_se"] >= 2
    write(f"{args.out}/counts.json", out)


def write(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=1)
        f.write("\n")
    print(json.dumps(data, indent=1))


if __name__ == "__main__":
    main()
