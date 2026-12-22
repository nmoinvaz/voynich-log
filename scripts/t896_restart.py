"""T896: does the word after a mid-line m open like a new line?
Usage: t896_restart.py gate|run REPO   (REPO holds voynich_20261028)
"""
import collections, csv, math, random, re, sys
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parent.parent / "results/t896"
READINGS = ("ZL3b", "IT2a")
CLOSERS = "rln"
PAIRS_M = {"ZL3b": 213, "IT2a": 224}
DRAWS, TRIAL_DRAWS, TRIALS = 100_000, 10_000, 1000
BAR, P, Z = .25, .005, 1.96
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")
GATE = (("r_q67", "r", .67, "supported", ">=", 900), ("l_q0", "l", 0, "supported", "<=", 10),
        ("n_q0", "n", 0, "supported", "<=", 10), ("r_q0", "r", 0, None, "", None),
        ("r_q50", "r", .5, None, "", None))

def gen(label):
    return np.random.default_rng(random.Random(f"896:{label}").getrandbits(128))

def units(word): return UNIT.findall(word)

def tokens(text):
    """Words and the gap before each: space, comma or drawing."""
    text = re.sub(r"<!.*?>", "", text).replace("<->", "|").replace("<~>", "|")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    out, gap = [], None
    for i, part in enumerate(re.split(r"([.,|\s]+)", re.sub(r"[{}]", "", text))):
        if i % 2:
            kind = "drawing" if "|" in part else "comma" if "." not in part and "," in part else "space"
            gap = kind if out else None
        elif part:
            out.append((part, gap))
    return out

def load(repo, reading):
    """(page, language, tokens) of every P line that is not a paragraph's first."""
    lines, lang = [], {}
    for line in open(repo / f"voynich_20261028/data/{reading}-n.txt", encoding="utf-8", errors="replace"):
        if line.startswith("#"): continue
        m = re.match(r"<(f[^.>]+)>\s*(<!.*>)?", line)
        if m:
            found = re.search(r"\$L=(\w)", m.group(2) or "")
            lang[m.group(1)] = found.group(1) if found else "-"
            continue
        m = re.match(r"<([^.>]+)\.[^,]*,.(.)[^>]*>\s*(.*)", line)
        if not m or m.group(2) != "P" or "<%>" in m.group(3): continue
        w = tokens(m.group(3))
        if len(w) >= 2: lines.append((m.group(1), lang[m.group(1)], w))
    return lines

class Text:
    """Glyph scores and word pairs. Blind, the word after an m is never read."""
    def __init__(self, lines, blind):
        start, mid = collections.defaultdict(list), collections.defaultdict(list)
        for page, lang, w in lines:
            start[lang].append(units(w[0][0])[0])
            mid[lang] += [units(w[i][0])[0] for i in range(1, len(w) - 1) if units(w[i - 1][0])[-1] != "m"]
        self.weight, self.scale, self.starts = {}, {}, {}
        for lang in sorted(start):
            s, m = collections.Counter(start[lang]), collections.Counter(mid[lang])
            glyphs = sorted(set(s) | set(m))
            half = .5 * len(glyphs)
            self.weight[lang] = {g: math.log((s[g] + .5) / (len(start[lang]) + half))
                                    - math.log((m[g] + .5) / (len(mid[lang]) + half)) for g in glyphs}
            mean = lambda x: sum(self.weight[lang][g] for g in x) / len(x)
            self.scale[lang] = mean(start[lang]) - mean(mid[lang])
            self.starts[lang] = np.array([self.score(lang, g) for g in start[lang]])
        self.start_glyphs, self.mid_glyphs, self.page_lang = start, mid, {}
        self.pairs = []  # (closer, gap, page, next is last, first unit of the next word or None)
        for page, lang, w in lines:
            self.page_lang[page] = lang
            for i in range(len(w) - 1):
                last = units(w[i][0])[-1]
                if blind and last == "m": glyph = None
                else: glyph = units(w[i + 1][0])[0]
                self.pairs.append((last, w[i + 1][1], page, i + 1 == len(w) - 1, glyph))

    def score(self, lang, glyph):
        return self.weight[lang].get(glyph, 0.0) / self.scale[lang]

    def pools(self, keep):
        """Scores of the pairs keep() accepts, by stratum."""
        out = collections.defaultdict(list)
        for pair in self.pairs:
            closer, gap, page, last, glyph = pair
            if keep(pair):
                out[page, last].append(self.score(self.page_lang[page], glyph))
        return {k: np.array(v) for k, v in out.items()}

    def arm(self, closer, gap=None):
        return self.pools(lambda p: p[0] == closer and p[1] != "drawing" and (gap is None or p[1] == gap))

