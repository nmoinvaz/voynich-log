"""Each word is a number whose digits split into alphabet positions (a=1 ... z=26).
Encode Latin words that way, write the number in several bases, and compare the
fingerprint with the Voynich. Every measure here is unchanged by any glyph-to-digit assignment."""
import math
import sys
from collections import Counter

sys.path.insert(0, sys.argv[2])
import fold

DIG = "0123456789abcdefghijklmnopqrstuvwxyz"


def in_base(n, b):
    s = ""
    while True:
        n, r = divmod(n, b); s = DIG[r] + s
        if n == 0:
            return s


def a1z26(word):
    return "".join(str(ord(c) - 96) for c in word)


def fingerprint(words):
    words = [w for w in words if w]
    glyphs = Counter(g for w in words for g in w); n = sum(glyphs.values())
    h1 = -sum(c / n * math.log2(c / n) for c in glyphs.values())
    big = Counter(p for w in words for p in zip(w, w[1:])); first = Counter(a for a, _ in big.elements())
    m = sum(big.values())
    h2 = -sum(c / m * math.log2(c / first[a]) for (a, b), c in big.items())
    ranked = sorted(glyphs.values(), reverse=True); acc, k99 = 0, 0
    while acc < 0.99 * n:
        acc += ranked[k99]; k99 += 1
    lens = [len(w) for w in words]; mu = sum(lens) / len(lens)
    sd = (sum((x - mu) ** 2 for x in lens) / len(lens)) ** 0.5
    types = Counter(tuple(w) for w in words)
    top10 = sum(c for _, c in types.most_common(10)) / len(words)
    starts = Counter(w[0] for w in words); s = len(words)
    h_first = -sum(c / s * math.log2(c / s) for c in starts.values())
    return dict(signs99=k99, h1=h1, h2=h2, mean_len=mu, sd_len=sd, top10=top10, h_first=h_first)


if __name__ == "__main__":
    vw = [w for page in fold.voynich() for line in page for w in line if w]
    lw = ["".join(w) for page in fold.latin() for line in page for w in line]
    rows = [("Voynich words (glyphs)", vw), ("Latin words (letters)", [list(w) for w in lw]),
            ("Latin, positions as decimal digits", [list(a1z26(w)) for w in lw])]
    for b in (6, 7, 9, 12, 16, 20, 24):
        rows.append((f"Latin, that number written in base {b}", [list(in_base(int(a1z26(w)), b)) for w in lw]))
    print("| Text | Signs for 99% | H1 bits | Next-sign bits in words | Word length (mean ± sd) | Top-10 word share | First-sign bits |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for name, words in rows:
        f = fingerprint(words)
        print(f"| {name} | {f['signs99']} | {f['h1']:.2f} | {f['h2']:.2f} | {f['mean_len']:.1f} ± {f['sd_len']:.1f} | {f['top10']:.1%} | {f['h_first']:.2f} |")
