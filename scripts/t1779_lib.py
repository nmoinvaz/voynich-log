"""T1779: interior merges against T1776's edge merge; see results/t1779/plan.md."""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1776_lib as T  # noqa: E402

OUT = T.ROOT / "results/t1779"
LOW, HIGH = .60, .65
GALLOWS = ("k", "t", "p", "f", "cth", "ckh", "cph", "cfh")
BENCH = ("e", "ch", "sh")
EDGE_T1776, TOL, SPREAD = {"IT A": 1.926, "IT B": 1.641}, .02, .15
BAR, BELOW, NEAR = 1.3, .3, .1


def classed(g):
    return "G" if g in GALLOWS else "E" if g in BENCH else "O"


def drop_second(w):
    return (w[0], *w[2:]) if len(w) >= 3 else tuple(w)


def drop_penultimate(w):
    return (*w[:-2], w[-1]) if len(w) >= 3 else tuple(w)


def three_classes(w):
    return (w[0], *map(classed, w[1:-1]), w[-1]) if len(w) >= 3 else tuple(w)


MERGES = {"a": ("drop the second glyph", drop_second),
          "b": ("drop the second-to-last glyph", drop_penultimate),
          "c": ("map interior glyphs to 3 classes", three_classes)}


def removed(lines, merge):
    """Types before and after a word merge, and the share removed, over the tokens the link uses."""
    words = [w for l in T.take(lines) for w in l]
    before, after = len(set(words)), len(set(map(merge, words)))
    return dict(tokens=len(words), before=before, after=after, share=1 - after / before)


def choose(counts):
    """The first merge in order a, b, c whose share is in range in every section, else None."""
    return next((m for m in MERGES if all(LOW <= c["share"] <= HIGH for c in counts[m].values())), None)


def score(lines, merge, seed=T.SEED):
    """T1776's score with another word merge."""
    lines = T.take(lines)
    merged = [[merge(w) for w in l] for l in lines]
    before, after = T.link(lines, random.Random(seed)), T.link(merged, random.Random(seed))
    (tb, ob), (ta, oa) = T.shape(lines), T.shape(merged)
    return dict(tokens=sum(map(len, lines)), types_before=tb, types_after=ta, one_off_before=ob, one_off_after=oa,
                before=before, after=after, G=after / before if before > 0 else None)


def verdict(inner, edge):
    """inner and edge: G by IT2a section."""
    if any(g is None for g in (*inner.values(), *edge.values())): return "undecided"
    if all(inner[k] < BAR and edge[k] - inner[k] >= BELOW for k in inner): return "supported"
    if all(inner[k] >= edge[k] - NEAR for k in inner): return "refuted"
    return "undecided"


def write(name, data, md):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    (OUT / f"{name}.md").write_text("\n".join(md) + "\n")


def self_test():
    T.self_test()
    w = ("q", "o", "k", "sh", "y")
    assert drop_second(w) == ("q", "k", "sh", "y") and drop_penultimate(w) == ("q", "o", "k", "y")
    assert three_classes(w) == ("q", "O", "G", "E", "y")
    assert three_classes(("a", "cth", "e", "ch", "d", "n")) == ("a", "G", "E", "E", "O", "n")
    for name, merge in MERGES.values():
        assert merge(("a", "b")) == ("a", "b") and merge(("a",)) == ("a",)
    assert drop_second(("a", "b", "c")) == drop_penultimate(("a", "b", "c")) == ("a", "c")
    lines = [[("a", "b", "c"), ("a", "d", "c"), ("x",)]]
    assert removed(lines, drop_second) == dict(tokens=3, before=3, after=2, share=1 - 2 / 3)
    full = {"A": dict(share=.62), "B": dict(share=.60)}
    short = {"A": dict(share=.62), "B": dict(share=.599)}
    assert choose(dict(a=short, b=full, c=full)) == "b" and choose(dict(a=short, b=short, c=short)) is None
    rng = random.Random(1)
    tied = [[tuple("abc"), tuple("de")] if rng.random() < .5 else [tuple("fg"), tuple("h")] for _ in range(200)]
    assert score(tied, drop_second)["G"] == 1
    edge = {"A": 1.9, "B": 1.6}
    assert verdict({"A": 1.0, "B": 1.29}, edge) == "supported"
    assert verdict({"A": 1.0, "B": 1.31}, edge) == "undecided"
    assert verdict({"A": 1.85, "B": 1.55}, edge) == "refuted"
    assert verdict({"A": 1.85, "B": 1.0}, edge) == "undecided"
    assert verdict({"A": None, "B": 1.0}, edge) == "undecided"
