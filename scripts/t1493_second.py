"""Recount of T274 under the reviewed code's convention, with each unstated step also reverted alone.

usage: t1493_second.py DL_DIR OUT_DIR
"""
import csv
import math
import random
import re
import sys
from collections import Counter
from operator import itemgetter
from pathlib import Path
from statistics import fmean, median, stdev

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1493_recount import HEADER, LOCUS, bootstrap_se, clean, groupings, ratios, word_parts  # noqa: E402

DRAWS, T274_DRAWS, T253_DRAWS = 2000, 30, 20
NAMES = ["all", "quire", "hand", "section", "quire_section", "runs4"]
T274 = dict(zip(NAMES, [5.81, 3.89, 4.86, 4.12, 3.96, 3.64]))
NUMBERED = re.compile(r"f\d+[rv]\d?")
SIZES = {
    "first": {"glyph": 15, "first": 8, "last": 8, "start": 10, "end": 10, "word": 20},
    "code": {"glyph": 14, "first": 8, "last": 6, "start": 8, "end": 8, "word": 10},
}
CODE = {"markup": "code", "pages": "numbered", "mean": "group", "glyph": "word", "sizes": "code"}
FIRST = {"markup": "first", "pages": "all", "mean": "pooled", "glyph": "page", "sizes": "first"}


def split_words(text, markup):
    if markup == "first":
        text = clean(text)
    else:
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text))
    return [w for w in re.split(r"[.,]", text.strip()) if re.fullmatch(r"[a-z]+", w)]


def load(path, choice):
    pages = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if m := HEADER.match(line):
            pages[m[1]] = {"name": m[1], "tags": dict(re.findall(r"\$(\w)=(\w+)", m[2])), "words": []}
        elif (m := LOCUS.match(line)) and m[2] == "P":
            pages[m[1]]["words"] += split_words(m[3], choice["markup"])
    return [p for p in pages.values()
            if p["tags"].get("L") == "B" and len(p["words"]) >= 30
            and (choice["pages"] == "all" or NUMBERED.fullmatch(p["name"]))]


class Table:
    """Per distinct word, every feature's value as an integer over a common scale, packed."""

    def __init__(self, pages, choice):
        words = [w for p in pages for w in p["words"]]
        parts = {w: word_parts(w) for w in words}
        self.feats = []
        for family, top in SIZES[choice["sizes"]].items():
            counts = Counter(x for w in words for x in parts[w][family])
            self.feats += [(family, x) for x, _ in counts.most_common(top)]
        self.feats.append(("length", ""))
        per_word = choice["glyph"] == "word"
        self.scale = math.lcm(*{len(p["glyph"]) for p in parts.values()}) if per_word else 1
        self.by_glyphs = [f == "glyph" and not per_word for f, _ in self.feats]
        self.scales = [self.scale if f == "glyph" else 1 for f, _ in self.feats]
        self.packed = {}
        for w, p in parts.items():
            n = len(p["glyph"])
            v = [n if f == "length" else p[f].count(x) * self.scale // n if f == "glyph" and per_word
                 else p[f].count(x) for f, x in self.feats] + [n]
            self.packed[w] = int.from_bytes(b"".join(x.to_bytes(8, "little") for x in v), "little")
        self.slots = len(self.feats) + 1

    def columns(self, dealt):
        rows = (memoryview(sum(ws).to_bytes(8 * self.slots, sys.byteorder)).cast("Q") for ws in dealt)
        return list(zip(*rows))


def run(pages, table, labels, draws, seed, mean):
    """Observed variances and one column of permuted variances per feature."""
    rng = random.Random(seed)
    words = [[table.packed[w] for w in p["words"]] for p in pages]
    sizes = [len(w) for w in words]
    groups = {}
    for i, label in enumerate(labels):
        groups.setdefault(label, []).append(i)
    start = table.columns(words)
    dens = [start[-1] if g else sizes for g in table.by_glyphs]
    centers = list(groups.values()) if mean == "group" else [range(len(pages))]
    # sum of squared group totals over group weights: dealing words within a group leaves it unchanged
    fixed = [sum(sum(nums[i] for i in c) ** 2 / sum(den[i] for i in c) for c in centers)
             for nums, den in zip(start, dens)]

    def variances(dealt):
        columns = table.columns(dealt)
        now = [columns[-1] if g else sizes for g in table.by_glyphs]
        return [(sum(n * n / d for n, d in zip(nums, den)) - f) / sum(den) / s ** 2
                for nums, den, f, s in zip(columns, now, fixed, table.scales)]

    observed = variances(words)
    samples = []
    for _ in range(draws):
        dealt = list(words)
        for members in groups.values():
            pool = [w for i in members for w in words[i]]
            rng.shuffle(pool)
            at = 0
            for i in members:
                dealt[i] = pool[at:at + sizes[i]]
                at += sizes[i]
        samples.append(variances(dealt))
    return observed, list(zip(*samples))