def compare(a, b):
    """d, SE and the strata (values, m count, m sum) of m-arm a against closer-arm b."""
    strata, num, var, weight, pairs = [], 0.0, 0.0, 0.0, 0
    for key in sorted(a):
        if key not in b or not len(a[key]) or not len(b[key]): continue
        v = np.concatenate([a[key], b[key]])
        k, n = len(a[key]), len(v)
        num += a[key].sum() - k * v.mean()
        var += k * (n - k) / (n - 1) * v.var()
        weight += k * (n - k) / n
        pairs += k
        strata.append((v, k, a[key].sum()))
    if not weight: return dict(d=math.nan, se=math.nan, strata=[], pairs_m=0, pairs_x=0)
    return dict(d=num / weight, se=math.sqrt(var) / weight, strata=strata, pairs_m=pairs,
                pairs_x=sum(len(v) - k for v, k, _ in strata))

def subset_sums(v, k, draws, g):
    """Sums of k of v's values drawn without replacement (Floyd's sampling)."""
    n = len(v)
    if k > n - k: return v.sum() - subset_sums(v, n - k, draws, g)
    chosen = np.empty((draws, k), np.int64)
    for i, j in enumerate(range(n - k, n)):
        t = g.integers(0, j + 1, draws)
        chosen[:, i] = np.where((chosen[:, :i] == t[:, None]).any(1), j, t)
    return v[chosen].sum(1)

def exchange(strata, draws, g):
    total = np.zeros(draws)
    for v, k, _ in strata: total += subset_sums(v, k, draws, g)
    observed = sum(s for _, _, s in strata)
    high = (1 + int((total >= observed - 1e-9).sum())) / (1 + draws)
    low = (1 + int((total <= observed + 1e-9).sum())) / (1 + draws)
    return high, low

def supported(result, draws, g):
    if not all(r["d"] >= BAR for r in result.values()): return False
    return all(exchange(r["strata"], draws, g)[0] <= P for r in result.values())

def refuted(result):
    low = min(result.values(), key=lambda r: r["d"])
    return low["d"] + Z * low["se"] < BAR

