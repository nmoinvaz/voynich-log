"""Independent recount of T765: line-opener length against the opener above.

    python -I -B scripts/t1271_recount.py IVTFF_DIR OUT_DIR [--set name=value] [--quick]
    python -I -B scripts/t1271_recount.py --fixture
"""
import bisect
import json
import math
import random
import re
import sys
from collections import Counter
from fractions import Fraction
from operator import mul
from pathlib import Path

# Defaults are the reviewed code's conventions; BLIND is the first pass's guess.
CONV = {
    "tilde": "join",     # <~>: join its neighbors, or split them
    "braces": "keep",    # {..}: keep the letters, or drop the word
    "atstart": "on",     # an @ locus also starts a paragraph
    "empty": "drop",     # a line with no kept word: drop it, so its neighbors pair, or keep it
    "movable": "both",   # movable stratum: two lengths above and below, or below only
}
BLIND = {"tilde": "split", "braces": "drop", "atstart": "off", "empty": "keep", "movable": "lower"}
UNIT = re.compile(r"\{[^}]*\}|@\d+;|cth|ckh|cph|cfh|ch|sh|[a-z]|\?")
CLASSES = ["q", "ch", "sh", "o", "d", "y", "s", "t", "k", "p", "f", "other"]
BENCH = {"ckh": "k", "cth": "t", "cph": "p", "cfh": "f"}
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
LOCUS = re.compile(r"^<(f[^.>]+)\.(\d+[a-z]?),(.)(\w)(\w?)(?:;\w)?>\s*(.*)$")
PAGE = re.compile(r"^<(f[^.>]+)>\s*(<!.*)?$")


def low_priority():
    if sys.platform == "win32":
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def units(word):
    """A word as written, as glyph units; a rare-glyph code is one unit."""
    text = re.sub(r"\{([^}@]*)\}", r"\1", word).replace("'", "")
    found = UNIT.findall(text)
    assert "".join(found) == text, f"unread characters in {word!r}"
    return found


def words_of(body, written):
    """The line's words as glyph lists."""
    body = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", body).replace("<->", ".")
    body = body.replace("<~>", "." if CONV["tilde"] == "split" else "")
    body = re.sub(r"<[^>]*>", "", body)
    if not written and CONV["braces"] == "keep":
        body = re.sub(r"\{([^}]*)\}", r"\1", body)
    out = [w.strip() for w in re.split(r"[.,]", body)]
    if written:
        return [u for u in (units(w) for w in out if w) if u]
    return [GLYPH.findall(w) for w in out if re.fullmatch(r"[a-z]+", w)]


