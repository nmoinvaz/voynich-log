"""T1776 statistic and loaders; see results/t1776/plan.md."""
import collections, json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1768_lib as L  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results/t1776"
NTOK, WIDTH, SEED = 11000, 9, 1776
SEEDS = (1776, 1777, 1778, 1779, 1780)
PLANT, RAW, SUPPORT, MINDEF = 1.3, 1.0, 1.3, 70
ALTERNATES = ("1", "2", "3")


# runs, cut, link and take are copied unchanged from scripts/t1776_explore.py at 33bc5962
def runs(w):
    out = []
    for g in w:
        g = 'ch' if g == 'sh' else g
        if out and g == out[-1] and g in ('e', 'i', 'l', 's', 't', 'm', 'n', 'c', 'p', 'r', 'f'): continue
        out.append(g)
    return tuple(out)
def cut(w, a, b):
    if a == 9: return cut(runs(w), 1, 1)
    if len(w) <= 2: return tuple(w)
    c = tuple(w[a:len(w) - b] if b else w[a:])
    return c if c else tuple(w)
def link(lines, rng):
    pairs = [(x, y) for l in lines for x, y in zip(l, l[1:])]
    def mi(ps):
        n = len(ps); cx = collections.Counter(x for x, _ in ps); cy = collections.Counter(y for _, y in ps)
        return sum(c / n * math.log2(c * n / (cx[x] * cy[y])) for (x, y), c in collections.Counter(ps).items())
    xs = [x for x, _ in pairs]; ys = [y for _, y in pairs]; sh = []
    for _ in range(5):
        rng.shuffle(ys); sh.append(mi(list(zip(xs, ys))))
    return mi(pairs) - sum(sh) / len(sh)
def take(lines):
    out, n = [], 0
    for l in lines:
        if n >= NTOK: break
        l = l[:NTOK - n]; out.append(l); n += len(l)
    return out


def runs_letters(w):
    """The twin step for language texts: any doubled letter collapses."""
    out = []
    for g in w:
        if not out or g != out[-1]: out.append(g)
    return tuple(out)


def words_of(name):
    return [tuple(w) for s in L.sentences(name) for w in s]


def nine(words):
    return [words[i:i + WIDTH] for i in range(0, len(words), WIDTH)]


def plant(words, rng):
    out = words[:1]
    for prev, w in zip(words, words[1:]):
        if len(w) >= 3 and rng.random() < .5: w = (ALTERNATES[ord(prev[-1]) % 3], *w[1:])
        out.append(w)
    return out


def shape(lines):
    c = collections.Counter(w for l in lines for w in l)
    return len(c), sum(v == 1 for v in c.values()) / len(c)


def score(lines, collapse, seed=SEED):
    lines = take(lines)
    merged = [[cut(collapse(w), 1, 1) for w in l] for l in lines]
    before, after = link(lines, random.Random(seed)), link(merged, random.Random(seed))
    (tb, ob), (ta, oa) = shape(lines), shape(merged)
    return dict(tokens=sum(map(len, lines)), types_before=tb, types_after=ta, one_off_before=ob, one_off_after=oa,
                before=before, after=after, G=after / before if before > 0 else None)


def p95(v):
    return statistics.quantiles(v, n=20, method="inclusive")[18]


def verdict(sections, langs):
    """sections: the IT2a G of A and B; langs: every defined language G."""
    if any(g is None for g in sections) or len(langs) < MINDEF: return "undecided"
    if all(g > SUPPORT and g > p95(langs) for g in sections): return "supported"
    if any(g <= statistics.median(langs) for g in sections): return "refuted"
    return "undecided"


def write(name, data, md):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    (OUT / f"{name}.md").write_text("\n".join(md) + "\n")


def self_test():
    w = ("q", "o", "ch", "sh", "e", "e", "e", "d", "d", "y")
    assert runs(w) == ("q", "o", "ch", "ch", "e", "d", "d", "y")
    assert cut(w, 9, 9) == cut(runs(w), 1, 1) == ("o", "ch", "ch", "e", "d", "d")
    assert runs_letters(tuple("aabccca")) == ("a", "b", "c", "a")
    assert cut(("a", "b"), 1, 1) == ("a", "b") and cut(("a", "b", "c"), 1, 1) == ("b",)
    words = [tuple("abc")] * 200
    got = plant(words, random.Random(1))
    assert got[0] == words[0] and {x[1:] for x in got} == {("b", "c")}
    assert {x[0] for x in got} == {"a", ALTERNATES[ord("c") % 3]}
    assert plant([("a",), ("x", "y")], random.Random(1)) == [("a",), ("x", "y")]
    assert take([["a"] * 9] * 2000)[-1] == ["a"] * 2 and nine(list(range(10))) == [list(range(9)), [9]]
    rng = random.Random(2)
    tied = [[tuple("ab"), tuple("cd")] if rng.random() < .5 else [tuple("ef"), tuple("gh")] for _ in range(500)]
    assert abs(link(tied, random.Random(3)) - 1) < .05
    s = score(tied, runs_letters)
    assert s["tokens"] == 1000 and s["G"] == 1 and s["types_before"] == 4
    assert score([[("a",), ("b",)]] * 3, runs)["G"] is None
    langs = [i / 100 for i in range(101)]
    assert abs(p95(langs) - .95) < 1e-12
    assert verdict([1.4, 1.5], langs) == "supported"
    assert verdict([1.4, .5], langs) == "refuted" and verdict([2.0, .4], langs) == "refuted"
    assert verdict([1.4, 1.2], langs) == "undecided"
    assert verdict([1.4, None], langs) == "undecided" and verdict([1.4, 1.5], langs[:69]) == "undecided"
