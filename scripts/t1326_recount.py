"""Recount of T332 under the reviewed code's conventions, with one-at-a-time effects of the first-pass readings.

Usage: t1326_recount.py ZL3b-n.txt OUT_DIR
"""
import csv
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

DRAWS = 5000
TARGET_DRAWS = 500
SEED = 1326
GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")

REVIEWED = dict(para_at_close=False, rosettes=False, mid_drops_last=False, deranged=False,
                drop_apostrophe=False, break_at_column=False, keep_empty=False)


def words_of(text, rule):
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    if rule["break_at_column"]:
        text = text.replace("<~>", ".")
    text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text))
    if rule["drop_apostrophe"]:
        text = text.replace("'", "")
    return [w for w in re.split(r"[.,]", text.strip()) if re.fullmatch("[a-z]+", w)]


def paragraphs(source, rule):
    lang, paras, current, current_page = {}, [], None, None
    for raw in source.read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\w+)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        locus = re.match(r"<(f\w+)\.\d+,([@+*=~&])P\w?>\s*(.*)", raw)
        if not locus:
            continue
        page, mark, body = locus.groups()
        if page not in lang or not (rule["rosettes"] or re.fullmatch(r"f\d+[rv]\d?", page)):
            continue
        words = words_of(body, rule)
        if not words and not rule["keep_empty"]:
            continue
        opens = "<%>" in body
        if not rule["para_at_close"]:
            opens = opens or mark == "@" or page != current_page
        if opens or current is None:
            current, current_page = (lang[page], []), page
            paras.append(current)
        current[1].append([tuple(GLYPH.findall(w)) for w in words])
        if rule["para_at_close"] and "<$>" in body:
            current = None
    return paras


def build(source, rule):
    paras = paragraphs(source, rule)
    pairs, openings = [], 0
    for language in "AB":
        own = [lines for lang, lines in paras if lang == language]
        end = -1 if rule["mid_drops_last"] else None
        vocabulary = {w for lines in own for line in lines for w in line[1:end]}
        for number, lines in enumerate(own):
            for i in range(len(lines) - 1):
                if not lines[i] or not lines[i + 1]:
                    continue
                openings += 1
                word = lines[i + 1][0]
                if len(word) >= 2 and word not in vocabulary and word[1:] in vocabulary:
                    pairs.append((lines[i][-1][-1], word, (language, number, i + 1 == len(lines) - 1)))
    return pairs, openings, len(paras)


def mi(pairs):
    n = len(pairs)
    joint = Counter(pairs)
    left = Counter(a for a, _ in pairs)
    right = Counter(b for _, b in pairs)
    return sum(c / n * math.log2(c * n / (left[a] * right[b])) for (a, b), c in joint.items())


def score(pairs, cut, rule, draws, seed):
    ends = [p[0] for p in pairs]
    starts = [p[1][cut] for p in pairs]
    groups = {}
    for slot, p in enumerate(pairs):
        groups.setdefault(p[2], []).append(slot)
    rng = random.Random(seed)
    observed = mi(list(zip(ends, starts)))
    values = []
    for _ in range(draws):
        shuffled = list(starts)
        for members in groups.values():
            while True:
                order = members[:]
                rng.shuffle(order)
                if not rule["deranged"] or len(members) < 2 or all(i != j for i, j in zip(members, order)):
                    break
            for slot, pick in zip(members, order):
                shuffled[slot] = starts[pick]
        values.append(mi(list(zip(ends, shuffled))))
    mean = sum(values) / draws
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / draws)
    return observed, mean, sd, (observed - mean) / sd


