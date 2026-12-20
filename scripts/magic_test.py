"""Voces magicae vs Voynich, exploratory, rules fixed before computing (2026-12-17).

Sources: magic-word runs (voces.py) from the Liber iuratus (Royal MS 17 A xlii, Peterson's
transcription) and the Ars notoria (Agrippa 1600 Latin + Turner 1657 English), Esoteric Archives.
Measures, all unchanged by relabeling letters one-to-one:
  repeat ratios at lag 1, 2, mean 3-10 (as round 2), with the same bar (1.06 / 1.17 / 1.09);
  near-repeat ratio: share of neighboring word pairs at edit distance exactly 1, over the share
  for random pairs from the same 300-word page; types per 10k; top-10 word share.
Comparison: Voynich A and B, Latin Bible, English Bible, Latin + 15% copies (positive control).
Voces 'pass' the repeat bar under the round 2 rule; near-repeat is reported for comparison,
with no bar (first look at this measure).
"""
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds  # noqa: E402
import repeat_screen as rs  # noqa: E402
import song_check as sc  # noqa: E402
import voces  # noqa: E402


def lev1(a, b):
    """True when edit distance is exactly 1."""
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


def near_ratio(words, seed=2):
    rng, obs, exp = random.Random(seed), 0, 0.0
    for i in range(0, len(words) - rs.PAGE + 1, rs.PAGE):
        s = words[i:i + rs.PAGE]
        obs += sum(lev1(s[j], s[j + 1]) for j in range(len(s) - 1))
        pairs = [rng.sample(range(len(s)), 2) for _ in range(3000)]
        exp += sum(lev1(s[a], s[b]) for a, b in pairs) / len(pairs) * (len(s) - 1)
    return obs / exp if exp else float("nan")


def row(name, words, toks=None):
    p = rs.ratios(words, range(1, 11))
    m = sum(p[2:]) / 8
    ok = p[0] >= 1.06 and p[1] >= 1.17 and m >= 1.09
    near = near_ratio(toks if toks else [tuple(w) for w in words])
    top = sum(v for _, v in Counter(words).most_common(10)) / len(words)
    print(f"| {name} | {len(words):,} | {len(set(words[:10_000])):,} | {top:.1%} | {p[0]:.2f} | {p[1]:.2f} | {m:.2f} | "
          f"{'yes' if ok else 'no'} | {near:.2f} |")


if __name__ == "__main__":
    lex = voces.lexicon()
    dl = Path(sys.argv[4]) / "magic"
    jur = [w for r in voces.runs(voces.words_of(dl / "juratus.htm"), lex) for w in r]
    nota = [w for r in voces.runs(voces.words_of(dl / "notoria.htm"), lex) for w in r]
    vy = rs.voynich_by_language()
    latin = rs.bible_words(rs.BIBLES / "Latin.xml")[:30_000]
    english = rs.bible_words(rs.BIBLES / "English.xml")[:30_000]
    print("| Text | Words | Types/10k | Top-10 share | Lag 1 | Lag 2 | Mean 3-10 | Repeat bar | Near-repeat ratio |")
    print("|---|---:|---:|---:|---:|---:|---:|---|---:|")
    for L in "AB":
        row(f"Voynich {L}", vy[L], [tuple(sc.TOK.findall(w)) for w in vy[L]])
    row("Voces, Liber iuratus", jur)
    row("Voces, Ars notoria", nota)
    row("Voces, both", jur + nota)
    row("Latin Bible", latin)
    row("English Bible", english)
    row("Latin + 15% copies (control)", ds.plant_copies(latin))
