"""Account for first and last word length by disjoint EVA glyph spans."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from functools import lru_cache
from io import StringIO
from math import isclose
from pathlib import Path
from random import Random
from statistics import fmean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t409_label_closers as ends
import t419b_paradigms as units
import t667_length as prior
import t704_first as first
from t704_first import lines, row, table

ROOT = Path(__file__).resolve().parents[1] / "results"
POS = {"Final": -1, "First": 0}
PARTS = ("First-glyph", "Core", "Closer", "Total")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def selections(blocks):
    actual = {"Final": [], "First": []}
    for page, block, vocab in blocks:
        flags = [lines.boundary(block, i, vocab) for i in range(len(block))]
        for i, (_, words) in enumerate(block):
            w = words[bool(flags[i][1]):]
            if not w or not w[-1]:
                continue
            if i+1 == len(block) or flags[i+1][0]:
                target = "Final"
            else:
                if not w[0] or flags[i+1][1] or not block[i+1][1] or not block[i+1][1][0]:
                    continue
                target = "First"
            readable = tuple(x for x in w if x)
            if len(readable) >= 4:
                actual[target].append((page, readable))
    return actual


def baseline(repo, dl, fault):
    prior.fixtures(None)
    first.fixture("")
    samples = first.reproduce(repo, dl)
    with redirect_stdout(StringIO()) as log:
        first.report(samples)
    check(log.getvalue() == (ROOT / "t704/tables.md").read_text(), "T704 comparison changed")
    saved = set((ROOT / "t667/tables.md").read_text().splitlines())
    result = {}
    for key, blocks in lines.voynich(repo, dl):
        records, sd = samples[key]
        data = selections(blocks)
        _, final, _ = lines.collect(blocks, False)
        for label, index in POS.items():
            lengths = [(page, tuple(len(lines.glyphs(w)) for w in words)) for page, words in data[label]]
            reference = first.adjust(records, "i")[0] if label == "First" else [r[:2] for r in final]
            if fault == "sample":
                lengths.pop()
            check(lengths == reference, f"{key} {label} word lengths")
            d = [prior.old.d(w, sd, index) for _, w in lengths]
            a, lo, hi = prior.old.page_ci([p for p, _ in lengths], d)
            check(f"| {key} | {label} | {len(d)} | {a:+.5f} | {lo:+.5f} | {hi:+.5f} |" in saved,
                  "standardized contrast changed")
        result[key] = data
    check(len(result) == 6, "reading set changed")
    return result


@lru_cache(maxsize=None)
def parts(word, single=False):
    glyphs = tuple(lines.glyphs(word))
    check(glyphs and "".join(glyphs) == word, "glyph loss")
    rest = glyphs[1:]
    if single:
        end = int(bool(rest) and rest[-1] in ends.CLOSE)
        core, closer = (rest[:-1], rest[-1:]) if end else (rest, ())
    else:
        middle, ending = units.split_voy(rest)
        core = tuple(lines.glyphs(middle))
        closer = () if ending == "-" else tuple(lines.glyphs(ending))
    check(glyphs[:1]+core+closer == glyphs, "overlapping spans")
    check(bool(closer) == (bool(rest) and rest[-1] in ends.CLOSE), "closing sets differ")
    return glyphs[0], core, (1, len(core), len(closer), len(glyphs))


def contrast(words, pos, variant="Main"):
    rest = words[1:] if pos == 0 else words[:-1]
    if variant == "Long":
        rest = [w for w in rest if parts(w)[2][-1] >= 3]
        if not rest or parts(words[pos])[2][-1] < 3:
            return None
    value = lambda w: parts(w, variant == "T409")[2]
    change = tuple(a-fmean(b) for a, b in zip(value(words[pos]), zip(*(value(w) for w in rest)), strict=True))
    check(isclose(sum(change[:3]), change[-1], abs_tol=1e-12), "part excess mismatch")
    return change


def interval(records, fault=""):
    pages = {}
    for page, values in records:
        pages.setdefault(page, []).append(values)
    totals = np.array([np.sum(x, axis=0) for x in pages.values()])
    n = np.array([len(x) for x in pages.values()])
    rng = Random(715)
    draws = np.array([rng.choices(range(len(n)), k=len(n)) for _ in range(2000)])
    boot = totals[draws].sum(axis=1)/n[draws].sum(axis=1)[:, None]
    if fault == "page":
        boot[0] *= 0
    groups = list(pages.values())
    check(np.allclose(boot[0], np.mean([x for i in draws[0] for x in groups[i]], axis=0),
                      rtol=0, atol=1e-12), "page weighting")
    bounds = np.percentile(boot, [2.5, 97.5], axis=0)
    return list(zip(totals.sum(axis=0)/n.sum(), *bounds))


def carries(triple, total):
    value, lo, hi = triple
    return total > 0 and value/total > .5 and not lo <= 0 <= hi


def matched(data, label, fault=""):
    pos = POS[label]
    donors = defaultdict(Counter)
    for group, records in data.items():
        for i, (_, words) in enumerate(records):
            for j, w in enumerate(words):
                if group == label and j == pos % len(words):
                    continue
                _, core, lengths = parts(w)
                if core:
                    donors[core][group, i, lengths[-1]] += 1
    result = []
    for i, (page, words) in enumerate(data[label]):
        _, core, lengths = parts(words[pos])
        if not core:
            continue
        counts = [(size, n) for (group, line, size), n in donors[core].items()
                  if (group, line) != (label, i) or fault == "donor"]
        if not counts:
            continue
        avg = sum(size*n for size, n in counts)/sum(n for _, n in counts)
        result.append((page, (contrast(words, pos)[-1], lengths[-1]-avg)))
    return result


def fixture(fault):
    check(ends.CLOSE == set("ynrlmsg"), "T409 definition")
    for w, lengths in [("y", (1, 0, 0, 1)), ("ain", (1, 0, 2, 3)), ("ch", (1, 0, 0, 1)),
                       ("cthe", (1, 1, 0, 2)), ("chdaiin", (1, 1, 4, 6)), ("toy", (1, 1, 1, 3))]:
        check(parts(w, fault == "suffix")[2] == lengths, "suffix fixture")
    for word, expected in (("qaain", 2), ("qeeeey", 1)):
        example = [("p", (word, "qay", "qay")), ("p", (word, "qay")), ("r", (word, "qay"))]
        stats = interval([(p, contrast(w, 0)) for p, w in example], fault)
        check([j for j in range(3) if carries(stats[j], stats[-1][0])] == [expected], "plant attribution")
    check(not carries((1, .1, 2), 2) and not carries((1.1, 0, 2), 2), "strict rule")
    check(matched({"First": [("p", ("qay", "tay")), ("r", ("oey", "toy"))]}, "First", fault) == [],
          "own-line donor")
    check(matched({"First": [("p", ("qay", "toy"))], "Final": [("r", ("to", "qaain"))]},
                  "First") == [("p", (0., -2.))], "matched spelling")
    samples = interval([("a", (2.,)), ("b", (-1.,)), ("b", (-1.,))])
    check(samples[0][0] == 0., "line weighting")


def fmt(x):
    return "—" if x is None else f"{x:+.6f}"


def ratio(a, b):
    return f"{a/b:.2%}" if abs(b) > 1e-12 else "—"


def report(data):
    print("# Length contrasts in EVA glyphs")
    print("\nT667 and T704 reproduced. Shares are signed. Intervals resample whole pages.")
    detail, composition, shorts, types, same = [], [], [], [], []
    for key, samples in data.items():
        for label, pos in POS.items():
            sample = samples[label]
            for variant in ("Main", "Long", "T409"):
                rows = [(p, delta) for p, w in sample if (delta := contrast(w, pos, variant)) is not None]
                stats = interval(rows)
                total = stats[-1][0]
                check(isclose(sum(s[0] for s in stats[:3]), total, abs_tol=1e-12), "mean reconstruction")
                for k, triple in enumerate(stats):
                    rule = "—" if k == 3 else ("yes" if carries(triple, total) else "no")
                    detail.append((key, label, variant, len(rows), PARTS[k], *map(fmt, triple),
                                   ratio(triple[0], total), rule))
                if variant == "Main":
                    original = total

            subset = matched(samples, label)
            base, match = interval(subset)
            same.append((key, label, len(subset), len(sample), fmt(base[0]), *map(fmt, match),
                         ratio(match[0], base[0])))

            top = Counter(w[pos] for _, w in sample)
            for word, n in sorted(top.items(), key=lambda t: (-t[1], t[0]))[:10]:
                types.append((key, label, word, n, f"{n/len(sample):.2%}"))

            groups = defaultdict(list)
            others = Counter()
            for p, w in sample:
                target = w[pos]
                g, _, lengths = parts(target)
                change = contrast(w, pos)
                groups["y/t" if g in ("y", "t") else "Other"].append((p, change))
                groups[min(3, lengths[-1])].append((p, change))
                for j, word in enumerate(w):
                    if j != pos % len(w):
                        others[min(3, parts(word)[2][-1])] += 1
            for categories in (("y/t", "Other"), (1, 2, 3)):
                recovered = 0.
                for cat in categories:
                    group = groups[cat]
                    if group:
                        means = [fmean(v[j] for _, v in group) for j in range(4)]
                        contribution = means[-1]*len(group)/len(sample)
                    else:
                        means, contribution = [None]*4, 0.
                    recovered += contribution
                    if isinstance(cat, str):
                        _, lo, hi = interval(group)[-1]
                        composition.append((key, label, cat, len(group), f"{len(group)/len(sample):.2%}",
                                            *map(fmt, means[1:]), fmt(lo), fmt(hi),
                                            fmt(contribution), ratio(contribution, original)))
                    else:
                        shorts.append((key, label, "3+" if cat == 3 else cat, len(group),
                                       f"{len(group)/len(sample):.2%}", others[cat],
                                       f"{others[cat]/sum(others.values()):.2%}",
                                       *map(fmt, means[1:]), fmt(contribution)))
                check(isclose(original, recovered, abs_tol=1e-12), "partition contributions")
    for title, header, records in (
            ("Word parts", "Reading Target Variant Lines Part Excess Low High Share Carries", detail),
            ("Composition", "Reading Target Initial Lines Fraction Core Closer Total Low High Contribution Share", composition),
            ("Short targets", "Reading Target Glyphs Targets Fraction Others Other-fraction Core Closer Total Contribution", shorts),
            ("Matched nonempty cores", "Reading Target Matched All Original Matched-gap Low High Remaining", same),
            ("Common target words", "Reading Target Word Count Fraction", types)):
        table(title, header)
        for record in records:
            row(*record)


if __name__ == "__main__":
    fault = next((v[9:] for v in sys.argv if v.startswith("--mutate=")), "")
    fixture(fault)
    if sys.argv[5] == "fixture":
        sys.exit(0)
    data = baseline(Path(sys.argv[1]), Path(sys.argv[4]), fault)
    if sys.argv[5] == "score":
        report(data)
    elif sys.argv[5] != "control":
        raise ValueError("unknown mode")
