"""T1781: one matched merge for the Voynich and 77 languages; see results/t1781/plan.md."""
import json, random, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1780_lib as M  # noqa: E402

T, N = M.T, M.N
OUT = T.ROOT / "results/t1781"
PICKS = (1781, 1782, 1783, 1784, 1785)
TARGET_NUM, TARGET_DEN = 5, 8  # 62.5%, the middle of the range
MINLANG, DEAL = 40, 20000
AZ_MIN = .90  # a language decides if at least this share of its letters is a to z
VOWELS = "aeiouy"


def letter_class(c):
    name = unicodedata.name(c, "")
    if c in VOWELS or c == "ı" or any(name.startswith(f"LATIN SMALL LETTER {v.upper()} WITH ") for v in VOWELS):
        return "+V"
    return "+L" if c in "lrmn" else "+O"


def ends_off(classify):
    """Drop the first and last symbol, class the rest and collapse equal neighbors."""
    return lambda w: T.runs_letters([classify(g) for g in w[1:-1]]) if len(w) >= 3 else tuple(w)


voynich_merge = ends_off(N.classed)
language_merge = ends_off(letter_class)


def random_merge(glyphs, seed):
    """The Voynich merge with its glyphs dealt at random into classes of the same sizes."""
    order = sorted(glyphs)
    gallows, bench = (sum(N.classed(g) == c for g in order) for c in "GE")
    random.Random(seed + DEAL).shuffle(order)
    table = {g: "+0" if i < gallows else "+1" if i < gallows + bench else "+2" for i, g in enumerate(order)}
    return ends_off(table.__getitem__)


def pick(lines, merge, seed):
    """Merge types in seeded order until 62.5% of them are removed, or all are merged."""
    types = sorted({w for l in T.take(lines) for w in l})
    order, n = types[:], len(types)
    random.Random(seed).shuffle(order)
    forms, chosen = set(types), set()
    for t in order:
        if TARGET_DEN * (n - len(forms)) >= TARGET_NUM * n: break
        forms.discard(t)
        forms.add(merge(t))
        chosen.add(t)
    share = (n - len(forms)) / n
    return dict(chosen=chosen, types=n, k=len(chosen), s=len(chosen) / n, share=share, ok=N.LOW <= share <= N.HIGH)


def thinned(merge, chosen):
    return lambda w: merge(w) if w in chosen else tuple(w)


def counts(lines, merge, seed):
    return {k: v for k, v in pick(lines, merge, seed).items() if k != "chosen"}


def score(lines, merge, seed):
    """T1779's score of the thinned merge; the pick seed varies, the link shuffle seed stays 1776."""
    p = pick(lines, merge, seed)
    return dict(N.score(lines, thinned(merge, p["chosen"])), s=p["s"], share=p["share"])


def languages():
    names = list(json.loads((T.ROOT / "results/t1776/score.json").read_text())["languages"])
    assert len(names) == 77
    return names


def lines_of(name):
    return T.nine(T.words_of(name))


def az_share(lines):
    """Share of a language's letters, as split() leaves them, that are a to z."""
    letters = [c for l in T.take(lines) for w in l for c in w]
    return sum("a" <= c <= "z" for c in letters) / len(letters)


def planted_latin(words, seed):
    return T.nine(T.plant(words, random.Random(seed + 10000)))


def glyphs_of(vms, edition):
    return {g for s in "AB" for l in T.take(vms[f"{edition} {s}"]) for w in l for g in w}


def verdict(voynich, langs):
    """voynich: IT2a median G of A and B; langs: every defined median G of the deciding languages."""
    if any(g is None for g in voynich) or len(langs) < MINLANG: return "undecided"
    if all(g > T.p95(langs) for g in voynich): return "supported"
    if any(g <= T.statistics.median(langs) for g in voynich): return "refuted"
    return "undecided"


def write(name, data, md):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    (OUT / f"{name}.md").write_text("\n".join(md) + "\n")


def self_test():
    M.self_test()
    assert [letter_class(c) for c in "aølnbæıɨ"] == ["+V", "+V", "+L", "+L", "+O", "+O", "+V", "+V"]
    assert letter_class("а") == "+O"  # Cyrillic
    assert language_merge(tuple("xaelmbz")) == ("+V", "+L", "+O") and language_merge(tuple("ab")) == ("a", "b")
    assert language_merge(tuple("1ab")) == ("+V",)
    assert voynich_merge(("q", "o", "k", "e", "ch", "d", "y")) == ("O", "G", "E", "O")
    glyphs = ["k", "t", "e", "a", "b", "c", "d"]
    deal = random_merge(glyphs, 1781)
    got = [deal(("x", g, "x"))[0] for g in glyphs]
    assert [got.count(c) for c in ("+0", "+1", "+2")] == [2, 1, 4]
    assert got == [random_merge(glyphs, 1781)(("x", g, "x"))[0] for g in glyphs]
    words = [("q", c, d) for c in "aoi" for d in "bcdfg"]  # 15 types, one merged form
    p = pick([words], voynich_merge, 1781)
    assert p["k"] == 11 and p["share"] == 10 / 15 and not p["ok"]
    long = [("q", c, "y") for c in "aoilrsnm"] + [("a", c) for c in "bcdfg"]  # 13 types, at most 7 removed
    p = pick([long], voynich_merge, 1781)
    assert p["k"] == 13 and p["share"] == 7 / 13 and not p["ok"]
    assert az_share([[("a", "b")]]) == 1 and az_share([[("а", "б")]]) == 0
    assert az_share([[tuple("abcdefghø")]]) == 8 / 9 and az_share([[tuple("abcdefghiø")]]) == AZ_MIN
    langs = [i / 100 for i in range(101)]
    assert verdict([.96, 1.0], langs) == "supported" and verdict([.96, .5], langs) == "refuted"
    assert verdict([.96, .9], langs) == "undecided" and verdict([None, 1.0], langs) == "undecided"
    assert verdict([.96, 1.0], langs[:39]) == "undecided"
