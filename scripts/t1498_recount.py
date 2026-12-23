"""Judged recount of T119. Usage: t1498_recount.py BIBLES OUTDIR [SEEDS]

Stdlib only; imports none of the reviewed scripts. Conventions are those in results/t1498/README.md.
"""
import ctypes, html, json, math, random, re, sys, unicodedata
from collections import Counter

if sys.platform == "win32":
    k32 = ctypes.windll.kernel32
    k32.GetCurrentProcess.restype = ctypes.c_void_p
    k32.SetPriorityClass(ctypes.c_void_p(k32.GetCurrentProcess()), 0x4000)

LANGS = ["Latin", "Italian", "German", "Finnish", "Vietnamese"]
PAGE, CUT, CAP = 30, 8, 4000


def load(path, marks=False, unescape=True, nfc=True, lower=True):
    out = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", open(path, encoding="utf-8").read(), re.S):
        if unescape:
            seg = html.unescape(seg)
        if lower:
            seg = seg.lower()
        if nfc:
            seg = unicodedata.normalize("NFC", seg)
        if marks:
            out.append("".join(c if unicodedata.category(c)[0] in "LM" else " " for c in seg).split())
        else:
            out.append(re.findall(r"[^\W\d_]+", seg))
    return out


def select(all_verses, pick="first"):
    ok = [v for v in all_verses if 3 <= len(v) <= 15]
    if pick == "random" and len(ok) > CAP:
        return [ok[i] for i in sorted(random.Random(0).sample(range(len(ok)), CAP))]
    return ok[:CAP]


def pages_of(lines):
    return [lines[i:i + PAGE] for i in range(0, len(lines), PAGE)]


def cuts(lines, size=CUT):
    flat = [w for ln in lines for w in ln]
    return [flat[i:i + size] for i in range(0, len(flat), size)]


def entropy(counts):
    n = sum(counts.values())
    return -sum(c / n * math.log2(c / n) for c in counts.values())


def edge_info(lines, minlen=3, base="symbol"):
    out = []
    for end in (0, -1):
        joint = Counter()
        for ln in lines:
            if len(ln) < minlen:
                continue
            for i, w in enumerate(ln):
                place = 0 if i == 0 else 2 if i == len(ln) - 1 else 1
                joint[place, w[end]] += 1
        place, symbol = Counter(), Counter()
        for (p, s), c in joint.items():
            place[p] += c
            symbol[s] += c
        info = entropy(place) + entropy(symbol) - entropy(joint)
        out.append(info / entropy(symbol if base == "symbol" else place))
    return out


def mi(pairs):
    n = len(pairs)
    a = Counter(x for x, _ in pairs)
    b = Counter(y for _, y in pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in Counter(pairs).items())


def excess(pairs, seeds):
    first = [a for a, _ in pairs]
    base = 0
    for s in seeds:
        second = [b for _, b in pairs]
        random.Random(s).shuffle(second)
        base += mi(list(zip(first, second)))
    return mi(pairs) - base / len(seeds)


def edge_pairs(lines, paged=True):
    within, across = [], []
    for page in (pages_of(lines) if paged else [lines]):
        for k, ln in enumerate(page):
            if k:
                across.append((page[k - 1][-1][-1], ln[0][0]))
            within += [(u[-1], v[0]) for u, v in zip(ln, ln[1:])]
    return within, across


def kept(within, across, sample_seed=1, shuffle_seeds=range(5), subsample=True):
    top = excess(across, shuffle_seeds)
    if subsample:
        within = random.Random(sample_seed).sample(within, min(len(across), len(within)))
    return top / excess(within, shuffle_seeds)


def measure(lines, paged=True, minlen=3, base="symbol", **draw):
    first, last = edge_info(lines, minlen, base)
    return {"verses": len(lines), "first": 100 * first, "last": 100 * last,
            "kept": 100 * kept(*edge_pairs(lines, paged), **draw),
            "cut": 100 * kept(*edge_pairs(cuts(lines), paged), **draw)}


def spread(lines, seeds):
    """Kept for the verse lines and the cuts under `seeds` fresh draw sets."""
    out = {}
    for name, text in (("kept", lines), ("cut", cuts(lines))):
        within, across = edge_pairs(text)
        xs = [100 * kept(within, across, 1000 + k, range(5 * k, 5 * k + 5))
              for k in range(1, seeds + 1)]
        mean = sum(xs) / len(xs)
        ordered = sorted(xs)
        out[name] = {"mean": mean, "sd": math.sqrt(sum((x - mean) ** 2 for x in xs) / (len(xs) - 1)),
                     "lo": ordered[int(.025 * len(xs))], "hi": ordered[int(.975 * len(xs))],
                     "le50": sum(x <= 50 for x in xs), "ge80": sum(x >= 80 for x in xs),
                     "n": len(xs)}
    return out


def main(bibles, outdir, seeds=1000):
    result = {"judged": {}, "spread": {}, "toggles": {}}
    for lang in LANGS:
        path = f"{bibles}/{lang}.xml"
        raw = load(path)
        lines = select(raw)
        result["judged"][lang] = measure(lines)
        result["judged"][lang]["eligible"] = sum(3 <= len(v) <= 15 for v in raw)
        result["spread"][lang] = spread(lines, int(seeds))
        t = {
            "marks_kept_in_words": measure(select(load(path, marks=True))),
            "no_unescape": measure(select(load(path, unescape=False))),
            "no_nfc": measure(select(load(path, nfc=False))),
            "no_lowercase": measure(select(load(path, lower=False))),
            "random_4000": measure(select(raw, "random")),
            "no_pages": measure(lines, paged=False),
            "short_lines_in_info": measure(lines, minlen=1),
            "info_over_place_entropy": measure(lines, base="place"),
            "all_within_pairs": measure(lines, subsample=False),
            "shuffles_100": measure(lines, shuffle_seeds=range(100)),
        }
        if lang == "Vietnamese":
            t["tokenized_file"] = measure(select(load(f"{bibles}/Vietnamese-tok.xml")))
        result["toggles"][lang] = t
        print(lang, result["judged"][lang], flush=True)
    with open(f"{outdir}/recount.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
        fh.write("\n")


if __name__ == "__main__":
    main(*sys.argv[1:4])
