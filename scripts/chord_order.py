"""Could each Voynich word be a chord read up a tablature column (lowest note first)?
Then every pair of distinct glyphs in a word keeps one fixed order across the whole text.
Score: best single order of the glyphs; share of within-word glyph pairs (all pairs, not only
neighbors) that agree with it. Fixed rule: < 75% rules chords out; >= 90% keeps them possible
(a strict spelling rule also scores high, so high does not prove chords).
Controls: random 3-4 note chords written low to high, plus i/e strokes after letters (must be
~100%); chant melodies per sung word; Latin words."""
import random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds, repeat_screen as rs, song_check as sc  # noqa: E401,E402

def pairs(words, drop=()):
    c = Counter()
    for w in words:
        w = [g for g in w if g not in drop]
        for i in range(len(w)):
            for j in range(i + 1, len(w)):
                if w[i] != w[j]:
                    c[w[i], w[j]] += 1
    return c

def agreement(words, drop=()):
    c = pairs(words, drop); syms = sorted({s for p in c for s in p})
    # start from the order that puts each glyph after the glyphs it mostly follows
    score = {s: sum(c[s, t] - c[t, s] for t in syms) for s in syms}
    order = sorted(syms, key=lambda s: -score[s])
    def good(o):
        rank = {s: i for i, s in enumerate(o)}
        return sum(v for (a, b), v in c.items() if rank[a] < rank[b])
    best, improved = good(order), True
    while improved:  # move any glyph to any other place while that helps
        improved = False
        for s in list(order):
            rest = [x for x in order if x != s]
            for k in range(len(rest) + 1):
                cand = rest[:k] + [s] + rest[k:]
                g = good(cand)
                if g > best:
                    order, best, improved = cand, g, True
    return best / sum(c.values()), order

def fake_chords(n=20000, seed=0):
    r = random.Random(seed); letters = "0123456789ABCD"; out = []  # 14 pitches, no clash with the strokes
    for _ in range(n):
        notes = sorted(r.sample(range(len(letters)), r.choice((3, 3, 4))))
        w = []
        for k in notes:
            w.append(letters[k]); w += ["i"] * r.choice((0, 0, 1, 2))
        out.append(w)
    return out

if __name__ == "__main__":
    vy = rs.voynich_by_language()
    rows = ds.chants()
    texts = [("Chords low to high, with strokes (control)", fake_chords()),
             ("Chant melodies per sung word", sc.melody_words(rows, "word")[:20000]),
             ("Latin words", [list(w) for w in rs.bible_words(rs.BIBLES / "Latin.xml")[:20000]]),
             ("Voynich A", [sc.TOK.findall(w) for w in vy["A"]]),
             ("Voynich B", [sc.TOK.findall(w) for w in vy["B"]])]
    print("| Text | All glyphs agree | Strokes i, e set aside | Best order (strokes set aside) |\n|---|---:|---:|---|")
    for name, words in texts:
        a1, _ = agreement(words); a2, order = agreement(words, drop=("i", "e"))
        print(f"| {name} | {a1:.0%} | {a2:.0%} | {' '.join(order[:22])} |", flush=True)
