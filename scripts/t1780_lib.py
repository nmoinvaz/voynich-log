"""T1780: an interior merge on a seeded share of word types, sized to T1776's edge merge; see results/t1780/plan.md."""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1779_lib as N  # noqa: E402

T = N.T
OUT = T.ROOT / "results/t1780"
PICKS = (1780, 1781, 1782, 1783, 1784)
SPREAD = .3
SECTIONS = ("IT A", "IT B")


def interior(w):
    return (w[0], *T.runs_letters(N.three_classes(w)[1:-1]), w[-1]) if len(w) >= 3 else tuple(w)


def edge(w):
    return T.cut(w, 9, 9)


def first_only(w):
    return T.cut(w, 1, 0)


PAIR = {"first": ("drop the first glyph (edge)", first_only),
        "classes": ("3 interior classes (interior)", N.three_classes)}


def pick(lines, seed):
    """Types in seeded order until the interior merge has removed as many as the edge merge. None if it cannot."""
    words = [w for l in T.take(lines) for w in l]
    types = sorted(set(words))
    target = len(types) - len({edge(w) for w in types})
    order = types[:]
    random.Random(seed).shuffle(order)
    forms, chosen = set(types), set()
    for k, t in enumerate(order, 1):
        forms.discard(t)
        forms.add(interior(t))
        chosen.add(t)
        if len(types) - len(forms) >= target:
            return dict(chosen=chosen, types=len(types), target=target, k=k, s=k / len(types),
                        removed=len(types) - len(forms), share=(len(types) - len(forms)) / len(types))
    return None


def thinned(chosen):
    return lambda w: interior(w) if w in chosen else tuple(w)


def in_range(p):
    return p is not None and N.LOW <= p["share"] <= N.HIGH


def verdict(inner, edge_g):
    """inner: G per pick seed by section; edge_g: edge G by section."""
    pairs = [(g, edge_g[k]) for k, v in inner.items() for g in v]
    if any(g is None or e is None for g, e in pairs): return "undecided"
    if all(g < N.BAR and e - g >= N.BELOW for g, e in pairs): return "supported"
    if all(g >= e - N.NEAR for g, e in pairs): return "refuted"
    return "undecided"


def write(name, data, md):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    (OUT / f"{name}.md").write_text("\n".join(md) + "\n")


def self_test():
    N.self_test()
    assert interior(("q", "o", "a", "k", "e", "ch", "sh", "y")) == ("q", "O", "G", "E", "y")
    assert interior(("a", "b")) == ("a", "b") and interior(("a", "o", "b")) == ("a", "O", "b")
    # 10 words that differ only inside: the edge and interior merges both fold them into one form each
    words = [("q", c, "y") for c in "aoilrsnmdx"] + [("q", "a", c) for c in "bghjuvwz"]
    lines = [words]
    p = pick(lines, 1780)
    target = len(words) - len({edge(w) for w in words})
    assert p["target"] == target and p["removed"] == target and p["k"] == len(p["chosen"])
    assert N.removed(lines, thinned(p["chosen"]))["after"] == p["types"] - p["removed"]
    assert pick(lines, 1780)["chosen"] == p["chosen"]
    assert pick([[("q", "a", "y"), ("q", "a", "y")]], 1)["k"] == 1
    assert pick([[("a", "d", "y"), ("o", "d", "n")]], 1) is None
    assert thinned({("q", "a", "y")})(("q", "o", "y")) == ("q", "o", "y")
    assert in_range(dict(share=.62)) and not in_range(dict(share=.59)) and not in_range(None)
    e = {"A": 1.9, "B": 1.6}
    assert verdict({"A": [1.0, 1.29], "B": [1.0, 1.0]}, e) == "supported"
    assert verdict({"A": [1.0, 1.31], "B": [1.0, 1.0]}, e) == "undecided"
    assert verdict({"A": [1.85, 2.0], "B": [1.55, 1.7]}, e) == "refuted"
    assert verdict({"A": [1.85, 1.0], "B": [1.55, 1.7]}, e) == "undecided"
    assert verdict({"A": [None], "B": [1.0]}, e) == "undecided"
