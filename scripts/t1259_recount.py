"""T1259: independent recount of T725. Usage: t1259_recount.py DL OUT [--set name=value ...] [--trials N]"""
import collections, csv, json, random, re, sys
from fractions import Fraction
from pathlib import Path

FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt", "GC2a": "GC2a-n.txt"}
OPT = dict(
    pages="all",           # all | rv
    continuing="not_pend", # not_pend | all
    opener="first_readable",  # first_readable | first_token
    comma="split",         # split | join
    words_order="alpha",   # alpha | seen
)
HEAD = re.compile(r"<(f[^.>]+)>\s*<!(.*)>")
LOCUS = re.compile(r"<(f[^.>]+)\.(\d+[a-z]?),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
UNIT = re.compile(r"(?:[ao]?i*[nrlmsg]|y)$")
TABLE = Path(__file__).resolve().parent.parent / "results/t442/t442b_tables.json"


def low_priority():
    if sys.platform == "win32":
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        if not k.SetPriorityClass(k.GetCurrentProcess(), 0x4000):
            raise OSError("priority not set")


def words(text, v101):
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    t = re.sub(r"<!.*?>", "", t)
    t = t.replace("<->", ".").replace("<~>", ".")
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"[{}\s]", "", t)
    if OPT["comma"] == "join":
        t = t.replace(",", "")
    out = []
    for w in re.split(r"[.,]", t):
        if not w:
            continue
        if v101 is not None:
            w = "".join(v101.get(u, "?") for u in re.findall(r"@\d{3};|.", w)).lower()
        out.append(w)
    return out


