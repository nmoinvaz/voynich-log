"""Blind recount of T631: y for ch at later-line starts. Arguments: data folder, output folder."""
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
NAMES = ("ZL3b-n", "IT2a-n")


def load(path, drop_braced=False):
    """Pages of (words, breaks, para_start, para_end); a word is a glyph tuple or None."""
    pages, keep = [], False
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        head = re.match(r"<(f[^.>,]+)>\s*(.*)", raw)
        if head:
            keep = bool(re.search(r"\$L=[AB]\b", head.group(2)))
            if keep:
                pages.append([])
            continue
        locus = re.match(r"<f[^.>]+\.[^,>]+,.(\w)\w?>\s*(.*)", raw)
        if not locus or not keep or locus.group(1) != "P":
            continue
        text = locus.group(2)
        start, end = "<%>" in text, "<$>" in text
        text = re.sub(r"<->|<~>", " | ", text)
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        if drop_braced:
            text = re.sub(r"\{[^}]*\}", "", text)
        text = re.sub(r"[{}']", "", text).replace(".", " ").replace(",", " ").lower()
        words, gap_before = [], []
        gap = False
        for item in text.split():
            if item == "|":
                gap = True
                continue
            words.append(tuple(GLYPH.findall(item)) if re.fullmatch("[a-z]+", item) else None)
            gap_before.append(gap)
            gap = False
        if words:
            pages[-1].append((words, gap_before, start, end))
    return pages


def start_tokens(pages):
    """Later-line words as (glyphs, label)."""
    out = []
    for page in pages:
        for number, (words, gap_before, start, _) in enumerate(page):
            if number == 0 or start:
                continue
            for i, word in enumerate(words):
                if word is None or len(word) < 2:
                    continue
                out.append((word, "line" if i == 0 else "gap" if gap_before[i] else "in"))
    return out


def end_tokens(pages):
    out = []
    for page in pages:
        for words, gap_before, _, end in page:
            last = len(words) - 1
            for i, word in enumerate(words):
                if word is None or len(word) < 2 or (i == last and end):
                    continue
                label = "line" if i == last else "gap" if i < last and gap_before[i + 1] else "in"
                out.append((word, label))
    return out


def split(word, side):
    return (word[0], word[1:]) if side == "start" else (word[-1], word[:-1])


def group(tokens, side):
    groups = {}
    for i, (word, _) in enumerate(tokens):
        groups.setdefault(split(word, side)[1], []).append(i)
    return list(groups.values())


def shuffled_labels(labels, groups, rng):
    out = labels[:]
    for members in groups:
        if len(members) > 1:
            part = [labels[i] for i in members]
            rng.shuffle(part)
            for i, label in zip(members, part):
                out[i] = label
    return out


def excess_test(tokens, side, glyphs, seed, draws=500):
    groups = group(tokens, side)
    labels = [label for _, label in tokens]
    edge = [split(word, side)[0] for word, _ in tokens]
    # groups without an edge label can never gain one
    live = [m for m in groups if any(labels[i] == "line" for i in m)]

    def statistic(current):
        x = dict.fromkeys(glyphs, 0.0)
        matched = 0
        for members in live:
            line = [edge[i] for i in members if current[i] == "line"]
            inside = [edge[i] for i in members if current[i] == "in"]
            if not line or not inside:
                continue
            matched += len(line)
            for g in glyphs:
                x[g] += line.count(g) - len(line) * inside.count(g) / len(inside)
        return x, matched

    observed, matched = statistic(labels)
    rng = random.Random(seed)
    values = {g: [] for g in glyphs}
    for _ in range(draws):
        x, _ = statistic(shuffled_labels(labels, live, rng))
        for g in glyphs:
            values[g].append(x[g])
    result = {"matched": matched}
    for g in glyphs:
        mean = sum(values[g]) / draws
        sd = math.sqrt(sum((v - mean) ** 2 for v in values[g]) / draws)
        result[g] = {"excess": (observed[g] - mean) / matched, "sd_x": sd,
                     "z": (observed[g] - mean) / sd if sd else 0.0}
    return result


def plant(tokens, groups, shuffle_seed, plant_seed, probability=0.3):
    labels = shuffled_labels([label for _, label in tokens], groups, random.Random(shuffle_seed))
    rng = random.Random(plant_seed)
    out, changed, eligible = [], [], 0
    for (word, _), label in zip(tokens, labels):
        was = False
        if label == "line" and word[0] == "ch":
            eligible += 1
            if rng.random() < probability:
                word, was = ("y",) + word[1:], True
        out.append((word, label))
        changed.append(was)
    return out, changed, eligible


def tail(strata):
    """P(sum of opening hits >= observed) over (openings, mid-line, opening hits, mid hits)."""
    total, observed = [1.0], 0
    for n_open, n_in, hit_open, hit_in in strata:
        n, k = n_open + n_in, hit_open + hit_in
        base = math.comb(n, n_open)
        part = [math.comb(k, j) * math.comb(n - k, n_open - j) / base
                for j in range(min(k, n_open) + 1)]
        out = [0.0] * (len(total) + len(part) - 1)
        for i, a in enumerate(total):
            for j, b in enumerate(part):
                out[i + j] += a * b
        total = out
        observed += hit_open
    return min(1.0, sum(total[observed:]))


