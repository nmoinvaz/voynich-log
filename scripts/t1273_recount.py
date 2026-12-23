"""Recount of T791: sh shape against q-next in v101. Usage: t1273_recount.py score|gate OUT.json [CONVENTION...]

With no convention named the blind reading of results/t1273/plan.md runs. next, tilde, tag, clip and tied
switch on the matching convention of the reviewed code; reviewed switches on all five. lexsort, used after the
results, moves the none and plant classes as the reviewed code does against its plan.
diag runs only the plant and none arms and 2,000 runs of the word arm."""
import bisect, collections, functools, hashlib, itertools, json, math, operator, random, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = Path.home() / "Source/voynich-log/dl/ivtff/GC2a-n.txt"
SH = {"2": 0, "3": 1, "5": 2, "%": 3, "+": 3, "!": 3}
NSHUF, NRUN, NCHECK = 10000, 200, 60
USE = set()
ARMS = ("plant", "none", "word", "page", "line", "tied_word", "tied_page", "tied_line")


def load():
    table = json.loads((ROOT / "results/t442/t442b_tables.json").read_text())["GC"]
    meta, sh, ch = {}, [], []
    for raw in SRC.read_text(encoding="utf-8").split("\n"):
        h = re.match(r"<(f\w+)>\s*<!(.*)>", raw)
        if h:
            meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
            continue
        m = re.match(r"<(f\w+)\.(\d+),.(P\w?)>\s*(.*)", raw)
        if not m:
            continue
        page, num, text = m[1], int(m[2]), m[4]
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
        text = text.replace("<->", ".").replace("<~>", "" if "tilde" in USE else ".").replace("'", "")
        text = re.sub(r"<(?!@)[^>]*>" if "tag" in USE else r"<[^>]*>", "", text).replace("{", "").replace("}", "")
        words = [re.findall(r"@\d{3};|\S", w) for w in re.split(r"[.,]", text)]
        words = [w for w in words if w]
        eva = ["".join(table.get(u, "?") for u in w) for w in words]
        for i in range(len(words) - 1):
            if "?" in eva[i] or ("next" not in USE and "?" in eva[i + 1]):
                continue
            codes = [u for u in words[i] if u in SH]
            if not codes and "1" not in words[i]:
                continue
            u = dict(page=page, line=(page, num), sec=meta[page].get("I", ""), lang=meta[page].get("L", ""),
                     word=eva[i], q=int(words[i + 1][0] == "4"))
            if codes:
                u["k"] = SH[codes[0]]
                u["frame"] = eva[i].replace("sh", "ch", 1)
                sh.append(u)
            else:
                u["frame"] = eva[i]
                ch.append(u)
    return sh, ch


KEYS = {"A": lambda u: (u["page"], u["word"][-2:]),
        "B": lambda u: (u["sec"], u["lang"], u["word"]),
        "C": lambda u: u["line"]}


def strata(units, key):
    g = collections.defaultdict(list)
    for i, u in enumerate(units):
        g[key(u)].append(i)
    return list(g.values())


def solve3(v, d):
    m = [v[i] + [d[i]] for i in range(3)]
    for c in range(3):
        p = max(range(c, 3), key=lambda r: abs(m[r][c]))
        if abs(m[p][c]) < 1e-12:
            return None
        m[c], m[p] = m[p], m[c]
        for r in range(3):
            if r != c:
                f = m[r][c] / m[c][c]
                m[r] = [a - f * b for a, b in zip(m[r], m[c])]
    return [m[i][3] / m[i][i] for i in range(3)]


@functools.lru_cache(maxsize=None)
def table(t, c0, c1, c2, c3):
    """cumulative probabilities and outcomes of the q counts in classes 1-3 when class labels are shuffled"""
    cum, out, total = [], [], 0
    for x, y, z in itertools.product(range(min(c1, t) + 1), range(min(c2, t) + 1), range(min(c3, t) + 1)):
        if 0 <= t - x - y - z <= c0:
            total += math.comb(c1, x) * math.comb(c2, y) * math.comb(c3, z) * math.comb(c0, t - x - y - z)
            cum.append(total)
            out.append(x + (y << 16) + (z << 32))
    return [v / total for v in cum], out


