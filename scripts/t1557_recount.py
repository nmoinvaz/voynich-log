"""T1557: recount of T343 (stem-split lines as column blocks) from the plan in results/t1557/plan.md."""
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

DATA = Path.home() / "Source/voynich-log/dl/ivtff"
SEED = 1557
PERMS = 200
SAMPLES = 200
REPS = 100
BOOT = 2000
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def clean(text, braces):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<%>", "").replace("<$>", "").replace("<~>", ".")
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"\{([^}]*)\}", r"\1" if braces == "kept" else "", text)
    return text.replace("'", "").replace(" ", "")


def words(segment):
    return [w for w in re.split(r"[.,]", segment) if re.fullmatch(r"[a-z]+", w)]


def load(name, braces):
    """Paragraphs as lists of (page, line id, first glyph of each word, split index or None)."""
    paragraphs, current, page = [], None, None
    for raw in (DATA / name).read_text(encoding="utf-8").split("\n"):
        m = re.match(r"<([^.>]+)\.([^,>]+),.([A-Z])[^>]*>\s*(.*)", raw)
        if not m or m[3] != "P":
            continue
        if m[1] != page:
            current, page = None, m[1]
        if "<%>" in m[4] or current is None:
            current = []
            paragraphs.append(current)
        segments = [words(s) for s in clean(m[4], braces).split("<->")]
        flat = [w for s in segments for w in s]
        before = len(segments[0])
        split = before if len(segments) > 1 and before >= 1 and len(flat) > before else None
        current.append((page, f"{m[1]}.{m[2]}", [GLYPH.match(w)[0] for w in flat], split))
        if "<$>" in m[4]:
            current = None
    return paragraphs


def adjacent(paragraphs):
    for p in paragraphs:
        yield from zip(p, p[1:])


class Test:
    """MI and same-glyph count of (page, upper, lower) pairs against within-page shuffles of lower."""

    def __init__(self, pairs):
        codes = {g: k for k, g in enumerate(sorted({x for p in pairs for x in p[1:]}))}
        pages = {}
        for page, u, low in pairs:
            us, ls = pages.setdefault(page, ([], []))
            us.append(codes[u])
            ls.append(codes[low])
        self.n = len(pairs)
        self.lower = [ls for _, ls in pages.values()]
        self.upper = [u for us, _ in pages.values() for u in us]
        self.row = [u * len(codes) for u in self.upper]
        self.nlogn = [0.0] + [k * math.log2(k) for k in range(1, self.n + 1)]
        marginals = Counter(self.upper), Counter(x for ls in self.lower for x in ls)
        self.base = math.log2(self.n) - sum(self.nlogn[c] for m in marginals for c in m.values()) / self.n
        self.exact_e = sum(
            sum(c * cl[g] for g, c in Counter(us).items()) / len(us)
            for us, ls in pages.values() for cl in [Counter(ls)])

    def measure(self, lower):
        joint = Counter(map(int.__add__, self.row, lower))
        mi = self.base + sum(map(self.nlogn.__getitem__, joint.values())) / self.n
        return mi, sum(map(int.__eq__, self.upper, lower))

    def run(self, rng, perms=PERMS):
        observed = self.measure([x for ls in self.lower for x in ls])
        work = [ls[:] for ls in self.lower]
        null = []
        for _ in range(perms):
            flat = []
            for ls in work:
                rng.shuffle(ls)
                flat += ls
            null.append(self.measure(flat))
        out = {}
        for key, k in (("mi", 0), ("same", 1)):
            xs = [v[k] for v in null]
            mean = sum(xs) / perms
            sd = math.sqrt(sum((x - mean) ** 2 for x in xs) / perms)
            out[key] = (observed[k], mean, (observed[k] - mean) / sd if sd else 0.0)
        return {"z": out["mi"][2], "O": out["same"][0], "E": out["same"][1],
                "OE": out["same"][0] / out["same"][1], "same_z": out["same"][2],
                "OE_exact": out["same"][0] / self.exact_e, "E_exact": self.exact_e}