def pairing(tokens, changed, every=True):
    inside = {word for word, label in tokens if label == "in"}
    glyphs = sorted({word[0] for word, _ in tokens} - {"y"})
    ys = [(word[1:], label, was) for (word, label), was in zip(tokens, changed)
          if word[0] == "y" and label in ("line", "in")]
    result = {"candidates": len(glyphs)}
    for g in glyphs if every else ["ch"]:
        cells = {}
        for rest, label, _ in ys:
            cell = cells.setdefault(len(rest), [0, 0, 0, 0])
            side = 0 if label == "line" else 1
            cell[side] += 1
            cell[side + 2] += (g,) + rest in inside
        strata = [c for _, c in sorted(cells.items()) if c[0] and c[1]]
        n = sum(c[0] for c in strata)
        hits = sum(c[2] for c in strata)
        entry = {"openings": n, "mid": sum(c[1] for c in strata), "hits": hits,
                 "unmatched_openings": sum(c[0] for c in cells.values()) - n,
                 "unmatched_mid": sum(c[1] for c in cells.values()) - sum(c[1] for c in strata),
                 "share": hits / n,
                 "reference": sum(c[0] * c[3] / c[1] for c in strata) / n}
        entry["p"] = tail(strata)
        entry["p_adj"] = min(1.0, entry["p"] * len(glyphs))
        result[g] = entry
    lengths = {len(r) for r, label, _ in ys if label == "line"} \
        & {len(r) for r, label, _ in ys if label == "in"}
    any_glyph = {word[1:] for word in inside}
    split_counts = {}
    for name, want in (("shuffled", False), ("changed", True)):
        rows = [r for r, label, was in ys if label == "line" and was == want and len(r) in lengths]
        split_counts[name] = {"tokens": len(rows),
                              "none": sum(r not in any_glyph for r in rows),
                              "ch": sum(("ch",) + r in inside for r in rows)}
    result["split"] = split_counts
    return result


def plant_values(tokens, changed, eligible, pair):
    ch = pair["ch"]
    split_counts = pair["split"]
    values = {"eligible": eligible, "changed": sum(changed), "in_matched": ch["mid"],
              "line_matched": ch["openings"], "in_unmatched": ch["unmatched_mid"],
              "line_unmatched": ch["unmatched_openings"], "hits": ch["hits"],
              "share": ch["share"], "reference": ch["reference"], "gap": ch["share"] - ch["reference"]}
    for name, row in split_counts.items():
        for key, value in row.items():
            values[f"{name}_{key}"] = value
    values["all_hits_share"] = (split_counts["shuffled"]["ch"] + split_counts["changed"]["tokens"]) \
        / ch["openings"]
    values["none_share"] = split_counts["shuffled"]["none"] / split_counts["shuffled"]["tokens"]
    values["changed_ch_share"] = split_counts["changed"]["ch"] / max(1, split_counts["changed"]["tokens"])
    values["p"], values["p_adj"] = ch["p"], ch["p_adj"]
    return values


def main():
    data, outdir = Path(sys.argv[1]), Path(sys.argv[2])
    spread = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
    result = {}
    for drop_braced in (False, True):
        loader = "braced-deleted" if drop_braced else "braced-kept"
        for name in NAMES:
            pages = load(data / f"{name}.txt", drop_braced)
            ends, starts = end_tokens(pages), start_tokens(pages)
            entry = {"lines": sum(len(p) for p in pages), "end_words": len(ends),
                     "start_words": len(starts)}
            end = excess_test(ends, "end", ["m"], 375)
            entry["end"] = {"matched": end["matched"], **end["m"]}
            groups = group(starts, "start")
            for tag, probability in (("plant", 0.3), ("noplant", 0.0)):
                tokens, changed, eligible = plant(starts, groups, 6310, 6311, probability)
                pair = pairing(tokens, changed)
                values = plant_values(tokens, changed, eligible, pair)
                z = excess_test(tokens, "start", ["y", "ch"], 631)
                values.update(matched=z["matched"], y_z=z["y"]["z"], ch_z=z["ch"]["z"],
                              y_excess=z["y"]["excess"], ch_excess=z["ch"]["excess"],
                              candidates=pair["candidates"])
                values["ch_passes"] = bool(values["gap"] > 0 and values["p_adj"] < 0.01
                                           and values["y_z"] >= 5 and values["ch_z"] <= -5)
                entry[tag] = values
                # seeds beside the registered pair, for the tolerance of one plant draw
                series = {}
                gates = Counter()
                for k in range(spread):
                    tokens, changed, eligible = plant(starts, groups, 100000 + k, 200000 + k,
                                                      probability)
                    pair = pairing(tokens, changed, every=False)
                    values = plant_values(tokens, changed, eligible, pair)
                    gates["gap_positive"] += values["gap"] > 0
                    gates["p_below_01"] += values["p_adj"] < 0.01
                    for key, value in values.items():
                        series.setdefault(key, []).append(value)
                entry[tag + "_spread"] = {}
                for key, row in series.items():
                    mean = sum(row) / len(row)
                    entry[tag + "_spread"][key] = {
                        "mean": mean, "sd": math.sqrt(sum((v - mean) ** 2 for v in row) / len(row)),
                        "min": min(row), "max": max(row)}
                entry[tag + "_gates"] = {"seed_pairs": spread, **gates}
                print(loader, name, tag, "done", file=sys.stderr, flush=True)
            result[f"{loader}/{name}"] = entry
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "counts.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
