"""T1774 exploratory check (coordinator): does the word space carry memory like a glyph?

Usage: python3 -B scripts/t1774_explore.py <repo> <timm_text> <naibbe_text>
"""
import collections, math, random, re, statistics as st, sys
sys.path.insert(0, sys.argv[1] + "/scripts")
import t1768_lib as L

N, REPS = 1500, 40
LANGS = ("Latin", "Italian", "German", "Malagasy", "Barasana-NT", "Dinka-NT", "Maori", "Shona",
         "Vietnamese", "Coptic-NT", "Finnish", "Turkish", "Tagalog")
EVA = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def mi(pairs):
    n = len(pairs); cx = collections.Counter(x for x, _ in pairs); cy = collections.Counter(y for _, y in pairs)
    return sum(c / n * math.log2(c * n / (cx[x] * cy[y])) for (x, y), c in collections.Counter(pairs).items())


def entropy(values):
    n = len(values); return -sum(c / n * math.log2(c / n) for c in collections.Counter(values).values())


def u(pairs, rng):
    """Shuffle-corrected MI over H(Y), mean of REPS draws of N pairs."""
    out = []
    for _ in range(REPS):
        s = rng.sample(pairs, N); xs = [x for x, _ in s]; ys = [y for _, y in s]
        if entropy(ys) == 0: continue
        sh = ys[:]; rng.shuffle(sh)
        out.append((mi(s) - mi(list(zip(xs, sh)))) / entropy(ys))
    return sum(out) / len(out) if out else None


def report(name, lines, rng):
    by = collections.defaultdict(list)
    for line in lines:
        by[None] += [(a[-1], b[0]) for a, b in zip(line, line[1:])]
        for w in line:
            for i in range(1, len(w) - 1): by[w[i]].append((w[i - 1], w[i + 1]))
    vals = {m: u(p, rng) for m, p in by.items() if len(p) >= N}
    space = vals.pop(None); g = sorted(v for v in vals.values() if v is not None)
    lens = [len(w) for line in lines for w in line]
    print(f"| {name} | {space:.3f} | {sum(v < space for v in g)} of {len(g)} | {g[len(g) // 2]:.3f} | "
          f"{st.pstdev(lens) / st.mean(lens):.2f} |")


def eva_text(path):
    out = []
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("#"): continue
        ws = [tuple(EVA.findall(w)) for w in re.split(r"[\s.,]+", line.strip().lower()) if re.fullmatch(r"[a-z]+", w)]
        if ws: out.append(ws)
    return out


def nine(words):
    return [words[i:i + 9] for i in range(0, len(words), 9)]


def main():
    rng = random.Random(1774)
    print("| text | U_space | glyphs below the space | median glyph U | word-length cv |\n|---|---:|---|---:|---:|")
    v = L.voynich()
    for k in ("ZL A", "ZL B", "IT A", "IT B"): report("Voynich " + k, [[tuple(w) for w in l] for l in v[k]], rng)
    for lang in LANGS:
        words = [w for s in L.sentences(lang) for w in s]
        report(lang, nine([tuple(w) for w in words]), rng)
        if lang != "Latin": continue
        stream = "".join(words)
        report("Latin, e as space", nine([tuple(x) for x in stream.split("e") if x]), rng)
        rate, cut, cur = len(words) / len(stream), [], []
        for ch in stream:
            cur.append(ch)
            if rng.random() < rate: cut.append(tuple(cur)); cur = []
        report("Latin, spaces at random", nine(cut), rng)
    report("Timm generator", eva_text(sys.argv[2]), rng)
    report("Naibbe cipher", eva_text(sys.argv[3]), rng)


if __name__ == "__main__":
    main()
