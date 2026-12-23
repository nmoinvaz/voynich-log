"""T1604 recount of T145: py t1604_recount.py DL OUT"""
import csv
import ctypes
import json
import os
import random
import re
import sys
from collections import Counter
from math import comb, sqrt

DRAWS = 200
SEED = 1604
NOTES = "89abcdefghjklmnopqrsABCDEFGHJKLMNOPQRS"


def lower_priority():
    if os.name == "nt":
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000)


def read_chants(dl):
    csv.field_size_limit(10**8)
    rows = []
    with open(os.path.join(dl, "cantus", "csv", "chant.csv"), encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if "7" in row["volpiano"]:
                rows.append((reader.line_num, row["id"], row["cantus_id"], row["volpiano"]))
    return rows


def first_notes(volpiano, keep_case=False):
    out = []
    for piece in re.split("7+", volpiano):
        note = next((c for c in piece if c in NOTES), None)
        if note:
            out.append(note if keep_case else note.lower())
    return "".join(out)


def chant_units(rows, min_lines=2, keep_case=False, distinct=None):
    seen = set()
    units = []
    for line, ident, cantus_id, volpiano in rows:
        notes = first_notes(volpiano, keep_case)
        if len(notes) < min_lines:
            continue
        if distinct:
            key = volpiano if distinct == "volpiano" else cantus_id
            if key in seen:
                continue
            seen.add(key)
        units.append((ident, notes))
    return units


def clean(text):
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*)[^\]]*\]", r"\1", text)
    return text.replace("{", "").replace("}", "")


def first_glyph(text, ligatures):
    hit = re.search(r"[a-z]", text)
    if not hit:
        return None
    if ligatures:
        lig = re.match(r"cth|ckh|cph|cfh|ch|sh", text[hit.start():])
        if lig:
            return lig.group()
    return hit.group()


def voynich_units(dl, ligatures=False, all_loci=False):
    language = {}
    pages = {}
    with open(os.path.join(dl, "ivtff", "ZL3b-n.txt"), encoding="utf-8", errors="replace") as f:
        for raw in f:
            head = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
            if head:
                hit = re.search(r"\$L=(\w)", head.group(2))
                language[head.group(1)] = hit.group(1) if hit else None
                continue
            locus = re.match(r"<(f\w+)\.\w+,.(.)[^>]*>\s+(.*)", raw)
            if not locus or not (all_loci or locus.group(2) == "P"):
                continue
            glyph = first_glyph(clean(locus.group(3)), ligatures)
            if glyph:
                pages.setdefault(locus.group(1), []).append(glyph)
    out = {}
    for lang in "AB":
        out[lang] = [(p, g) for p, g in pages.items() if language.get(p) == lang and len(g) >= 2]
    return out


def same_pairs(seq):
    return sum(a == b for a, b in zip(seq, seq[1:]))


def unit_distribution(counts):
    """arrangements of a multiset by number of equal adjacent pairs"""
    dist = {0: 1}
    length = 0
    for c in counts:
        new = {}
        for j, ways in dist.items():
            for blocks in range(1, min(c, length + 1) + 1):
                split = comb(c - 1, blocks - 1)
                for t in range(0, min(j, blocks) + 1):
                    gaps = comb(j, t) * comb(length + 1 - j, blocks - t)
                    if gaps:
                        k = j - t + c - blocks
                        new[k] = new.get(k, 0) + ways * split * gaps
        dist = new
        length += c
    total = sum(dist.values())
    return {k: v / total for k, v in dist.items()}


def exact_null(units, observed, floor=1e-18):
    """exact mean and P(shuffled same pairs <= observed), tails under floor trimmed"""
    cache = {}
    low, probs = 0, [1.0]
    mean = 0.0
    for _, seq in units:
        key = tuple(sorted(Counter(seq).values(), reverse=True))
        if key not in cache:
            cache[key] = unit_distribution(key)
        dist = cache[key]
        mean += sum(k * p for k, p in dist.items())
        new = [0.0] * (len(probs) + max(dist))
        for k, q in dist.items():
            for i, p in enumerate(probs):
                new[i + k] += p * q
        first = next(i for i, p in enumerate(new) if p > floor)
        last = next(i for i in range(len(new) - 1, -1, -1) if new[i] > floor)
        low, probs = low + first, new[first:last + 1]
    return mean, sum(p for i, p in enumerate(probs) if low + i <= observed)


def measure(units, draws=DRAWS, seed=SEED, exact=True):
    pairs = sum(len(s) - 1 for _, s in units)
    real = sum(same_pairs(s) for _, s in units)
    rng = random.Random(seed)
    lists = [list(s) for _, s in units]
    shares = []
    at_most = 0
    for _ in range(draws):
        total = 0
        for seq in lists:
            work = seq[:]
            rng.shuffle(work)
            total += same_pairs(work)
        shares.append(total / pairs)
        at_most += total <= real
    mean = sum(shares) / draws
    sd = sqrt(sum((x - mean) ** 2 for x in shares) / (draws - 1))
    out = {
        "units": len(units), "pairs": pairs, "real_pairs": real, "real": real / pairs,
        "shuffled": mean, "sd": sd, "se": sd / sqrt(draws), "ratio": real / pairs / mean,
        "hits": at_most, "p": (1 + at_most) / (draws + 1), "draws": draws,
    }
    if exact:
        exact_mean, exact_p = exact_null(units, real)
        out.update(exact_shuffled=exact_mean / pairs, exact_ratio=real / exact_mean,
                   exact_p=exact_p)
    return out


def main(dl, out):
    lower_priority()
    os.makedirs(out, exist_ok=True)
    rows = read_chants(dl)
    result = {"rows_with_7": len(rows), "texts": {}, "alternatives": {}}
    result["texts"]["chant"] = measure(chant_units(rows))
    for lang, units in voynich_units(dl).items():
        result["texts"][lang] = measure(units)
    for name, kwargs in (("min3", dict(min_lines=3)), ("distinct_volpiano", dict(distinct="volpiano")),
                         ("one_per_cantus_id", dict(distinct="cantus_id")),
                         ("keep_case", dict(keep_case=True))):
        units = chant_units(rows, **kwargs)
        result["alternatives"][name] = measure(units, exact=False)
    for name, kwargs in (("ligatures", dict(ligatures=True)), ("all_loci", dict(all_loci=True))):
        for lang, units in voynich_units(dl, **kwargs).items():
            result["alternatives"][name + "_" + lang] = measure(units, exact=False)
    with open(os.path.join(out, "blind.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    for group in ("texts", "alternatives"):
        for name, r in result[group].items():
            print(f"{name:22} units {r['units']:6} pairs {r['pairs']:7} real {100 * r['real']:.2f}% "
                  f"shuf {100 * r['shuffled']:.2f}% ratio {r['ratio']:.3f} p {r['p']:.3f}"
                  + (f" exact {100 * r['exact_shuffled']:.3f}% p {r['exact_p']:.4g}" if "exact_p" in r else ""))
    print("rows with 7:", len(rows))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