def load(path, written=False):
    """Pages in file order as (name, section, [(line_no, starts, ends, words)])."""
    pages, meta = [], {}
    for no, raw in enumerate(Path(path).read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if raw.startswith("#"):
            continue
        m = PAGE.match(raw)
        if m:
            meta[m.group(1)] = dict(re.findall(r"\$(\w)=(\w+)", m.group(2) or ""))
            continue
        m = LOCUS.match(raw)
        if not m:
            continue
        name, marker, kind, body = m.group(1), m.group(3), m.group(4), m.group(6)
        if kind != "P" or not re.fullmatch(r"f\d+[rv]\d?", name):
            continue
        section = meta.get(name, {}).get("L")
        if section not in ("A", "B"):
            continue
        words = words_of(body, written)
        if not words and CONV["empty"] == "drop":
            continue
        if not pages or pages[-1][0] != name:
            pages.append((name, section, []))
        starts = "<%>" in body or (CONV["atstart"] == "on" and marker == "@")
        pages[-1][2].append((no, starts, "<$>" in body, words))
    return pages


def glyphs(word):
    return GLYPH.findall(word)


def klass(glyph):
    g = BENCH.get(glyph, glyph)
    return g if g in CLASSES else "other"


def pairs_of(pages):
    """One dict per consecutive pair of lines inside a paragraph."""
    out = {"A": [], "B": []}
    for name, section, lines in pages:
        for up, low in zip(lines, lines[1:]):
            if low[1] or up[2] or not up[3] or not low[3]:
                continue
            u, v = up[3][0], low[3][0]
            out[section].append({
                "page": name, "line": low[0], "x": len(u), "y": len(v), "up": tuple(u), "low": tuple(v),
                "c1": klass(v[0]),
                "x2": klass(u[1]) if len(u) > 1 else None,
                "y2": klass(v[1]) if len(v) > 1 else None,
                "c2": klass(v[1]) if len(v) > 1 else "none",
            })
    return out


def doubled_ranks(values):
    count, below, rank = Counter(values), 0, {}
    for v in sorted(count):
        rank[v] = 2 * below + count[v] + 1
        below += count[v]
    return rank


class Test:
    """Spearman under exchange of lower openers within strata, in integers."""

    def __init__(self, pairs, key):
        n = self.n = len(pairs)
        rx, ry = doubled_ranks([p["x"] for p in pairs]), doubled_ranks([p["y"] for p in pairs])
        self.base = n * (n + 1) ** 2
        xx = sum(rx[p["x"]] ** 2 for p in pairs) - self.base
        yy = sum(ry[p["y"]] ** 2 for p in pairs) - self.base
        self.denom = math.sqrt(xx * yy)
        strata = {}
        for p in pairs:
            strata.setdefault(key(p), []).append((rx[p["x"]], ry[p["y"]]))
        self.obs = sum(rx[p["x"]] * ry[p["y"]] for p in pairs)
        self.fixed, self.movable, self.expect = 0, [], Fraction(0)
        self.n_movable = 0
        best = 0
        for s in strata.values():
            xs, ys = [a for a, _ in s], [b for _, b in s]
            self.expect += Fraction(sum(xs) * sum(ys), len(s))
            best += sum(map(mul, sorted(xs), sorted(ys)))
            if len(set(ys)) > 1 and (len(set(xs)) > 1 or CONV["movable"] == "lower"):
                self.n_movable += len(s)
            if len(set(ys)) > 1 and len(set(xs)) > 1:
                self.movable.append((xs, ys))
            else:
                self.fixed += sum(map(mul, xs, ys))
        self.best = best
        self.pages = len({p["page"] for p in pairs})

    def rho(self, s):
        return (s - self.base) / self.denom

    def excess(self, s):
        return float(s - self.expect) / self.denom

    def draw(self, rng):
        s = self.fixed
        for xs, ys in self.movable:
            rng.shuffle(ys)
            s += sum(map(mul, xs, ys))
        return s

    def null(self, rng, draws):
        return sorted(self.draw(rng) for _ in range(draws))

    def plant(self, rng, add):
        s = self.draw(rng)
        goal = s + add * self.denom
        where = [(k, i) for k, (xs, _) in enumerate(self.movable) for i in range(len(xs))]
        tries = 0
        while s < goal:
            k, i = where[rng.randrange(len(where))]
            xs, ys = self.movable[k]
            j = rng.randrange(len(xs))
            gain = (xs[i] - xs[j]) * (ys[j] - ys[i])
            if gain > 0:
                ys[i], ys[j] = ys[j], ys[i]
                s += gain
            tries += 1
            if tries > 10 ** 6:
                raise RuntimeError("plant cannot reach its target")
        return s


def hits(null, s):
    return len(null) - bisect.bisect_left(null, s)


def quantile(ordered, q):
    h = (len(ordered) - 1) * q
    i = int(h)
    j = min(i + 1, len(ordered) - 1)
    return ordered[i] + (h - i) * (ordered[j] - ordered[i])


def mean_sd(values):
    m = sum(values) / len(values)
    return m, math.sqrt(sum((v - m) ** 2 for v in values) / max(len(values) - 1, 1))


def bootstrap(pairs, key, rng, batches, draws):
    """Whole-page bootstrap of the excess; per-batch 2.5 and 97.5 percentiles."""
    pages = {}
    for p in pairs:
        pages.setdefault(p["page"], []).append(p)
    pre = []
    for ps in pages.values():
        strata = {}
        for p in ps:
            strata.setdefault(key(p), []).append(p)
        pre.append((
            list(Counter(p["x"] for p in ps).items()),
            list(Counter(p["y"] for p in ps).items()),
            list(Counter((p["x"], p["y"]) for p in ps).items()),
            [(list(Counter(p["x"] for p in s).items()),
              list(Counter(p["y"] for p in s).items()), len(s)) for s in strata.values()],
        ))
    size = 1 + max(max(p["x"], p["y"]) for p in pairs)
    lows, highs = [], []
    for _ in range(batches):
        vals = []
        for _ in range(draws):
            mult = Counter(rng.randrange(len(pre)) for _ in pre)
            hx, hy = [0] * size, [0] * size
            for p, m in mult.items():
                for v, c in pre[p][0]:
                    hx[v] += m * c
                for v, c in pre[p][1]:
                    hy[v] += m * c
            rx, ry = [0] * size, [0] * size
            for h, r in ((hx, rx), (hy, ry)):
                below = 0
                for v in range(size):
                    r[v] = 2 * below + h[v] + 1
                    below += h[v]
            n = sum(hx)
            base = n * (n + 1) ** 2
            xx = sum(h * r * r for h, r in zip(hx, rx)) - base
            yy = sum(h * r * r for h, r in zip(hy, ry)) - base
            s, e = 0, 0.0
            for p, m in mult.items():
                for (a, b), c in pre[p][2]:
                    s += m * c * rx[a] * ry[b]
                t = 0.0
                for sx, sy, k in pre[p][3]:
                    a = 0
                    for v, c in sx:
                        a += c * rx[v]
                    b = 0
                    for v, c in sy:
                        b += c * ry[v]
                    t += a * b / k
                e += m * t
            vals.append((s - e) / math.sqrt(xx * yy))
        vals.sort()
        lows.append(quantile(vals, .025))
        highs.append(quantile(vals, .975))
    return lows, highs


def key_main(p):
    return p["page"], p["c1"]


def key_page(p):
    return p["page"]


def key_two(p):
    return p["page"], p["c1"], p["c2"]


NULLS = {}


def null_of(test, seed, draws):
    if (seed, draws) not in NULLS:
        NULLS[seed, draws] = test.null(random.Random(seed + ":null"), draws)
    return NULLS[seed, draws]


def score(pairs, key, seed, draws, batches, boot):
    t = Test(pairs, key)
    null = null_of(t, seed, draws)
    lows, highs = bootstrap(pairs, key, random.Random(seed + ":boot"), batches, boot)
    lo, lo_sd = mean_sd(lows)
    hi, hi_sd = mean_sd(highs)
    return {
        "pairs": t.n, "pages": t.pages, "movable": t.n_movable,
        "rho": t.rho(t.obs), "null_mean": t.rho(float(t.expect)), "excess": t.excess(t.obs),
        "lo": lo, "lo_sd": lo_sd, "hi": hi, "hi_sd": hi_sd,
        "p": (1 + hits(null, t.obs)) / (1 + draws),
        "sim_mean": t.rho(sum(null) / len(null)),
        "sim_sd": mean_sd(null)[1] / t.denom,
    }


def gate(pairs, seed, draws, copies):
    t = Test(pairs, key_main)
    null = null_of(t, seed, draws)
    rng = random.Random(seed + ":gate")
    found = sum((1 + hits(null, t.plant(rng, .05))) / (1 + draws) < .05 for _ in range(copies))
    false = sum((1 + hits(null, t.draw(rng))) / (1 + draws) < .05 for _ in range(copies))
    _, sd = mean_sd(null)
    return {
        "pairs": t.n, "pages": t.pages, "movable": t.n_movable,
        "null_mean": t.rho(float(t.expect)), "null_sd": sd / t.denom,
        "needed": t.excess(quantile(null, .95)),
        "q94": t.excess(quantile(null, .94)), "q96": t.excess(quantile(null, .96)),
        "highest": t.excess(t.best), "highest_rho": t.rho(t.best),
        "q": found / copies, "a": false / copies,
    }


def match_distribution(xs, ys):
    """Counts of random bijections of ys onto xs by number of equal-class pairs."""
    want = sorted(set(xs))
    rem = Counter(ys)
    start = tuple(rem[c] for c in want) + (len(ys) - sum(rem[c] for c in want),)
    state = {(start, 0): 1}
    for x in xs:
        i = want.index(x)
        nxt = Counter()
        for (left, m), ways in state.items():
            for j, n in enumerate(left):
                if n:
                    new = left[:j] + (n - 1,) + left[j + 1:]
                    nxt[new, m + (i == j)] += ways * n
        state = nxt
    out = Counter()
    for (_, m), ways in state.items():
        out[m] += ways
    return out


def second(pairs, seed, draws):
    ps = [p for p in pairs if p["x2"] and p["y2"]]
    strata = {}
    for p in ps:
        strata.setdefault(key_main(p), []).append((p["x2"], p["y2"]))
    obs = sum(p["x2"] == p["y2"] for p in ps)
    expect, dist, total = Fraction(0), [1], 1
    for s in strata.values():
        xs, ys = [a for a, _ in s], [b for _, b in s]
        cy = Counter(ys)
        expect += Fraction(sum(cy[x] for x in xs), len(s))
        d = match_distribution(xs, ys)
        new = [0] * (len(dist) + max(d))
        for i, v in enumerate(dist):
            for m, w in d.items():
                new[i + m] += v * w
        dist = new
        total *= math.factorial(len(s))
    assert sum(dist) == total
    mean = sum(m * w for m, w in enumerate(dist)) / total
    assert abs(mean - float(expect)) < 1e-9
    spread = math.sqrt(sum((m - mean) ** 2 * (w / total) for m, w in enumerate(dist)))

    def mi(joint, n, mx, my):
        return sum(c / n * math.log(c * n / (mx[a] * my[b])) for (a, b), c in joint.items())

    n = len(ps)
    mx, my = Counter(p["x2"] for p in ps), Counter(p["y2"] for p in ps)
    seen = mi(Counter((p["x2"], p["y2"]) for p in ps), n, mx, my)
    rng = random.Random(seed + ":mi")
    groups = [([a for a, _ in s], [b for _, b in s]) for s in strata.values()]
    sims = []
    for _ in range(draws):
        joint = Counter()
        for xs, ys in groups:
            rng.shuffle(ys)
            joint.update(zip(xs, ys))
        sims.append(mi(joint, n, mx, my))
    return {
        "pairs": n, "same": obs, "expected": float(expect), "oe": obs / float(expect),
        "p": sum(dist[obs:]) / total, "p_exact": f"{sum(dist[obs:])}/{total}", "same_sd": spread,
        "mi": seen, "mi_expected": sum(sims) / draws, "mi_sd": mean_sd(sims)[1],
        "mi_p": (1 + sum(v >= seen - 1e-12 for v in sims)) / (1 + draws),
    }


def second_formula(pairs):
    """Pearson correlation of float mean ranks, as a check on the integer path."""
    def ranks(v):
        order = sorted(v)
        return [(bisect.bisect_left(order, a) + 1 + bisect.bisect_right(order, a)) / 2 for a in v]
    x, y = ranks([p["x"] for p in pairs]), ranks([p["y"] for p in pairs])
    mx, my = sum(x) / len(x), sum(y) / len(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(
        sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))


def shares(pages, pairs):
    """Share of pairs whose upper line opens a paragraph, and of pairs with no partner."""
    first = {(name, low[0]) for name, _, lines in pages for up, low in zip(lines, lines[1:]) if up[1]}
    out = {}
    for sec, ps in pairs.items():
        out[sec] = {"upper_first": sum((p["page"], p["line"]) in first for p in ps) / len(ps),
                    "stuck": 1 - Test(ps, key_main).n_movable / len(ps)}
    return out


def toggles(data):
    """Effect of each convention on pairs, movable pairs, Spearman and excess."""
    base = dict(CONV)
    for name, value in [(None, None), *BLIND.items()]:
        CONV.update(base)
        if name:
            CONV[name] = value
        row = [f"{name}={value}" if name else "reviewed"]
        for reading in ("ZL3b", "IT2a"):
            pairs = pairs_of(load(Path(data) / f"{reading}-n.txt"))
            for sec in "AB":
                t = Test(pairs[sec], key_main)
                row.append(f"{reading} {sec} {t.n}/{t.n_movable} {t.rho(t.obs):+.4f} {t.excess(t.obs):+.4f}")
        print("; ".join(row))
    CONV.update(base)


def run(data, out, quick):
    res = {}
    main_draws, batches, boot, copies, beside, few = 40000, 20, 2000, 2000, 10000, 8
    if quick:
        main_draws, batches, boot, copies, beside, few = 2000, 2, 200, 100, 500, 2
    for reading in ("ZL3b", "IT2a"):
        path = Path(data) / f"{reading}-n.txt"
        pages = load(path)
        pairs = pairs_of(pages)
        written = pairs_of(load(path, written=True))
        res[reading] = {"shares": shares(pages, pairs)}
        for sec in "AB":
            ps = pairs[sec]
            seed = f"1271:{reading}:{sec}"
            r = res[reading][sec] = {}
            r["main"] = score(ps, key_main, seed, main_draws, batches, boot)
            r["gate"] = gate(ps, seed, main_draws, copies)
            r["rho_check"] = second_formula(ps)
            assert abs(r["rho_check"] - r["main"]["rho"]) < 1e-12
            r["second"] = second(ps, seed, beside)
            r["page"] = score(ps, key_page, seed + ":page", beside, few, boot)
            r["two"] = score(ps, key_two, seed + ":two", beside, few, boot)
            r["written"] = score(written[sec], key_main, seed + ":written", beside, few, boot)
            print(reading, sec, r["main"]["pairs"], r["main"]["movable"],
                  f"{r['main']['excess']:+.4f}", f"p={r['main']['p']:.4f}",
                  f"q={r['gate']['q']:.3f}", flush=True)
        res[reading]["written_differs"] = differing(pairs, written)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "recount.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n",
                                      encoding="utf-8", newline="\n")


