"""T1520: recount of T122 under the reviewed code's conventions. Usage: t1520_recount.py DL OUT"""
import csv
import math
import random
import re
import sys
from collections import Counter

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")

# the reviewed code's convention, then the plan's first choice for each step
REVIEWED = dict(fros=False, strip=False, tilde_breaks=False, glyphs=True, short_glyphs=True,
                shuffles=5, sample=True, cut="upper", braced=False)
PLAN = dict(fros=True, strip=True, tilde_breaks=True, glyphs=False, short_glyphs=False,
            shuffles=200, sample=False)
STEPS = [
    ("fros", "pages kept", "page names f<number> only, so fRos is left out", "every $L=B page"),
    ("strip", "words with a non-letter", "dropped whole", "non-letters deleted, word kept"),
    ("tilde_breaks", "<~> marker", "removed, joining its neighbors", "a word break"),
    ("glyphs", "symbol at a word edge", "glyph: cth ckh cph cfh ch sh count as one", "one EVA character"),
    ("short_glyphs", "1-2 glyph word", "counted in glyphs", "counted in EVA characters"),
    ("shuffles", "shuffles per excess", "5, seeds 0-4", "200, seed 1"),
    ("sample", "within-line baseline", "random sample as large as the across set, seed 1",
     "all within-line pairs"),
]


def clean(text, cfg):
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    if cfg["tilde_breaks"]:
        text = text.replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text) if cfg["braced"] else re.sub(r"<[^>]*>|\{[^}]*\}", "", text)
    if cfg["braced"]:
        text = re.sub(r"\{([^}]*)\}", r"\1", text)
    words = re.split(r"[.,\s]+", text)
    if cfg["strip"]:
        words = [re.sub(r"[^a-z]", "", w) for w in words]
    return [w for w in words if re.fullmatch(r"[a-z]+", w)]


def load(path, cfg):
    """Lines of Currier B paragraph text as (page, words)."""
    name = r"f\w+" if cfg["fros"] else r"f\d+[rv]\d?"
    language, lines = {}, []
    with open(path, encoding="utf-8") as handle:
        for row in handle:
            head = re.match(rf"<({name})>\s.*\$L=([AB])", row)
            if head:
                language[head[1]] = head[2]
                continue
            locus = re.match(rf"<({name})\.\d+,[@+*=~&]?P\w?>\s*(.*)", row)
            if locus and language.get(locus[1]) == "B":
                words = clean(locus[2].strip(), cfg)
                if words:
                    lines.append((locus[1], words))
    pages, last = [], None
    for page, words in lines:
        if page != last:
            pages.append([])
            last = page
        pages[-1].append(words)
    return pages


def information(pairs):
    n = len(pairs)
    left = Counter(a for a, _ in pairs)
    right = Counter(b for _, b in pairs)
    return sum(c / n * math.log2(c * n / (left[a] * right[b]))
               for (a, b), c in Counter(pairs).items())


def shuffled(pairs, rng, rights=None):
    rights = [b for _, b in pairs] if rights is None else rights
    rng.shuffle(rights)
    return information([(a, b) for (a, _), b in zip(pairs, rights)])


def excess(pairs, shuffles):
    if shuffles == 5:
        null = [shuffled(pairs, random.Random(s)) for s in range(5)]
    else:
        rng, rights = random.Random(1), [b for _, b in pairs]
        null = [shuffled(pairs, rng, rights) for _ in range(shuffles)]
    return information(pairs) - sum(null) / len(null)


def parts(pages, cfg):
    def split(word):
        return GLYPH.findall(word) if cfg["glyphs"] else list(word)

    def adjusted(line):
        word = line[-1]
        size = len(GLYPH.findall(word)) if cfg["short_glyphs"] else len(word)
        return split(word)[-1] in ("m", "g") or size <= 2

    def pair(a, b):
        return split(a)[-1], split(b)[0]

    within = [pair(a, b) for page in pages for line in page for a, b in zip(line, line[1:])]
    across = {}
    for name in ("all", "cut"):
        out = []
        for page in pages:
            rows = page
            if name == "cut" and cfg["cut"] == "repaired":
                rows = [line for line in page if not adjusted(line)]
            for up, down in zip(rows, rows[1:]):
                drop = name == "cut" and cfg["cut"] in ("upper", "either") and adjusted(up)
                drop = drop or (name == "cut" and cfg["cut"] == "either" and adjusted(down))
                if not drop:
                    out.append(pair(up[-1], down[0]))
        across[name] = out
    return within, across


def replay(path, cfg):
    pages = load(path, cfg)
    within, across = parts(pages, cfg)
    result = {"b_lines": sum(map(len, pages)), "b_pages": len(pages)}
    for name, pairs in across.items():
        base = random.Random(1).sample(within, len(pairs)) if cfg["sample"] else within
        result["n_" + name] = len(pairs)
        result["kept_" + name] = 100 * excess(pairs, cfg["shuffles"]) / excess(base, cfg["shuffles"])
    return result


