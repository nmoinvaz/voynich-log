"""T1789 statistic, loaders, bands and rule; see results/t1789/plan.md."""
import collections, concurrent.futures, hashlib, json, math, os, random, re, statistics, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1768_lib as L  # noqa: E402
import vx  # noqa: E402

ROOT = HERE.parent
OUT = ROOT / "results/t1789"
NTOK, WIDTH = 11000, 9
SHUFFLE, SHUFFLES = 1776, (1776, 1777, 1778, 1779, 1780)
SEEDS = (1, 2, 3, 4, 5)
MODELS = {"T213": 7, "T333": 7, "T335": 7, "T466": 461, "T467": 455, "T486": 455, "T530": 590, "T544": 660, "T546": 680}
IT2A = {"A": dict(G=1.926, removed=.632), "B": dict(G=1.641, removed=.600)}
T1787 = {"A": dict(types=3228, one=.6976, link=.0817), "B": dict(types=2593, one=.6788, link=.1587)}
TEXTS = {
    "Timm": (Path.home() / "Source/voynich-log/dl/timm_gen/repo/executable/generate/generated_text.txt",
             "1e954a17b157e83f04ea21353ba877f70084b828b812fab3944347ac2888dc11"),
    "Naibbe": (Path.home() / "Source/voynich-research/voynich_20261028/controls/generated/naibbe_ciphertext.txt",
               "0a513353388ab77af3650c2e9906bc8d5d9563f90bee3fa34ebc7f4089891f60"),
}


# runs, cut, link and take are copied unchanged from scripts/t1776_explore.py at 034a077a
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


def check_copy():
    old = subprocess.run(["git", "show", "034a077a:scripts/t1776_explore.py"], cwd=HERE, capture_output=True, text=True, check=True).stdout
    new = Path(__file__).read_text()
    for name in ("runs", "cut", "link", "take"):
        a, b = (re.search(rf"^def {name}\(.*\n(?:[ \t].*\n)*", s, flags=re.M)[0] for s in (old, new))
        assert a == b, name


def score(lines, seed=SHUFFLE):
    lines = take([[tuple(w) for w in l] for l in lines])
    merged = [[cut(w, 9, 9) for w in l] for l in lines]
    before, after = link(lines, random.Random(seed)), link(merged, random.Random(seed))
    count = collections.Counter(w for l in lines for w in l)
    types, types_after = len(count), len({w for l in merged for w in l})
    return dict(tokens=sum(map(len, lines)), types=types, types_after=types_after,
                one=sum(v == 1 for v in count.values()) / types, link=before, after=after,
                G=after / before if before > 0 else None, removed=1 - types_after / types)


def median_of(values):
    """Median G and removed; G is undefined if any value's G is."""
    keys = ("removed", "types", "one", "link", "after")
    m = {k: statistics.median(v[k] for v in values) for k in keys}
    m["G"] = None if any(v["G"] is None for v in values) else statistics.median(v["G"] for v in values)
    return m


def near(value, target, share):
    return abs(value - target) <= share * target + 1e-12


def matches(m, section):
    ref = IT2A[section]
    return m["G"] is not None and near(m["G"], ref["G"], .25) and abs(m["removed"] - ref["removed"]) <= .10 + 1e-12


def beside(m, section):
    ref = T1787[section]
    return dict(types=near(m["types"], ref["types"], .10), one=abs(m["one"] - ref["one"]) <= .03 + 1e-12,
                link=near(m["link"], ref["link"], .25))


def verdict(model, timm, missing):
    """model: {name: {section: matched}}; timm: {section: matched}; missing: any model section not run."""
    if any(x.get("A") and x.get("B") for x in model.values()) and not any(timm.values()): return "supported"
    if not any(v for x in model.values() for v in x.values()): return "undecided" if missing else "refuted"
    return "undecided"


def eva_lines(path, sha):
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == sha, path.name
    out = []
    for line in data.decode("utf-8", errors="replace").splitlines():
        if line.startswith("#"): continue
        ws = [tuple(vx.glyphs(w)) for w in re.split(r"[\s.,]+", line.strip().lower()) if re.fullmatch(r"[a-z]+", w)]
        if ws: out.append(ws)
    return out


def clean(s, work):
    for old, new in ((str(work), "<scratch>"), (str(ROOT), "."), (str(Path.home()), "~")):
        s = s.replace(old, new)
    return s


def generate(work, model, section, seed, hashseed):
    """Run t1789_gen.py in its own process and return the run's record."""
    stem = work / f"{model}_{section}_{seed}_h{hashseed}"
    text, check = Path(f"{stem}.jsonl"), Path(f"{stem}.check.json")
    p = subprocess.run([sys.executable, "-B", "-s", str(HERE / "t1789_gen.py"), model, section, str(seed), str(text), str(check), str(Path(f"{stem}.work"))],
                       env={**os.environ, "PYTHONHASHSEED": str(hashseed)}, capture_output=True, text=True)
    run = dict(model=model, section=section, seed=seed, hashseed=hashseed, exit=p.returncode)
    if p.returncode: run["error"] = clean(p.stderr[-1500:], work)
    else: run.update(json.loads(check.read_text()), sha256=hashlib.sha256(text.read_bytes()).hexdigest())
    print(model, section, seed, hashseed, "exit", p.returncode, run.get("words"), file=sys.stderr, flush=True)
    return run


def pool(jobs):
    with concurrent.futures.ThreadPoolExecutor(2) as p:
        return list(p.map(lambda j: generate(*j), jobs))


def write(name, data, md):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(data, indent=1) + "\n")
    (OUT / f"{name}.md").write_text("\n".join(md) + "\n")


def self_test():
    w = ("q", "o", "sh", "e", "e", "d", "y")
    assert runs(w) == ("q", "o", "ch", "e", "d", "y") and cut(w, 9, 9) == ("o", "ch", "e", "d")
    rng = random.Random(2)
    tied = [[("a", "b"), ("c", "d")] if rng.random() < .5 else [("e", "f"), ("g", "h")] for _ in range(500)]
    s = score(tied)
    assert s["tokens"] == 1000 and s["types"] == 4 and s["removed"] == 0 and s["G"] == 1 and s["one"] == 0
    assert score([[("a",), ("b",)]] * 3)["G"] is None
    assert take([["a"] * 9] * 2000)[-1] == ["a"] * 2
    m = dict(G=1.926, removed=.632, types=3228, one=.6976, link=.0817, after=.16)
    assert matches(m, "A") and matches({**m, "G": 1.4445}, "A") and matches({**m, "G": 2.4075}, "A")
    assert not matches({**m, "G": 2.408}, "A") and not matches({**m, "removed": .531}, "A") and not matches({**m, "G": None}, "A")
    assert matches({**m, "G": 1.23075, "removed": .5}, "B") and not matches({**m, "G": 2.067}, "B")
    assert beside(m, "A") == dict(types=True, one=True, link=True)
    assert median_of([{**m, "G": g} for g in (1, 2, 3, 4, None)])["G"] is None
    yes, no = {"A": True, "B": True}, {"A": False, "B": False}
    assert verdict({"x": yes}, no, False) == "supported"
    assert verdict({"x": yes}, {"A": True, "B": False}, False) == "undecided"
    assert verdict({"x": no}, no, False) == "refuted" and verdict({"x": no}, yes, False) == "refuted"
    assert verdict({"x": no}, no, True) == "undecided"
    assert verdict({"x": {"A": True, "B": False}, "y": {"A": False, "B": True}}, no, False) == "undecided"