class Test:
    """generalized Mantel-Haenszel statistic of 4 classes by q over strata"""

    def __init__(self, st, k, q):
        e = [0.0] * 3
        v = [[0.0] * 3 for _ in range(3)]
        self.parts, self.informative = [], 0
        self.obs = [0, 0, 0]
        for s in st:
            n = len(s)
            t = sum(q[i] for i in s)
            if t == 0 or t == n:
                continue
            c = [0, 0, 0, 0]
            for i in s:
                c[k[i]] += 1
            if max(c) == n:
                continue
            self.informative += n
            f = t * (n - t) / (n * n * (n - 1))
            for a in range(3):
                e[a] += c[a + 1] * t / n
                for b in range(3):
                    v[a][b] += f * ((n * c[a + 1] if a == b else 0) - c[a + 1] * c[b + 1])
            for i in s:
                if q[i] and k[i]:
                    self.obs[k[i] - 1] += 1
            self.parts.append(table(t, c[0], c[1], c[2], c[3]))
        self.e = e
        inv = [solve3(v, [float(i == j) for i in range(3)]) for j in range(3)]
        self.inv = None if None in inv else inv
        self.stat = self.form(self.obs)

    def form(self, o):
        if self.inv is None:
            return 0.0
        d = [o[i] - self.e[i] for i in range(3)]
        return sum(d[i] * self.inv[i][j] * d[j] for i in range(3) for j in range(3))

    def chi_p(self):
        x = max(self.stat, 0.0)
        return math.erfc(math.sqrt(x / 2)) + math.sqrt(2 * x / math.pi) * math.exp(-x / 2)

    def shuffle(self, rng, stop=None):
        """shuffles at or above the observed statistic, and shuffles run"""
        b, lim = 0, self.stat - 1e-9
        cums, outs = [p[0] for p in self.parts], [p[1] for p in self.parts]
        rnd, m = rng.random, range(len(cums))
        for n in range(1, NSHUF + 1):
            o = sum(map(operator.getitem, outs, map(bisect.bisect_right, cums, [rnd() for _ in m])))
            b += self.form((o & 0xffff, o >> 16 & 0xffff, o >> 32)) >= lim
            if stop and b >= stop:
                return b, n
        return b, NSHUF


def gap(sh, ch):
    g = collections.defaultdict(lambda: ([], []))
    for u in ch:
        g[(u["sec"], u["lang"], u["frame"])][0].append(u["q"])
    for u in sh:
        g[(u["sec"], u["lang"], u["frame"])][1].append(u["q"])
    num = den = 0.0
    both = []
    for c, s in g.values():
        if c and s:
            w = len(c) * len(s) / (len(c) + len(s))
            num += w * (sum(s) / len(s) - sum(c) / len(c))
            den += w
            both.append((c + s, len(s), sum(s)))
    return num / den, both


def mixed(st, k):
    """units, and units not of shape 2, in strata holding both shape 2 and another"""
    keep = [s for s in st if 0 < sum(k[i] > 0 for i in s) < len(s)]
    return [sum(map(len, keep)), sum(k[i] > 0 for s in keep for i in s)]


def score():
    sh, ch = load()
    k = [u["k"] for u in sh]
    q = [u["q"] for u in sh]
    names = ("2", "3", "5", "rare")
    out = {"input_sha256": hashlib.sha256(SRC.read_bytes()).hexdigest(),
           "sh_units": len(sh), "ch_units": len(ch),
           "shape_units": {n: k.count(i) for i, n in enumerate(names)},
           "q_share_sh": sum(q) / len(sh), "q_share_ch": sum(u["q"] for u in ch) / len(ch)}
    g, both = gap(sh, ch)
    out["control_gap"] = 100 * g
    rng = random.Random("t1273 control")
    obs = sum(a for _, _, a in both)
    b = sum(sum(sum(rng.sample(v, n)) for v, n, _ in both) >= obs for _ in range(NSHUF))
    out["control_p"] = (b + 1) / (NSHUF + 1)
    out["shape_gap"] = {n: 100 * gap([u for u in sh if u["k"] == i], ch)[0] for i, n in enumerate(names)}
    for name, key in KEYS.items():
        t = Test(strata(sh, key), k, q)
        b, _ = t.shuffle(random.Random("t1273 score " + name))
        out[name] = {"informative": t.informative, **({"mixed": mixed(strata(sh, key), k)} if USE else {}), "stat": t.stat, "p": (b + 1) / (NSHUF + 1),
                     "chi_p": t.chi_p()}
    return out


def expit(x):
    return 1 / (1 + math.exp(-x))