def table(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(path.name)
    print(path.read_text())


def main():
    source, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)

    pairs, openings, paras = build(source, REVIEWED)
    stripped = score(pairs, 1, REVIEWED, DRAWS, SEED)
    whole = score(pairs, 0, REVIEWED, DRAWS, SEED)

    strata = Counter(p[2] for p in pairs)
    counts = [["paragraphs", paras], ["openings", openings], ["pairs", len(pairs)],
              ["pairs_A", sum(p[2][0] == "A" for p in pairs)], ["pairs_B", sum(p[2][0] == "B" for p in pairs)],
              ["strata", len(strata)], ["pairs_alone_in_stratum", sum(c == 1 for c in strata.values())]]
    for name, (observed, mean, sd, z) in (("stripped", stripped), ("whole", whole)):
        counts += [[f"mi_{name}", f"{observed:.6f}"], [f"null_mean_{name}", f"{mean:.6f}"],
                   [f"null_sd_{name}", f"{sd:.6f}"], [f"z_{name}", f"{z:.4f}"], [f"oe_{name}", f"{observed / mean:.4f}"]]
    table(out / "counts.csv", ["name", "value"], counts)

    checks = []

    def exact(name, target, got, where):
        checks.append([name, target, got, 0, "yes", "yes" if got == target else "no", "", where])

    exact("pairs", 553, len(pairs), "results/t332.md:13;F356")
    exact("openings", 3311, openings, "F356")
    for name, target, z in (("z_stripped", -0.59, stripped[3]), ("z_whole", -0.39, whole[3])):
        own = math.sqrt((1 + z * z / 2) / DRAWS)
        tolerance = 4 * math.sqrt(own**2 + own**2 * DRAWS / TARGET_DRAWS) + 0.005
        gap = abs(z - target)
        checks.append([name, target, f"{z:.3f}", f"{tolerance:.3f}", "yes", "yes" if gap <= tolerance else "no",
                       "yes" if gap <= 3 * own else "no", "results/t332.md:13;F356"])
    exact("call", "refuted", "refuted" if stripped[3] < 3 else "supported", "results/t332.md:16;F356")
    for line in (7, 8, 9, 10, 11, 12):
        checks.append([f"control_row_line_{line}", "", "not run", "", "no", "out of scope", "", f"results/t332.md:{line}"])
    table(out / "checks.csv",
          ["name", "T332", "recount", "tolerance", "deciding", "pass", "pass_3se", "source"], checks)

    steps = [
        ("para_at_close", "paragraph boundary", "<%>, an @ locus or a new page starts one; <$> is ignored",
         "<%> to <$>"),
        ("rosettes", "fRos pages", "left out by the page-name pattern", "kept"),
        ("mid_drops_last", "mid-line vocabulary", "every word after the first, line-final included",
         "words at neither end"),
        ("deranged", "without self pairs", "plain shuffle within stratum; the check never fires across lines",
         "no pair left in place"),
        ("drop_apostrophe", "apostrophe", "word dropped", "mark removed, word kept"),
        ("break_at_column", "<~> column break", "removed, words joined", "breaks words"),
        ("keep_empty", "line with no readable word", "line removed, neighbors joined", "openings beside it skipped"),
    ]
    rows = [["none (reviewed convention)", "", "", len(pairs), openings, f"{stripped[3]:.3f}", f"{whole[3]:.3f}"]]
    for key, step, reviewed, first in steps:
        rule = dict(REVIEWED, **{key: True})
        p, n, _ = build(source, rule)
        rows.append([step, reviewed, first, len(p), n,
                     f"{score(p, 1, rule, DRAWS, SEED)[3]:.3f}", f"{score(p, 0, rule, DRAWS, SEED)[3]:.3f}"])
    for step, reviewed, first in (
            ("locus types", "every type starting with P, title lines included", "same"),
            ("uncertain readings", "[x:y] reads x, {x} reads x, a word with ? or @nnn; is dropped", "same"),
            ("glyph units", "cth ckh cph cfh ch sh, otherwise one letter", "same"),
            ("vocabulary scope", "one mid-line vocabulary per language", "same"),
            ("last glyph of line i", "taken from the last readable word", "same"),
            ("one-pair strata", "kept, never moved", "same"),
            ("pooled statistic", "one MI over A and B pairs together", "same"),
            ("seed and spread", "seed 5, population standard deviation", "seed 1326, sample standard deviation")):
        rows.append([step, reviewed, first, "", "", "", ""])
    table(out / "unstated.csv",
          ["step", "reviewed_convention", "first_pass_reading", "pairs", "openings", "z_stripped", "z_whole"], rows)

    table(out / "exploratory.csv", ["name", "value"],
          [[f"z_{name}_500_draws_seed_5", f"{score(pairs, cut, REVIEWED, TARGET_DRAWS, 5)[3]:.4f}"]
           for name, cut in (("stripped", 1), ("whole", 0))])


main()
