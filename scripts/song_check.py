"""Follow-up for the round 2 survivors (2026-12-17).

Part 1, fixed in datatypes_screen.py: page sizes 200 and 500 for each survivor.
Part 2, exploratory (chosen after seeing that melodies pass): does 'one glyph = one note,
one Voynich word = the notes over one sung syllable or word' fit key-free fingerprints?
Each is unchanged by relabeling symbols one-to-one: word length in symbols, symbol entropy,
next-symbol entropy inside words, and how much a symbol's identity tells its place in the word
(initial, medial, final, alone), as a share of symbol entropy. Also top-10 word share.
Melody samples: first, last and a random 600,000 units by source order, to check the sample.
"""
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds  # noqa: E402
import repeat_screen as rs  # noqa: E402

TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def H(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())


def fingerprint(words):
    """words: lists of symbols."""
    lens = [len(w) for w in words]
    m = sum(lens) / len(lens); sd = (sum((x - m) ** 2 for x in lens) / len(lens)) ** .5
    uni, big, pos, joint = Counter(), Counter(), Counter(), Counter()
    for w in words:
        for i, s in enumerate(w):
            p = "alone" if len(w) == 1 else "first" if i == 0 else "last" if i == len(w) - 1 else "mid"
            uni[s] += 1; pos[p] += 1; joint[s, p] += 1
            if i:
                big[w[i - 1], s] += 1
    prev = Counter()
    for (a, _), v in big.items():
        prev[a] += v
    h2 = H(big) - H(prev)
    mi = H(uni) + H(pos) - H(joint)
    top = Counter("".join(w) if isinstance(w[0], str) else tuple(w) for w in words)
    share = sum(v for _, v in top.most_common(10)) / len(words)
    return len(words), m, sd, len(uni), H(uni), h2, mi / H(uni), share


def melody_words(rows, level):
    """Lists of pitch letters per sung syllable or per sung word."""
    out = []
    for r in rows:
        v = r["volpiano"]
        if not v:
            continue
        v = re.sub(r"[34567]", "---", v.replace("1", "", 1))
        v = re.sub(r"[^9a-sA-S-]|[iI]", "", v)
        for word in re.split(r"-{3,}", v):
            sylls = [s.replace("-", "").lower() for s in word.split("--") if s.strip("-")]
            if level == "syllable":
                out.extend(list(s) for s in sylls if s)
            elif sylls:
                out.append(list("".join(sylls)))
    return out


if __name__ == "__main__":
    REPO, BIBLES, OUT, DL = map(Path, sys.argv[1:5])
    ch = ds.chants()
    mel = ds.melody_units(ch)
    hindi = rs.schemes(ds.bible_books(BIBLES / "Hindi.xml", lambda b, c: c in ds.LISTS.get(b, ())))["chunk 3"]
    surv = {f"melody {k}": u for k, u in mel.items() if k != "interval"} | {"Hindi lists chunk 3": hindi}
    print("Part 1: page size check (pass rule unchanged)\n")
    print("| Survivor | Page | Lag 1 | Lag 2 | Mean 3-10 |\n|---|---:|---:|---:|---:|")
    vy = rs.voynich_by_language()
    for page in (200, 300, 500):
        rs.PAGE = page
        for name, u in [("Voynich A", vy["A"]), ("Voynich B", vy["B"])] + list(surv.items()):
            p = rs.ratios(u, range(1, 11))
            print(f"| {name} | {page} | {p[0]:.2f} | {p[1]:.2f} | {sum(p[2:]) / 8:.2f} |")
    rs.PAGE = 300

    print("\nPart 2 (exploratory): sample check, melody sung word, 600,000 units each\n")
    print("| Sample | Lag 1 | Lag 2 | Mean 3-10 |\n|---|---:|---:|---:|")
    rng = random.Random(3)
    samples = {"first sources": ch, "last sources": ch[::-1], "random chants": rng.sample(ch, len(ch))}
    for name, rows in samples.items():
        u = ds.melody_units(rows)["sung word"]
        p = rs.ratios(u, range(1, 11))
        print(f"| {name} | {p[0]:.2f} | {p[1]:.2f} | {sum(p[2:]) / 8:.2f} |")

    print("\nPart 2 (exploratory): key-free fingerprints\n")
    print("| Text | Words | Length mean | Length sd | Symbols | Symbol bits | Next-symbol bits | Place info share | Top-10 word share |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    rows = [(f"Voynich {L}", [TOK.findall(w) for w in vy[L]]) for L in "AB"]
    rows += [("Chant, glyph = note, word = sung syllable", melody_words(ch, "syllable")[:150_000]),
             ("Chant, glyph = note, word = sung word", melody_words(ch, "word")[:60_000])]
    latin = rs.bible_words(BIBLES / "Latin.xml")[:35_000]
    rows += [("Latin Bible, glyph = letter", [list(w) for w in latin])]
    for name, words in rows:
        n, m, sd, k, h1, h2, mi, share = fingerprint(words)
        print(f"| {name} | {n:,} | {m:.2f} | {sd:.2f} | {k} | {h1:.2f} | {h2:.2f} | {mi:.1%} | {share:.1%} |")
