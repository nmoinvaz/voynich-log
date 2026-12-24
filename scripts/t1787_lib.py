"""T1787 loaders, statistic and match rule; see results/t1787/plan.md."""
import collections, json, random, statistics, sys, types
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "results/t1787"
sys.path.insert(0, str(HERE))

# t1768_lib imports t392_cv_language for names() alone, and that chain does not parse on Python 3.10
_stub = types.ModuleType("t392_cv_language")
_stub.SKIP = _stub.alphabetic = _stub.norm = None
sys.modules["t392_cv_language"] = _stub

# take and link run as written, as in scripts/t1776_explore_variants.py
_ns = {}
_src = (HERE / "t1776_explore.py").read_text(encoding="utf-8").split("rng = random.Random(1776)")[0]
_argv, sys.argv = sys.argv, [sys.argv[0], str(ROOT)]
exec(compile(_src, "t1776_explore", "exec"), _ns)
sys.argv = _argv
L, take, link = _ns["L"], _ns["take"], _ns["link"]

NTOK, WIDTH = 11000, 9
NS = (1, 2, 3, 4, 5, 6)
SEEDS = (1787, 1788, 1789, 1790, 1791)
TARGET_SEEDS = (2787, 2788, 2789, 2790, 2791)
TYPES_BAND, ONE_BAND, LINK_BAND = .10, .03, .25
STATS = ("types", "one", "link")


def t1776():
    return json.loads((ROOT / "results/t1776/score.json").read_text(encoding="utf-8"))


def languages():
    counted = json.loads((ROOT / "results/t1768/gate.json").read_text(encoding="utf-8"))["counted"]
    names = sorted(t1776()["languages"])
    assert len(names) == 77 and set(names) == set(counted) - {"Italian"}
    return names


def published(key):
    """A section's values as T1776 printed them (link under shuffle seed 1776)."""
    s = t1776()["voynich"][key]
    return dict(types=s["types_before"], one=s["one_off_before"], link=s["before"])


def lines_of(name):
    words = [tuple(w) for s in L.sentences(name) for w in s]
    out = take([words[i:i + WIDTH] for i in range(0, len(words), WIDTH)])
    assert sum(map(len, out)) == NTOK, (name, sum(map(len, out)))
    return out


def sections():
    out = {k: take(lines) for k, lines in L.voynich().items()}
    assert all(sum(map(len, v)) == NTOK for v in out.values())
    return out


def shape(lines):
    c = collections.Counter(w for l in lines for w in l)
    return len(c), sum(v == 1 for v in c.values()) / len(c)


def measure(lines, rng):
    t, one = shape(lines)
    return dict(types=t, one=one, link=link(lines, rng))


def spelled(lines, n, seed):
    """Each token takes one of n spellings at random; then the link's shuffles."""
    rng = random.Random(seed)
    return measure([[w + (rng.randrange(n),) for w in l] for l in lines], rng)


def median(runs):
    return {k: statistics.median(r[k] for r in runs) for k in STATS}


def language(lines, n):
    return median([spelled(lines, n, s) for s in SEEDS])


def section(lines):
    return median([measure(lines, random.Random(s)) for s in SEEDS])


def tolerance(sec):
    return dict(types=TYPES_BAND * sec["types"], one=ONE_BAND, link=LINK_BAND * sec["link"])


def hits(x, sec):
    t = tolerance(sec)
    return {k: abs(x[k] - sec[k]) <= t[k] for k in STATS}


def match(x, sec):
    return all(hits(x, sec).values())


def verdict(a, b):
    """a, b: the matching (language, n) pairs of IT2a A and B."""
    if a and b: return "supported"
    if not a and not b: return "refuted"
    return "undecided"


def write(name, data, md):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_bytes((json.dumps(data, indent=1, ensure_ascii=False) + "\n").encode("utf-8"))
    (OUT / f"{name}.md").write_bytes(("\n".join(md) + "\n").encode("utf-8"))


def below_normal():
    if sys.platform == "win32":
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
        assert k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def self_test():
    lines = [[("a",), ("b",), ("a",)]] * 400
    assert shape(lines) == (2, 0)
    assert shape([[("a",), ("b",), ("a",)]]) == (2, .5)
    one = spelled(lines, 1, 1)
    assert one["types"] == 2 and spelled(lines, 3, 1)["types"] == 6 and spelled(lines, 3, 1) == spelled(lines, 3, 1)
    assert median([dict(types=t, one=t, link=-t) for t in (3, 1, 2)]) == dict(types=2, one=2, link=-2)
    sec = dict(types=1000, one=.60, link=.20)
    assert match(dict(types=1100, one=.629, link=.249), sec) and match(dict(types=900, one=.571, link=.151), sec)
    assert not match(dict(types=1101, one=.60, link=.20), sec)
    assert not match(dict(types=1000, one=.631, link=.20), sec)
    assert not match(dict(types=1000, one=.60, link=.251), sec)
    assert verdict([1], [2]) == "supported" and verdict([], []) == "refuted"
    assert verdict([1], []) == verdict([], [1]) == "undecided"