def gate(diag=False):
    sh, _ = load()
    n = len(sh)
    k0 = [u["k"] for u in sh]
    st = {name: strata(sh, key) for name, key in KEYS.items()}
    cell = strata(sh, lambda u: (u["sec"], u["lang"], u["word"]))
    share = [0.0] * n
    for s in cell:
        p = sum(sh[i]["q"] for i in s) / len(s)
        for i in s:
            share[i] = p
    weight = [k0.count(c) / n for c in range(4)]
    groups = {g: strata(sh, f) for g, f in (("word", lambda u: u["word"]), ("page", lambda u: u["page"]),
                                            ("line", lambda u: u["line"]))}

    def draw(arm, rng):
        k, p = list(k0), list(share)
        if arm in ("none", "plant", "plant3"):
            flat = []
            for s in st["A"]:
                lab = [k0[i] for i in s]
                rng.shuffle(lab)
                flat += lab
                if "lexsort" not in USE:
                    for i, c in zip(s, lab):
                        k[i] = c
            if "lexsort" in USE:
                k = flat
            if arm != "none":
                hit = (1,) if arm == "plant3" else (1, 2, 3)
                p = [min(1.0, p[i] + .08) if k[i] in hit else p[i] for i in range(n)]
        else:
            tied = arm.startswith("tied_")
            for s in groups[arm.split("_")[-1]]:
                if tied:
                    z = rng.gauss(0, 1)
                    zk, zq = [0.0, z, z, z], z
                    if "tied" in USE:
                        zk = [rng.gauss(0, 1) for _ in range(4)]
                        zq = (sum(zk[1:]) / 3 - zk[0]) * math.sqrt(3) / 2
                else:
                    zk, zq = [rng.gauss(0, 1) for _ in range(4)], rng.gauss(0, 1)
                w = [weight[c] * math.exp(zk[c]) for c in range(4)]
                for i in s:
                    k[i] = rng.choices((0, 1, 2, 3), w)[0]
                    base = min(.9, max(.02, share[i])) if "clip" in USE else share[i]
                    if 0 < base < 1:
                        p[i] = expit(math.log(base / (1 - base)) + zq)
        return k, [int(rng.random() < p[i]) for i in range(n)]

    def call(arm, run, name, k, q, shuffled):
        t = Test(st[name], k, q)
        cp = t.chi_p()
        if not (.03 <= cp <= .08) and not shuffled:
            return cp <= .05, cp
        b, _ = t.shuffle(random.Random(f"t1273 shuffle {arm} {run} {name}"), stop=NSHUF // 20)
        return b < NSHUF // 20, cp

    out = {"arms": {}, "shuffled_calls": 0}
    for arm in ("plant", "none", "word") if diag else ARMS + ("plant3",):
        runs = 1000 if arm in ("plant", "plant3") else 2000 if diag and arm == "word" else NRUN
        rows = []
        for run in range(runs):
            k, q = draw(arm, random.Random(f"t1273 gate {arm} {run}"))
            row = {}
            for name in "ABC":
                row[name], cp = call(arm, run, name, k, q, False)
                out["shuffled_calls"] += .03 <= cp <= .08
            rows.append(row)
        counts = {}
        for label, m in (("200", 200), ("all", runs)):
            r = rows[:m]
            counts[label] = {"runs": m, "A": sum(x["A"] for x in r), "B": sum(x["B"] for x in r),
                             "C": sum(x["C"] for x in r), "AB": sum(x["A"] and x["B"] for x in r),
                             "ABC": sum(x["A"] and x["B"] and x["C"] for x in r)}
        out["arms"][arm] = counts
        print(arm, counts, file=sys.stderr, flush=True)

    if diag:
        return out
    rng = random.Random("t1273 check")
    agree = done = 0
    while done < NCHECK:
        arm, run, name = rng.choice(ARMS), rng.randrange(NRUN), rng.choice("ABC")
        k, q = draw(arm, random.Random(f"t1273 gate {arm} {run}"))
        t = Test(st[name], k, q)
        if .03 <= t.chi_p() <= .08:
            continue
        done += 1
        agree += call(arm, run, name, k, q, True)[0] == (t.chi_p() <= .05)
    out["shortcut_check"] = {"agree": agree, "of": NCHECK}
    return out


if __name__ == "__main__":
    USE.update(sys.argv[3:])
    if "reviewed" in USE:
        USE.update(("next", "tilde", "tag", "clip", "tied"))
    res = score() if sys.argv[1] == "score" else gate(sys.argv[1] == "diag")
    Path(sys.argv[2]).write_text(json.dumps(res, indent=1) + "\n")
