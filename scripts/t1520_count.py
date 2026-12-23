"""T1520: recount of T122 from the plan. Usage: t1520_count.py DL"""
import math
import random
import re
import sys
from collections import Counter

DRAWS = 200
SEED = 1


def clean(text, braced):
    text = re.sub(r"<!.*?>", "", text)
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"<[%$]>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"@\d+;", "", text)
    text = re.sub(r"[{}]", "", text) if braced else re.sub(r"\{[^}]*\}", "", text)
    words = (re.sub(r"[^a-z]", "", w) for w in re.split(r"[.,\s]+", text))
    return [w for w in words if w]


def b_pages(path, braced):
    pages, lines = [], None
    with open(path, encoding="utf-8", errors="replace") as handle:
        for row in handle:
            if row.startswith("#"):
                continue
            head = re.match(r"<(f\w+)>\s+<!(.*)>", row)
            if head:
                lines = [] if "$L=B" in head.group(2) else None
                if lines is not None:
                    pages.append(lines)
                continue
            locus = re.match(r"<f\w+\.\w+,.P\w>\s+(.*)", row)
            if locus and lines is not None:
                words = clean(locus.group(1), braced)
                if words:
                    lines.append(words)
    return pages


def adjusted(line, composite=False):
    word = line[-1]
    size = len(re.sub(r"c[tkpf]h|ch|sh", "C", word)) if composite else len(word)
    return word[-1] in "mg" or size <= 2


def information(pairs):
    n = len(pairs)
    joint = Counter(pairs)
    left = Counter(a for a, _ in pairs)
    right = Counter(b for _, b in pairs)
    return sum(c / n * math.log2(c * n / (left[a] * right[b])) for (a, b), c in joint.items())


def excess(pairs):
    symbols = [(a[-1], b[0]) for a, b in pairs]
    observed = information(symbols)
    lefts = [a for a, _ in symbols]
    rights = [b for _, b in symbols]
    rng = random.Random(SEED)
    null = []
    for _ in range(DRAWS):
        rng.shuffle(rights)
        null.append(information(list(zip(lefts, rights))))
    mean = sum(null) / DRAWS
    sd = math.sqrt(sum((x - mean) ** 2 for x in null) / (DRAWS - 1))
    return observed - mean, sd


def across(pages, keep):
    return [(up[-1], down[0]) for page in pages for up, down in zip(page, page[1:]) if keep(up, down)]


def kept(pairs, base, base_sd):
    value, sd = excess(pairs)
    share = value / base
    se_unit = math.hypot(sd / base, value * base_sd / base ** 2) / math.sqrt(DRAWS)
    se_root = se_unit * math.sqrt(DRAWS)
    return share, se_unit, se_root, value


def main():
    path = sys.argv[1] + "/ivtff/ZL3b-n.txt"
    for braced in (False, True):
        pages = b_pages(path, braced)
        within = [p for page in pages for line in page for p in zip(line, line[1:])]
        base, base_sd = excess(within)
        print(f"loader={'braced' if braced else 'logged'} b_pages={len(pages)} "
              f"b_lines={sum(map(len, pages))} within_pairs={len(within)} within_excess={base:.6f}")
        cuts = {
            "all": across(pages, lambda u, d: True),
            "cut": across(pages, lambda u, d: not adjusted(u)),
            "cut_repaired": across([[ln for ln in pg if not adjusted(ln)] for pg in pages],
                                   lambda u, d: True),
            "cut_either": across(pages, lambda u, d: not (adjusted(u) or adjusted(d))),
            "cut_composite": across(pages, lambda u, d: not adjusted(u, True)),
        }
        for name, pairs in cuts.items():
            share, se_unit, se_root, value = kept(pairs, base, base_sd)
            print(f"  {name}: pairs={len(pairs)} excess={value:.6f} kept={100 * share:.2f}% "
                  f"se={100 * se_unit:.3f}pp sd_root={100 * se_root:.3f}pp")


main()