def spread_of(values):
    mean = sum(values) / len(values)
    return mean, math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1))


def independent(pairs, within):
    """Kept share from draws T122 never made: 200 shuffles across, 200 within samples."""
    observed = information(pairs)
    null = [shuffled(pairs, random.Random(1000 + i)) for i in range(200)]
    null_mean, across_sd = spread_of(null)
    top = observed - null_mean
    bases, sds = [], []
    for seed in range(200):
        sample = random.Random(2000 + seed).sample(within, len(pairs))
        mean, sd = spread_of([shuffled(sample, random.Random(3000 + 20 * seed + i)) for i in range(20)])
        bases.append(information(sample) - mean)
        sds.append(sd)
    base, base_sample_sd = spread_of(bases)
    within_sd = sum(sds) / len(sds)

    def se(draws):
        return 100 * math.hypot(across_sd / base, top * within_sd / base ** 2) / math.sqrt(draws)

    # the reviewed statistic under 200 other choices of its one sampling seed
    top5 = excess(pairs, 5)
    seeds = [100 * top5 / excess(random.Random(s).sample(within, len(pairs)), 5) for s in range(200)]
    return {"kept": 100 * top / base, "se_target": se(5), "se_own": se(200),
            "sample_sd_pp": 100 * top * base_sample_sd / base ** 2,
            "seed_min": min(seeds), "seed_max": max(seeds)}


def main():
    path, out = sys.argv[1] + "/ivtff/ZL3b-n.txt", sys.argv[2]
    logged = replay(path, REVIEWED)
    braced = replay(path, {**REVIEWED, "braced": True})
    checks, notes = [], []

    def check(name, target, value, tolerance, passed, decides):
        checks.append([name, target, value, tolerance, "yes" if passed else "no", decides])

    for name, target, decides in (("n_all", 2385, "yes"), ("n_cut", 1681, "yes"),
                                  ("b_lines", 2467, "no")):
        check(name, target, logged[name], "exact", logged[name] == target, decides)
    for name, target, decides in (("kept_all", 6, "yes"), ("kept_cut", 3, "yes")):
        check(name + " replay", f"{target}%", f"{logged[name]:.2f}%", "printed digit",
              round(logged[name]) == target, decides)
    within, across = parts(load(path, REVIEWED), REVIEWED)
    for name, target in (("all", 6), ("cut", 3)):
        own = independent(across[name], within)
        limit = 4 * math.hypot(own["se_target"], own["se_own"]) + 0.5
        check(f"kept_{name} own draws", f"{target}%", f"{own['kept']:.2f}%", f"{limit:.2f}pp",
              abs(own["kept"] - target) <= limit, "yes")
        notes.append(f"kept_{name}: se_target={own['se_target']:.3f}pp se_own={own['se_own']:.3f}pp "
                     f"within_sample_sd={own['sample_sd_pp']:.3f}pp over 200 sampling seeds "
                     f"min={own['seed_min']:.2f}% max={own['seed_max']:.2f}%")
    check("call: kept_cut <= 20%", "yes", "yes" if logged["kept_cut"] <= 20 else "no", "exact",
          logged["kept_cut"] <= 20, "yes")
    for name, target in (("n_all", 2384), ("n_cut", 1687)):
        check(name + " braced", target, braced[name], "exact", braced[name] == target, "no")
    for name, target in (("kept_all", 7), ("kept_cut", 2)):
        check(name + " braced replay", f"{target}%", f"{braced[name]:.2f}%", "printed digit",
              round(braced[name]) == target, "no")

    with open(out + "/checks.csv", "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["name", "T122", "recount", "tolerance", "pass", "decides"])
        writer.writerows(checks)

    def cells(r):
        return [r["n_all"], r["n_cut"], f"{r['kept_all']:.2f}%", f"{r['kept_cut']:.2f}%"]

    with open(out + "/unstated.csv", "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["step", "reviewed_convention", "other_choice", "n_all", "n_cut",
                         "kept_all", "kept_cut"])
        writer.writerow(["none (reviewed convention)", "", ""] + cells(logged))
        for key, step, used, other in STEPS:
            writer.writerow([step, used, other] + cells(replay(path, {**REVIEWED, key: PLAN[key]})))
        for cut, other in (("repaired", "delete the lines, then pair the remaining neighbors"),
                           ("either", "drop a pair when either of its lines is adjusted")):
            writer.writerow(["what removing a line does", "drop the pair below an adjusted line", other]
                            + cells(replay(path, {**REVIEWED, "cut": cut})))
    print("\n".join(notes))
    print("failed:", [c[0] for c in checks if c[4] == "no"])


main()
