"""T1571 blind pass for T117, written before the reviewed code was opened."""
import csv, math, random, re, sys
from collections import Counter

NOTE = re.compile(r"[a-hj-sA-HJ-S89]")
SEEDS = 200


def below_normal():
    if sys.platform == "win32":
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def chants(path):
    csv.field_size_limit(10**9)
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["full_text_manuscript"].strip() and row["volpiano"].strip():
                yield row["full_text_manuscript"], row["volpiano"]


def text_words(text):
    words, bars = [], set()
    for tok in text.replace("|", " | ").split():
        if tok == "|":
            bars.add(len(words) - 1)  # break after this word
            continue
        w = re.sub(r"[^a-z]", "", tok.lower())
        if w:
            words.append(w)
    return words, bars


def melody_words(vol):
    words, spans = [], []
    for m in re.finditer(r"(?:(?!-{3}).)+", vol):
        notes = list(NOTE.finditer(m.group()))
        if notes:
            words.append("".join(n.group() for n in notes).lower())
            spans.append((m.start() + notes[0].start(), m.start() + notes[-1].start()))
    gaps = [vol[spans[i][1] + 1:spans[i + 1][0]] for i in range(len(spans) - 1)]
    return words, gaps


def build(path, volbar=False, need_bar=False):
    n = 0
    pairs = {"none": [], "bar": [], "staff": []}
    for text, vol in chants(path):
        if need_bar and "|" not in text:
            continue
        tw, bars = text_words(text)
        mw, gaps = melody_words(vol)
        if not tw or len(tw) != len(mw):
            continue
        n += 1
        for i, gap in enumerate(gaps):
            vb = "3" in gap or "4" in gap
            bar = vb if volbar else i in bars
            staff = "7" in gap
            pair = ((tw[i][-1], tw[i + 1][0]), (mw[i][-1], mw[i + 1][0]))
            if bar:
                pairs["bar"].append(pair)
            if staff:
                pairs["staff"].append(pair)
            if not (i in bars or vb or staff):
                pairs["none"].append(pair)
    return n, pairs


def expected_mi(rows, cols, n):
    """Exact mean MI in bits over all pairings of the two margins."""
    total, cache = [], {}
    for a in rows:
        for b in cols:
            if (a, b) not in cache:
                lo, hi = max(0, a + b - n), min(a, b)
                mode = min(hi, max(lo, (a + 1) * (b + 1) // (n + 2)))
                lg = math.lgamma
                p0 = math.exp(lg(a + 1) + lg(n - a + 1) + lg(b + 1) + lg(n - b + 1) - lg(n + 1)
                              - lg(mode + 1) - lg(a - mode + 1) - lg(b - mode + 1) - lg(n - a - b + mode + 1))
                terms = []
                p, k = p0, mode
                while k <= hi and p > 1e-18:
                    if k:
                        terms.append(p * k / n * math.log2(n * k / (a * b)))
                    p *= (a - k) * (b - k) / ((k + 1) * (n - a - b + k + 1))
                    k += 1
                p, k = p0, mode
                while k > lo:
                    p *= k * (n - a - b + k) / ((a - k + 1) * (b - k + 1))
                    k -= 1
                    if p <= 1e-18:
                        break
                    if k:
                        terms.append(p * k / n * math.log2(n * k / (a * b)))
                cache[a, b] = math.fsum(terms)
            total.append(cache[a, b])
    return math.fsum(total)


def excess(pairs):
    n = len(pairs)
    joint = Counter(pairs)
    a, b = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    mi = math.fsum(c / n * math.log2(n * c / (a[x] * b[y])) for (x, y), c in sorted(joint.items()))
    return mi - expected_mi(sorted(a.values()), sorted(b.values()), n)


def kept(pairs, kind, layer):
    brk = excess([p[layer] for p in pairs[kind]])
    n = len(pairs[kind])
    base = [excess([p[layer] for p in random.Random(s).sample(pairs["none"], n)]) for s in range(SEEDS)]
    shares = [100 * brk / e for e in base]
    mean = math.fsum(shares) / SEEDS
    sd = math.sqrt(math.fsum((x - mean) ** 2 for x in shares) / (SEEDS - 1))
    ref = math.fsum(base) / SEEDS
    return (f"excess {brk:+.5f}  reference {ref:+.5f}  kept mean {mean:.2f}%  sd {sd:.2f}  "
            f"min {min(shares):.2f}  max {max(shares):.2f}  seed0 {shares[0]:.2f}  "
            f"ratio-of-means {100 * brk / ref:.2f}%")


def main(path, out):
    below_normal()
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        for name, opts in (("primary", {}), ("volpiano-barlines", {"volbar": True}),
                           ("barline-chants-only", {"need_bar": True})):
            n, pairs = build(path, **opts)
            f.write(f"[{name}] aligned chants {n}\n")
            f.write("pairs " + "  ".join(f"{k} {len(v)}" for k, v in pairs.items()) + "\n")
            for layer, label in enumerate(("lyrics", "melody")):
                for kind in ("bar", "staff"):
                    f.write(f"{label} {kind}: {kept(pairs, kind, layer)}\n")
                    f.flush()


if __name__ == "__main__":
    main(*sys.argv[1:3])