def stand_ins(text, need, pools, source, q, g):
    """An m arm made from the source closer's pairs, and that closer's arm without them."""
    fake, rest = {}, dict(pools[source])
    for key in sorted(need):
        v = pools[source].get(key)
        if v is None or len(v) < 2: continue
        k = min(need[key], len(v) // 2)
        order = g.permutation(len(v))
        a = v[order[:k]].copy()
        replace = g.random(k) < q
        starts = text.starts[text.page_lang[key[0]]]
        a[replace] = starts[g.integers(0, len(starts), int(replace.sum()))]
        fake[key], rest[key] = a, v[order[k:]]
    return fake, rest

def need_m(text):
    """m pairs per stratum, from word endings and positions only."""
    return collections.Counter((p[2], p[3]) for p in text.pairs if p[0] == "m" and p[1] != "drawing")

def gate(repo):
    rows = []
    for reading in READINGS:
        text = Text(load(repo, reading), blind=True)
        need = need_m(text)
        assert sum(need.values()) == PAIRS_M[reading], (reading, sum(need.values()))
        pools = {x: text.arm(x) for x in CLOSERS}
        rows.append(dict(reading=reading, check="m_pairs", value=sum(need.values()), bar="", passed=""))
        for name, source, q, _, sign, bar in GATE:
            g = gen(f"gate:{reading}:{name}")
            found = dict(supported=0, refuted=0)
            for trial in range(TRIALS):
                fake, rest = stand_ins(text, need, pools, source, q, g)
                result = {x: compare(fake, rest if x == source else pools[x]) for x in CLOSERS}
                if trial == 0:
                    used = result[source]["pairs_m"]
                found["supported"] += supported(result, TRIAL_DRAWS, g)
                found["refuted"] += refuted(result)
            passed = "" if bar is None else found["supported"] >= bar if sign == ">=" else found["supported"] <= bar
            rows.append(dict(reading=reading, check=f"{name}_stand_in_pairs", value=used, bar="", passed=""))
            rows.append(dict(reading=reading, check=f"{name}_supported", value=found["supported"],
                             bar="" if bar is None else f"{sign}{bar}", passed=passed))
            rows.append(dict(reading=reading, check=f"{name}_refuted", value=found["refuted"], bar="", passed=""))
            print(reading, name, found, flush=True)
    write("gate.csv", rows)

def write(name, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader(); w.writerows(rows)

def row(reading, arm, x, r, g):
    out = dict(reading=reading, arm=arm, closer=x, pairs_m=r["pairs_m"], pairs_x=r["pairs_x"],
               strata=len(r["strata"]), d="", se="", p_high="", p_low="")
    if r["strata"]:
        high, low = exchange(r["strata"], DRAWS, g)
        out.update(d=f"{r['d']:.4f}", se=f"{r['se']:.4f}", p_high=f"{high:.6f}", p_low=f"{low:.6f}")
    return out

def shares(reading, lang, closer, gap, glyphs, scores):
    n = len(glyphs)
    out = dict(reading=reading, language=lang, after=closer, gap=gap, n=n,
               mean_score=f"{sum(scores) / n:.4f}" if n else "")
    for g in "ydst": out[g] = f"{glyphs.count(g) / n:.4f}" if n else ""
    return out

def observe(repo, reading):
    lines = load(repo, reading)
    text = Text(lines, blind=False)
    pools = {x: text.arm(x) for x in CLOSERS}
    m = text.arm("m")
    results, rows, table = {x: compare(m, pools[x]) for x in CLOSERS}, [], []
    for x in CLOSERS:
        rows.append(row(reading, "primary", x, results[x], gen(f"run:{reading}:primary:{x}")))
    for lang in "AB":
        only = lambda pool: {k: v for k, v in pool.items() if text.page_lang[k[0]] == lang}
        for x in CLOSERS:
            rows.append(row(reading, f"language_{lang}", x, compare(only(m), only(pools[x])),
                            gen(f"run:{reading}:{lang}:{x}")))
    across = text.pools(lambda p: p[1] == "drawing")
    for x in CLOSERS:
        rows.append(row(reading, "across_comma", x, compare(text.arm("m", "comma"), text.arm(x, "comma")),
                        gen(f"run:{reading}:comma:{x}")))
    for x in CLOSERS:
        rows.append(row(reading, "after_drawing_gap", x, compare(across, pools[x]),
                        gen(f"run:{reading}:drawing:{x}")))
    for lang in ("all", "A", "B"):
        chosen = [p for p in text.pairs if lang == "all" or text.page_lang[p[2]] == lang]
        groups = [(x, gap, [p for p in chosen if p[0] == x and p[1] == gap])
                  for x in "m" + CLOSERS for gap in ("space", "comma")]
        groups.append(("any", "drawing", [p for p in chosen if p[1] == "drawing"]))
        for x, gap, pairs in groups:
            table.append(shares(reading, lang, x, gap, [p[4] for p in pairs],
                                [text.score(text.page_lang[p[2]], p[4]) for p in pairs]))
        for name, source in (("line_start", text.start_glyphs), ("mid_line", text.mid_glyphs)):
            found = [(l, g) for l in sorted(source) if lang == "all" or l == lang for g in source[l]]
            table.append(shares(reading, lang, name, "", [g for _, g in found],
                                [text.score(l, g) for l, g in found]))
    return results, rows, table

def verdict(results):
    both = results.values()
    ps = {(reading, x): exchange(r["strata"], DRAWS, gen(f"run:{reading}:primary:{x}"))
          for reading, result in results.items() for x, r in result.items()}
    if all(r["d"] >= BAR and ps[reading, x][0] <= P for reading, res in results.items() for x, r in res.items()):
        return "supported"
    if all(r["d"] <= -BAR and ps[reading, x][1] <= P for reading, res in results.items() for x, r in res.items()):
        return "reversed"
    if all(refuted(result) for result in both): return "refuted"
    return "undecided"

def run(repo):
    with open(OUT / "gate.csv") as f:
        checks = [r for r in csv.DictReader(f) if r["passed"]]
    assert len(checks) == 6, len(checks)
    if not all(r["passed"] == "True" for r in checks):
        write("verdict.csv", [dict(verdict="control-failed")]); return
    results, rows, table = {}, [], []
    for reading in READINGS:
        results[reading], new, more = observe(repo, reading)
        rows += new; table += more
    write("result.csv", rows)
    write("shares.csv", table)
    write("verdict.csv", [dict(verdict=verdict(results))])

if __name__ == "__main__":
    {"gate": gate, "run": run}[sys.argv[1]](Path(sys.argv[2]).expanduser())
