"""Hidden-scale test, exploratory, rule fixed before running (2026-12-17).

If each glyph is a pitch, melodies move mostly by step, so some ordering of the glyphs puts most
changes of symbol inside a word between neighbors. The ordering needs no key: search for it.
Score: share of within-word transitions a->b (a != b) with |rank(a) - rank(b)| == 1 under the
best ordering found (20 random starts, then move hill-climbing). Symbols with >= 0.5% of
tokens only. Chance level: the same search on a text whose symbols were shuffled across the
corpus (same symbols and word lengths, no order). Excess = score - chance.
Positive control: chant notes, whose pitch order is known; the search must recover a score near
the true-order score. Rule: glyph = pitch is favored only if Voynich excess >= 0.5 x chant excess.
"""
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds  # noqa: E402
import repeat_screen as rs  # noqa: E402
import song_check as sc  # noqa: E402


def transitions(words, keep):
    t = Counter()
    for w in words:
        for a, b in zip(w, w[1:]):
            if a != b and a in keep and b in keep:
                t[a, b] += 1
    return t


def score(order, t):
    r = {s: i for i, s in enumerate(order)}
    tot = sum(t.values())
    return sum(v for (a, b), v in t.items() if abs(r[a] - r[b]) == 1) / tot


def best_order(syms, t, seed=0):
    best, rng = list(syms), random.Random(seed)
    bs = score(best, t)
    for restart in range(20):
        cur = rng.sample(syms, len(syms))
        cs, improved = score(cur, t), True
        while improved:
            improved = False
            for i in range(len(cur)):
                for j in range(len(cur)):
                    if i == j:
                        continue
                    cand = cur[:]; cand.insert(j, cand.pop(i))
                    s = score(cand, t)
                    if s > cs + 1e-12:
                        cur, cs, improved = cand, s, True
        if cs > bs:
            best, bs = cur, cs
    return best, bs


def shuffled(words, seed=1):
    flat = [s for w in words for s in w]
    random.Random(seed).shuffle(flat)
    out, i = [], 0
    for w in words:
        out.append(flat[i:i + len(w)]); i += len(w)
    return out


def run(name, words, true_order=None):
    c = Counter(s for w in words for s in w)
    n = sum(c.values())
    syms = sorted(s for s, v in c.items() if v / n >= 0.005)
    keep = set(syms)
    order, sc_ = best_order(syms, transitions(words, keep))
    _, ch = best_order(syms, transitions(shuffled(words), keep))
    extra = f" | true order {score([s for s in true_order if s in keep], transitions(words, keep)):.1%}" if true_order else ""
    print(f"| {name} | {len(syms)} | {sc_:.1%} | {ch:.1%} | {sc_ - ch:+.1%} | {' '.join(order)}{extra} |")
    return sc_ - ch


if __name__ == "__main__":
    REPO, BIBLES, OUT, DL = map(Path, sys.argv[1:5])
    vy = rs.voynich_by_language()
    ch = ds.chants()
    print("| Text | Symbols | Step share, best order | Chance (shuffled) | Excess | Order found |")
    print("|---|---:|---:|---:|---:|---|")
    chant = run("Chant notes (control)", sc.melody_words(ch, "word")[:60_000], true_order=list(ds.PITCH))
    va = run("Voynich A glyphs", [sc.TOK.findall(w) for w in vy["A"]])
    vb = run("Voynich B glyphs", [sc.TOK.findall(w) for w in vy["B"]])
    la = run("Latin letters", [list(w) for w in rs.bible_words(BIBLES / "Latin.xml")[:35_000]])
    print(f"\nRule: Voynich excess >= {0.5 * chant:.1%} (half the chant excess). "
          f"A {'meets' if va >= 0.5 * chant else 'misses'} it, B {'meets' if vb >= 0.5 * chant else 'misses'} it.")