def medians(pages, choice, draws, seed, shift=0):
    table = Table(pages, choice)
    groups = groupings(pages)
    groups["runs4"] = [(i + shift) // 4 for i in range(len(pages))]
    out = {}
    for name in NAMES:
        observed, columns = run(pages, table, groups[name], draws, seed(name), choice["mean"])
        values = ratios(observed, [fmean(c) for c in columns])
        out[name] = (median(values), values, observed, columns, len(set(groups[name])))
    return table, out


def write(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    dl, out = Path(sys.argv[1]), Path(sys.argv[2])
    zl = dl / "ivtff" / "ZL3b-n.txt"
    out.mkdir(parents=True, exist_ok=True)
    pages = load(zl, CODE)
    words = sum(len(p["words"]) for p in pages)

    # T274's own draws: a fresh Random(1) and 30 shuffles for each grouping
    table, replay = medians(pages, CODE, T274_DRAWS, lambda _: 1)
    write(out / "replay.csv", ["grouping", "t274", "replay_30_draws_seed_1"],
          [[n, f"{T274[n]:.2f}", f"{replay[n][0]:.4f}"] for n in NAMES])

    table, own = medians(pages, CODE, DRAWS, lambda n: f"t1493-code-{n}")
    print(f"pages {len(pages)} words {words} features {len(table.feats)}", flush=True)
    checks = [["B pages", 82, len(pages), "exact", "pass" if len(pages) == 82 else "FAIL"]]
    summary = []
    e = table.feats.index(("glyph", "e"))
    top = max(range(len(table.feats)), key=own["all"][1].__getitem__)

    def check(name, target, value, se, half, target_draws=T274_DRAWS):
        se_target = se * math.sqrt(DRAWS / target_draws)
        tol = 4 * math.hypot(se_target, se) + half
        checks.append([name, target, f"{value:.4f}", f"{tol:.4f}", "pass" if abs(value - target) <= tol else "FAIL"])

    for n in NAMES:
        value, _, observed, columns, n_groups = own[n]
        se = bootstrap_se(observed, columns, f"t1493-boot-code-{n}")
        summary.append([n, len(pages), n_groups, f"{value:.4f}", f"{se:.4f}", DRAWS])
        check(f"Voynich B median, {n}", T274[n], value, se, .005)
        if n == "all":
            check("T253 B row median (not deciding)", 5.8, value, se, .05, T253_DRAWS)
            rng = random.Random("t1493-boot-e")
            boots = [observed[e] / fmean(rng.choices(columns[e], k=DRAWS)) for _ in range(1000)]
            check("T253 B row glyph e (not deciding)", 14.3, own[n][1][e], stdev(boots), .05, T253_DRAWS)

    _, _, observed, columns, _ = own["all"]
    rng = random.Random("t1493-top")
    e_tops = 0
    for _ in range(1000):
        pick = itemgetter(*rng.choices(range(DRAWS), k=T253_DRAWS))
        values = ratios(observed, [fmean(pick(c)) for c in columns])
        e_tops += values[e] == max(values)
    family, x = table.feats[top]
    checks.append(["T253 B row most variable feature (not deciding)", "glyph e",
                   f"{family} {x}; glyph e tops {e_tops / 10:.1f}% of 20-draw resamples", "exact",
                   "pass" if top == e else "FAIL"])
    for row, name in (("T250 model", "1.23/1.05/1.05/1.05/1.04/1.01"),
                      ("T273 memory model", "2.82/2.78/2.73/2.66/2.73/2.39")):
        checks.append([f"{row} row", name, "not recounted", "taken as printed", "not checked"])

    write(out / "medians.csv", ["grouping", "pages", "groups", "median", "se", "draws"], summary)
    write(out / "features.csv", ["family", "feature", *NAMES],
          [[f, x, *(f"{own[n][1][i]:.4f}" for n in NAMES)] for i, (f, x) in enumerate(table.feats)])
    write(out / "checks.csv", ["name", "t274", "recount", "tolerance", "pass"], checks)

    base = own["all"][0]
    write(out / "reading.csv", ["grouping", "median", "drop_from_all", "drop_of_excess_over_1"],
          [[n, f"{own[n][0]:.4f}", f"{1 - own[n][0] / base:.3f}", f"{(base - own[n][0]) / (base - 1):.3f}"]
           for n in NAMES[1:]])
    rows = []
    for shift in range(4):
        _, r = medians(pages, CODE, DRAWS, lambda n: f"t1493-shift-{n}", shift)
        rows.append([shift, r["runs4"][4], f"{r['runs4'][0]:.4f}"])
        print("shift", *rows[-1], flush=True)
    write(out / "runs4_shift.csv", ["first_block_shortened_by", "blocks", "median"], rows)

    at = [p["name"] for p in pages]
    write(out / "blocks.csv", ["block", "quires", "pages"],
          [[i // 4, "/".join(dict.fromkeys(p["tags"]["Q"] for p in pages[i:i + 4])), " ".join(at[i:i + 4])]
           for i in range(0, len(pages), 4)])

    rows = [["code convention", len(pages), words, *(f"{own[n][0]:.2f}" for n in NAMES)]]
    for step in CODE:
        choice = dict(CODE, **{step: FIRST[step]})
        p = load(zl, choice)
        _, r = medians(p, choice, DRAWS, lambda n: f"t1493-code-{n}")
        rows.append([f"first-pass {step}", len(p), sum(len(q["words"]) for q in p),
                     *(f"{r[n][0]:.2f}" for n in NAMES)])
        print(*rows[-1], flush=True)
    write(out / "step_effects.csv", ["variant", "pages", "words", *NAMES], rows)


if __name__ == "__main__":
    main()
