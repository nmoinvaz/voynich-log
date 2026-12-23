"""Recount the ending-to-ending link against global and within-page partner shuffles."""
import math
import os
import random
import re
import sys
from collections import Counter

DRAWS = 200
SEED = 1318


def parse(path):
    """Return {section: [(page, [word or None])]} for paragraph lines."""
    out = {"A": [], "B": []}
    section = page = None
    for raw in open(path, encoding="utf-8", errors="replace"):
        head = re.match(r"<(f[0-9]+[rv][0-9]*)>\s+<!(.*?)>", raw)
        if head:
            page = head.group(1)
            found = re.search(r"\$L=([AB])", head.group(2))
            section = found.group(1) if found else None
            continue
        locus = re.match(r"<f[^.>]+\.[^,>]+,.P[^>]*>\s*(.*)", raw)
        if not locus or section is None:
            continue
        text = re.sub(r"<!.*?>", "", locus.group(1).strip()).replace("<->", ".")
        text = re.sub(r"<[%$~]>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"[{}']", "", text)
        words = [w if re.fullmatch("[a-z]+", w) else None
                 for w in re.split(r"[.,\s]+", text) if w]
        out[section].append((page, words))
    return out


def em_split(words):
    types = Counter(words)
    cuts = {w: list(range(1, len(w))) or [0] for w in types}
    pre, suf = Counter(), Counter()
    for w, n in types.items():
        for k in cuts[w]:
            pre[w[:k]] += n / len(cuts[w])
            suf[w[k:]] += n / len(cuts[w])
    for _ in range(50):
        new_pre, new_suf = Counter(), Counter()
        for w, n in types.items():
            p = [pre[w[:k]] * suf[w[k:]] for k in cuts[w]]
            total = sum(p)
            for k, v in zip(cuts[w], p):
                new_pre[w[:k]] += n * v / total
                new_suf[w[k:]] += n * v / total
        pre, suf = new_pre, new_suf
    split = {w: max(cuts[w], key=lambda k: pre[w[:k]] * suf[w[k:]]) for w in types}
    parts = {w: (w[:k], w[k:]) for w, k in split.items()}
    tops = []
    for side in (0, 1):
        count = Counter()
        for w, n in types.items():
            count[parts[w][side]] += n
        tops.append({s for s, _ in sorted(count.items(), key=lambda x: (-x[1], x[0]))[:40]})
    return {w: tuple(p if p in tops[i] else "*" for i, p in enumerate(parts[w])) for w in parts}


def near_copy(a, b):
    if a == b:
        return True
    if len(a) > len(b):
        a, b = b, a
    if len(b) - len(a) > 1:
        return False
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    if len(a) == len(b):
        return a[i + 1:] == b[i + 1:]
    return a[i:] == b[i + 1:]


def mi(xs, ys):
    n = len(xs)
    joint, left, right = Counter(zip(xs, ys)), Counter(xs), Counter(ys)
    return sum(c * math.log2(c * n / (left[x] * right[y])) for (x, y), c in sorted(joint.items())) / n


def excess(rows, by_page, rng):
    """rows = [(page, left, right)]; return real minus shuffled mean, and the SD of the draws."""
    xs = [r[1] for r in rows]
    ys = [r[2] for r in rows]
    groups = {}
    for i, r in enumerate(rows):
        groups.setdefault(r[0] if by_page else "", []).append(i)
    draws = []
    for _ in range(DRAWS):
        new = ys[:]
        for idx in groups.values():
            vals = [ys[i] for i in idx]
            rng.shuffle(vals)
            for i, v in zip(idx, vals):
                new[i] = v
        draws.append(mi(xs, new))
    mean = sum(draws) / DRAWS
    sd = math.sqrt(sum((d - mean) ** 2 for d in draws) / (DRAWS - 1))
    return mi(xs, ys), mean, mi(xs, ys) - mean, sd


def measure(words, pairs, parts, offset):
    """words = [(page, word)], pairs = [(page, word, word)] already without near-copies."""
    within = [(p, *parts[w]) for p, w in words]
    across = [(p, parts[a][1], parts[b][1]) for p, a, b in pairs]
    result = {}
    for i, (name, by_page) in enumerate((("global", False), ("page", True))):
        w = excess(within, by_page, random.Random(SEED + offset + 2 * i))
        e = excess(across, by_page, random.Random(SEED + offset + 2 * i + 1))
        ratio = e[2] / w[2]
        se = abs(ratio) * math.sqrt(e[3] ** 2 / DRAWS / e[2] ** 2 + w[3] ** 2 / DRAWS / w[2] ** 2)
        result[name] = {"within": w, "end": e, "R": ratio, "se": se}
    return result


def main():
    data = parse(os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt"))
    for s, section in enumerate("AB"):
        lines = data[section]
        words = [(p, w) for p, ws in lines for w in ws if w]
        all_pairs = [(p, a, b) for p, ws in lines for a, b in zip(ws, ws[1:]) if a and b]
        kept = [t for t in all_pairs if not near_copy(t[1], t[2])]
        print(f"section {section} pages {len({p for p, _ in words})} lines {len(lines)} "
              f"words {len(words)} pairs {len(all_pairs)} kept {len(kept)} "
              f"dropped {100 * (1 - len(kept) / len(all_pairs)):.3f}%")
        forms = [w for _, w in words]
        splits = {
            "em": em_split(forms),
            "last1": {w: (w[:-1], w[-1:]) for w in forms},
            "last2": {w: (w[:-2], w[-2:]) for w in forms},
        }
        for v, (name, parts) in enumerate(splits.items()):
            res = measure(words, kept, parts, 100 * s + 10 * v)
            for null, r in res.items():
                print(f"{section} {name} {null} within_excess {r['within'][2]:.6f} "
                      f"end_excess {r['end'][2]:.6f} R {r['R']:.5f} se {r['se']:.5f}")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