def differing(a, b):
    def bag(pairs):
        return Counter((p["page"], p["up"], p["low"]) for ps in pairs.values() for p in ps)
    return sum((bag(b) - bag(a)).values())


def fixture():
    def line(no, start, end, word):
        return no, start, end, [glyphs(word)]
    pages = [("f1r", "A", [line(1, True, False, "daiin"), line(2, False, False, "chol"),
                           line(3, False, True, "qokeey"), line(4, True, False, "shol"),
                           line(5, False, False, "o")]),
             ("f1v", "A", [line(6, False, False, "cthy")])]
    ps = pairs_of(pages)["A"]
    assert [(p["line"], p["x"], p["y"]) for p in ps] == [(2, 5, 3), (3, 3, 6), (5, 3, 1)], ps
    assert words_of("<%>[cth:x]y.{ch}o,a<~>b<->d?<$>", False) == [["cth", "y"], ["ch", "o"], ["a", "b"]]
    assert words_of("@152;ol.d?", True) == [["@152;", "o", "l"], ["d", "?"]]
    assert glyphs("cthy") == ["cth", "y"] and klass("cth") == "t" and klass("e") == "other"
    assert doubled_ranks([3, 1, 3, 2]) == {1: 2, 2: 4, 3: 7}
    toy = [{"page": "p", "x": x, "y": y, "c1": "o"} for x, y in ((1, 1), (2, 3), (3, 2), (4, 4))]
    t = Test(toy, key_main)
    assert abs(t.rho(t.obs) - .8) < 1e-12 and abs(second_formula(toy) - .8) < 1e-12
    import itertools
    rx, ry = [2, 4, 6, 8], [2, 6, 4, 8]
    every = [sum(map(mul, rx, q)) for q in itertools.permutations(ry)]
    assert Fraction(sum(every), len(every)) == t.expect
    assert match_distribution(["a", "b", "a"], ["a", "a", "b"]) == Counter({1: 4, 3: 2})
    lows, highs = bootstrap(toy, key_main, random.Random(1), 1, 20)
    assert abs(lows[0] - t.excess(t.obs)) < 1e-12 and abs(highs[0] - lows[0]) < 1e-12
    print("fixture passed")


if __name__ == "__main__":
    low_priority()
    args = sys.argv[1:]
    quick = "--quick" in args
    args = [a for a in args if a != "--quick"]
    if "--blind" in args:
        CONV.update(BLIND)
        args.remove("--blind")
    while "--set" in args:
        i = args.index("--set")
        name, value = args[i + 1].split("=")
        assert name in CONV, name
        CONV[name] = value
        del args[i:i + 2]
    if args == ["--fixture"]:
        fixture()
    elif args[0] == "--toggles":
        toggles(args[1])
    else:
        run(args[0], args[1], quick)