def load(dl, reading):
    v101 = json.loads(TABLE.read_text())["GC"] if reading == "GC2a" else None
    lang, lines = {}, []
    for n, raw in enumerate(open(dl / "ivtff" / FILES[reading], encoding="utf-8"), 1):
        raw = raw.rstrip("\n")
        h = HEAD.match(raw)
        if h:
            lang[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("L")
            continue
        m = LOCUS.match(raw)
        if not m or not m[4].startswith("P"):
            continue
        if OPT["pages"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", m[1]):
            continue
        toks = words(m[5], v101)
        read = [w for w in toks if re.fullmatch(r"[a-z]+", w)]
        lines.append(dict(page=m[1], lang=lang.get(m[1]), at=f"{FILES[reading]}:{n}", words=read,
                          first_ok=bool(toks) and re.fullmatch(r"[a-z]+", toks[0]) is not None,
                          last_ok=bool(toks) and re.fullmatch(r"[a-z]+", toks[-1]) is not None,
                          pstart="<%>" in m[5], pend="<$>" in m[5]))
    assert lines, reading
    return lines


def closing(word):
    rest = word[GLYPH.match(word).end():]
    m = UNIT.search(rest)
    if not m:
        return ""
    best = next(rest[i:] for i in range(len(rest)) if UNIT.fullmatch(rest[i:]))
    return best


def klass(u):
    return "short" if len(u) == 1 else "middle" if len(u) == 2 else "long"


def sample(lines, lang, which, nofirst=False):
    """Lines of a cell, each with the target word moved to the front."""
    out = []
    for l in lines:
        if l["lang"] != lang or len(l["words"]) < 4 or (nofirst and l["pstart"]):
            continue
        if which == "First":
            if OPT["continuing"] == "not_pend" and l["pend"]:
                continue
            if OPT["opener"] == "first_token" and not l["first_ok"]:
                continue
            w = l["words"]
        else:
            if not l["pend"]:
                continue
            if OPT["opener"] == "first_token" and not l["last_ok"]:
                continue
            w = l["words"][::-1]
        out.append(dict(page=l["page"], at=l["at"], words=w, units=[closing(x) for x in w]))
    return out


class Null:
    """Exact count of openers carrying one unit when each line's opener is a random word of the line."""

    def __init__(self, pairs):
        dist, den = [1], 1
        for k, n in pairs:
            if not k:
                continue
            new = [0] * (len(dist) + 1)
            for j, v in enumerate(dist):
                new[j] += v * (n - k)
                new[j + 1] += v * k
            dist, den = new, den * n
        self.den, self.cum, self.cache = den, [], {}
        s = 0
        for v in dist:
            s += v
            self.cum.append(s)

    def p(self, obs):
        if obs not in self.cache:
            top = len(self.cum) - 1
            lo = self.cum[min(obs, top)]
            hi = self.den - (self.cum[obs - 1] if 0 < obs <= top else 0 if obs <= 0 else self.den)
            self.cache[obs] = min(1.0, 2 * min(lo, hi) / self.den)
        return self.cache[obs]


def bh(ps):
    order = sorted(ps, key=lambda u: (ps[u], u))
    adj, run, m = {}, 1.0, len(order)
    for i in range(m, 0, -1):
        run = min(run, ps[order[i - 1]] * m / i)
        adj[order[i - 1]] = run
    return adj


class Cell:
    def __init__(self, rows):
        self.rows = rows
        self.L = len(rows)
        self.words = collections.Counter(u for r in rows for u in r["units"])
        self.per_line = [collections.Counter(r["units"]) for r in rows]
        exp = collections.defaultdict(Fraction)
        by = collections.defaultdict(collections.Counter)
        for c, r in zip(self.per_line, rows):
            n = len(r["units"])
            for u, k in c.items():
                by[u, n][k] += 1
        for (u, n), ks in by.items():
            exp[u] += Fraction(sum(k * v for k, v in ks.items()), n)
        self.expected = exp
        self.nulls = {}

    def null(self, u):
        if u not in self.nulls:
            self.nulls[u] = Null([(c[u], len(r["units"])) for c, r in zip(self.per_line, self.rows)])
        return self.nulls[u]

    def test(self, opens):
        ps = {u: self.null(u).p(o) for u, o in opens.items() if u and o >= 30}
        adj = bh(ps)
        call = {u: ("rise" if opens[u] > self.expected[u] else "fall") if adj[u] <= .05 else "-" for u in ps}
        return ps, adj, call

    def score(self):
        opens = collections.Counter(r["units"][0] for r in self.rows)
        ps, adj, call = self.test(opens)
        lift = collections.defaultdict(Fraction)
        excess = Fraction(0)
        for c, r in zip(self.per_line, self.rows):
            n, first = len(r["units"]), r["units"][0]
            excess += len(first) - Fraction(sum(map(len, r["units"][1:])), n - 1)
            for u, k in c.items():
                if u:
                    lift[u] += len(u) * ((u == first) - Fraction(k, n)) * Fraction(n, n - 1)
        assert sum(lift.values()) == excess
        out = []
        for u in sorted(ps, key=lambda u: (-opens[u], u)):
            out.append(dict(unit=u, cls=klass(u), words=self.words[u], opens=opens[u], exp=self.expected[u],
                            length=lift[u] / self.L, p=ps[u], bhp=adj[u], call=call[u]))
        rest = [u for u in self.words if u and u not in ps]
        out.append(dict(unit=f"{len(rest)} others", cls="untested", words=sum(self.words[u] for u in rest),
                        opens=sum(opens[u] for u in rest), exp=sum((self.expected[u] for u in rest), Fraction(0)),
                        length=sum((lift[u] for u in rest), Fraction(0)) / self.L))
        out.append(dict(unit="no unit", cls="none", words=self.words[""], opens=opens[""], exp=self.expected[""],
                        length=Fraction(0)))
        return out, excess / self.L

    def openers(self, unit):
        opens = collections.Counter(r["words"][0] for r in self.rows if r["units"][0] == unit)
        order = list(opens)
        if OPT["words_order"] == "alpha":
            order.sort()
        order.sort(key=lambda w: -opens[w])
        out = []
        for w in order[:5]:
            exp = sum((Fraction(r["words"].count(w), len(r["words"])) for r in self.rows if w in r["words"]), Fraction(0))
            out.append((w, opens[w], exp))
        return out

    def gate(self, rnd, trials):
        longs = [u for u in self.words if len(u) >= 3]
        unit = max(longs, key=lambda u: (self.words[u], u))
        add = round(float(self.expected[unit]) / 2)
        lines = [sorted(r["words"]) for r in self.rows]
        lines = [[closing(w) for w in ws] for ws in lines]
        res = []
        for _ in range(trials):
            firsts = [us[rnd.randrange(len(us))] for us in lines]
            base = self.test(collections.Counter(firsts))[2]
            elig = [i for i, us in enumerate(lines) if firsts[i] != unit and unit in us]
            done = len(elig) >= add
            for i in rnd.sample(elig, min(add, len(elig))):
                firsts[i] = unit
            call = self.test(collections.Counter(firsts))[2]
            res.append(dict(found=call.get(unit) == "rise", other=sum(c == "rise" for u, c in call.items() if u != unit),
                            noisy=any(c != "-" for c in base.values()), done=done))
        return unit, add, res


def fx(x, d):
    return f"{float(x):.{d}f}"


def main():
    args = sys.argv[1:]
    dl, out = Path(args[0]), Path(args[1])
    trials = 400
    for i, a in enumerate(args):
        if a == "--set":
            k, v = args[i + 1].split("=")
            assert k in OPT, k
            OPT[k] = v
        if a == "--trials":
            trials = int(args[i + 1])
    low_priority()
    out.mkdir(parents=True, exist_ok=True)
    data = {r: load(dl, r) for r in FILES}
    cells_rows = [["sample", "cell", "lines", "pages", "closer_excess", "unit", "class", "words", "opens", "open_share",
                   "expected_share", "expected", "ratio", "points", "length", "p", "bh_p", "call"]]
    word_rows = [["sample", "cell", "unit", "word", "opens", "expected", "ratio"]]
    gate_rows = [["sample", "cell", "lines", "unit", "words", "expected", "added", "trials", "completed", "found",
                  "other_mean", "other_var", "noisy"]]
    line_rows = [["cell", "file_line", "opener", "unit"]]
    for samp, which, nofirst in (("First", "First", False), ("Final", "Final", False), ("NoFirst", "First", True)):
        for lang in "BA":
            for reading in FILES:
                name = f"{reading}-{lang}"
                cell = Cell(sample(data[reading], lang, which, nofirst))
                if samp == "First" and lang == "B":
                    line_rows += [[name, r["at"], r["words"][0], r["units"][0]] for r in cell.rows]
                rows, excess = cell.score()
                pages = len({r["page"] for r in cell.rows})
                for x in rows:
                    cells_rows.append([samp, name, cell.L, pages, f"{float(excess):+.6f}", x["unit"], x["cls"],
                                       x["words"], x["opens"], fx(100 * Fraction(x["opens"], cell.L), 2),
                                       fx(100 * x["exp"] / cell.L, 2), fx(x["exp"], 4),
                                       fx(x["opens"] / x["exp"], 3) if x["exp"] else "",
                                       f"{float(100 * (x['opens'] - x['exp']) / cell.L):+.2f}",
                                       f"{float(x['length']):+.4f}",
                                       f"{x['p']:.3g}" if "p" in x else "", f"{x['bhp']:.3g}" if "bhp" in x else "",
                                       x.get("call", "")])
                if samp != "NoFirst":
                    for x in rows:
                        if x.get("call") == "rise":
                            for w, o, e in cell.openers(x["unit"]):
                                word_rows.append([samp, name, x["unit"], w, o, fx(e, 2), fx(o / e, 3)])
                    unit, add, res = cell.gate(random.Random(f"t1259:{samp}:{name}"), trials)
                    mean = Fraction(sum(t["other"] for t in res), trials)
                    var = sum((t["other"] - mean) ** 2 for t in res) / trials
                    gate_rows.append([samp, name, cell.L, unit, cell.words[unit], fx(cell.expected[unit], 2), add,
                                      trials, sum(t["done"] for t in res), sum(t["found"] for t in res),
                                      fx(mean, 6), fx(var, 6), sum(t["noisy"] for t in res)])
                print(samp, name, cell.L, flush=True)
    for fname, rows in (("cells.csv", cells_rows), ("words.csv", word_rows), ("gate.csv", gate_rows),
                        ("lines.csv", line_rows)):
        with open(out / fname, "w", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)


if __name__ == "__main__":
    main()