def quantile(xs, q):
    s = sorted(xs)
    if q == 0.5:
        return (s[(len(s) - 1) // 2] + s[len(s) // 2]) / 2
    return s[int(q * len(s))]


def sd(xs):
    mean = sum(xs) / len(xs)
    return math.sqrt(sum((x - mean) ** 2 for x in xs) / (len(xs) - 1))


def summarize(samples, wanted, rng):
    out = {}
    for label, key, q in wanted:
        xs = [s[key] for s in samples]
        boots = [quantile(rng.choices(xs, k=len(xs)), q) for _ in range(BOOT)]
        out[label] = {"value": quantile(xs, q), "se": sd(boots), "n": len(xs)}
    return out


def margin_sampler(paragraphs, post):
    pool = {}
    for a, b in adjacent(paragraphs):
        if a[2] and b[2]:
            pool.setdefault(a[0], []).append((a[0], a[2][0], b[2][0]))
    need = Counter(p[0] for p in post)

    def draw(rng):
        out = []
        for page, n in need.items():
            have = pool[page]
            out += rng.sample(have, n) if len(have) >= n else rng.choices(have, k=n)
        return out
    return draw


def position_sampler(paragraphs, post_index):
    unsplit = {}
    for a, b in adjacent(paragraphs):
        if a[3] is None and b[3] is None:
            unsplit.setdefault(a[0], []).append((a, b))
    choices = []
    for page, i, j in post_index:
        have = [(page, a[2][i], b[2][j]) for a, b in unsplit.get(page, []) if len(a[2]) > i and len(b[2]) > j]
        if have:
            choices.append(have)

    def draw(rng):
        return [rng.choice(have) for have in choices]
    draw.skipped = len(post_index) - len(choices)
    return draw


def recount(name, braces):
    paragraphs = load(name, braces)
    both = [(a, b) for a, b in adjacent(paragraphs) if a[3] is not None and b[3] is not None]
    post = [(a[0], a[2][a[3]], b[2][b[3]]) for a, b in both]
    test = Test(post)
    out = {"pairs": len(post), "pages": len({p[0] for p in post}),
           "post": test.run(random.Random(SEED))}
    reps = [test.run(random.Random(SEED + 1 + r)) for r in range(REPS)]
    out["post_se"] = {k: sd([r[k] for r in reps]) for k in ("z", "OE", "same_z")}
    out["post_rep_mean"] = {k: sum(r[k] for r in reps) / REPS for k in ("z", "OE", "same_z")}
    position = position_sampler(paragraphs, [(a[0], a[3], b[3]) for a, b in both])
    out["position_skipped"] = position.skipped
    for label, draw, wanted in (
            ("margin", margin_sampler(paragraphs, post),
             (("z5", "z", 0.05), ("z50", "z", 0.5), ("OE50", "OE", 0.5), ("same_z50", "same_z", 0.5))),
            ("position", position,
             (("z50", "z", 0.5), ("z95", "z", 0.95), ("OE50", "OE", 0.5), ("same_z50", "same_z", 0.5)))):
        rng = random.Random(f"{SEED} {label}")
        samples = [Test(draw(rng)).run(rng) for _ in range(SAMPLES)]
        out[label] = summarize(samples, wanted, random.Random(f"{SEED} boot {label}"))
    m5, m50, s95 = out["margin"]["z5"]["value"], out["margin"]["z50"]["value"], out["position"]["z95"]["value"]
    out["control_pass"] = m50 >= 3 and m5 > s95
    z, oe, same_z = out["post"]["z"], out["post"]["OE"], out["post"]["same_z"]
    if not out["control_pass"]:
        out["call"] = "control-failed"
    elif z >= m5 and oe < 1 and same_z <= -2:
        out["call"] = "supported"
    elif z <= s95 and oe >= 0.9:
        out["call"] = "refuted"
    else:
        out["call"] = "undecided"
    return out


if __name__ == "__main__":
    result = {}
    for name in ("ZL3b-n.txt", "IT2a-n.txt"):
        for braces in ("kept", "deleted"):
            r = result[f"{name[:4]} braces {braces}"] = recount(name, braces)
            print(name, braces, json.dumps(r, sort_keys=True), flush=True)
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
