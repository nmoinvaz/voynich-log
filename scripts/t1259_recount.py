"""T1259: independent recount of T725. Usage: t1259_recount.py DL OUT [--set name=value ...] [--trials N]

Defaults are the reviewed code's conventions (README, unstated steps); --set switches one to the other value."""
import collections, csv, json, math, random, re, sys
from fractions import Fraction
from pathlib import Path

FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt", "GC2a": "GC2a-n.txt"}
OPT = dict(
    pages="rv",           # rv | all
    continuing="block",   # block (has a next line in its paragraph) | all
    guessed="drop",       # drop | keep a first word judged the remainder of a split word
    nextline="need",      # need (next line's first word readable and not guessed) | any
    lastword="need",      # need (a continuing line's last word readable) | any
    opener="first_token", # first_token (the first word must be readable) | first_readable
    comma="split",        # split | join
    atpara="new",         # new (an @ locator starts a paragraph) | ignore
    alt="first",          # first | last reading of [a:b]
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
    t = re.sub(r"\[([^:\]]*)(?::([^\]]*))?\]", lambda m: m[1] if OPT["alt"] == "first" or m[2] is None else m[2].split(":")[-1], text)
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
            w = "".join(v101.get(u, "?") for u in re.findall(r"@\d{3};|.", w))
        out.append(w)
    return out


def load(dl, reading):
    """section -> (paragraph blocks, counts of inner words)."""
    v101 = json.loads(TABLE.read_text())["GC"] if reading == "GC2a" else None
    lang = {}
    out = {s: ([], collections.Counter()) for s in "AB"}
    previous = {s: None for s in "AB"}
    for n, raw in enumerate(open(dl / "ivtff" / FILES[reading], encoding="utf-8"), 1):
        raw = raw.rstrip("\n")
        h = HEAD.match(raw)
        if h:
            lang[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("L")
            continue
        m = LOCUS.match(raw)
        if not m or not m[4].startswith("P") or lang.get(m[1]) not in out:
            continue
        if OPT["pages"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", m[1]):
            continue
        s = lang[m[1]]
        blocks, vocab = out[s]
        toks = [w if re.fullmatch(r"[a-z]+", w) else None for w in words(m[5], v101)]
        if previous[s] != m[1] or "<%>" in m[5] or (OPT["atpara"] == "new" and m[3] == "@"):
            blocks.append((m[1], []))
        blocks[-1][1].append((toks, f"{FILES[reading]}:{n}"))
        vocab.update(w for w in toks[1:-1] if w)
        previous[s] = None if "<$>" in m[5] else m[1]
    assert out["A"][0] and out["B"][0], reading
    return out


def closing(word):
    rest = word[GLYPH.match(word).end():]
    m = UNIT.search(rest)
    if not m:
        return ""
    best = next(rest[i:] for i in range(len(rest)) if UNIT.fullmatch(rest[i:]))
    return best


def klass(u):
    return "short" if len(u) == 1 else "middle" if len(u) == 2 else "long"


def guessed(block, i, vocab):
    if OPT["guessed"] == "keep" or not i:
        return False
    w, prev = block[i][0], block[i - 1][0]
    if not w or not w[0] or not prev or not prev[-1]:
        return False
    return vocab[prev[-1] + w[0]] > vocab[w[0]] or not vocab[w[0]]


def sample(data, lang, which, nofirst=False, log=None):
    """Lines of a cell, each with the target word moved to the front."""
    blocks, vocab = data[lang]
    out = []
    for page, block in blocks:
        for i, (toks, at) in enumerate(block):
            drop = guessed(block, i, vocab)
            w = toks[drop:]
            last = i + 1 == len(block)
            if which == "Final":
                if not last or not w or not w[-1]:
                    continue
            else:
                if not w or (OPT["lastword"] == "need" and not w[-1]):
                    continue
                if OPT["continuing"] == "block":
                    if last:
                        continue
                    if OPT["opener"] == "first_token" and not w[0]:
                        continue
                    nxt = block[i + 1][0]
                    if OPT["nextline"] == "need" and (guessed(block, i + 1, vocab) or not nxt or not nxt[0]):
                        continue
                elif OPT["opener"] == "first_token" and not w[0]:
                    continue
            if nofirst and i == 0:
                continue
            w = [x for x in w if x]
            if len(w) < 4:
                continue
            if which == "Final":
                w = w[::-1]
            out.append(dict(page=page, at=at, words=w, units=[closing(x) for x in w],
                            dropped=toks[0] if drop else ""))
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
        out = []
        for w, o in sorted(opens.items(), key=lambda t: (-t[1], t[0]))[:5]:
            exp = sum((Fraction(r["words"].count(w), len(r["words"])) for r in self.rows if w in r["words"]), Fraction(0))
            out.append((w, o, exp))
        return out

    def extra(self, unit):
        """Every whole word of the unit: opens, expected count and extra openers."""
        opens = collections.Counter(r["words"][0] for r in self.rows if r["units"][0] == unit)
        exp = collections.defaultdict(Fraction)
        for r in self.rows:
            for w, u in zip(r["words"], r["units"]):
                if u == unit:
                    exp[w] += Fraction(1, len(r["words"]))
        return [(w, opens[w], exp[w]) for w in sorted(exp, key=lambda w: (exp[w] - opens[w], w))]

    def gate(self, rnd, trials):
        longs = [u for u in self.words if len(u) >= 3]
        unit = min(longs, key=lambda u: (-self.words[u], u))
        add = math.floor(float(self.expected[unit]) / 2 + .5)
        inventory = [[closing(w) for w in sorted(r["words"])] for r in self.rows]
        res = []
        for _ in range(trials):
            base = []
            for source in inventory:
                line = source.copy()
                i = rnd.randrange(len(line))
                line[0], line[i] = line[i], line[0]
                base.append(line)
            plain = self.test(collections.Counter(x[0] for x in base))[2]
            elig = [i for i, x in enumerate(base) if x[0] != unit and unit in x[1:]]
            done = len(elig) >= add
            opens = collections.Counter(x[0] for x in base)
            if done:
                for i in rnd.sample(elig, add):
                    rnd.choice([j for j in range(1, len(base[i])) if base[i][j] == unit])
                    opens[base[i][0]] -= 1
                    opens[unit] += 1
            call = self.test(opens)[2] if done else {}
            res.append(dict(found=call.get(unit) == "rise", other=sum(c == "rise" for u, c in call.items() if u != unit),
                            noisy=any(c != "-" for c in plain.values()), done=done))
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
    line_rows = [["cell", "file_line", "opener", "unit", "dropped"]]
    replay_rows = [["sample", "cell", "unit", "words", "expected", "added", "completed", "found", "other", "noisy"]]
    extra_rows = [["cell", "unit", "word", "opens", "expected", "extra"]]
    for samp, which, nofirst in (("First", "First", False), ("Final", "Final", False), ("NoFirst", "First", True)):
        for lang in "BA":
            for reading in FILES:
                name = f"{reading}-{lang}"
                cell = Cell(sample(data[reading], lang, which, nofirst))
                if samp == "First" and lang == "B":
                    line_rows += [[name, r["at"], r["words"][0], r["units"][0], r["dropped"]] for r in cell.rows]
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
                if samp == "First" and lang == "B":
                    for x in rows:
                        if x.get("call") == "rise":
                            extra_rows += [[name, x["unit"], w, o, fx(e, 4), fx(o - e, 4)]
                                           for w, o, e in cell.extra(x["unit"])]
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
                    unit, add, res = cell.gate(random.Random(725), 20)
                    replay_rows.append([samp, name, unit, cell.words[unit], fx(cell.expected[unit], 2), add,
                                        sum(t["done"] for t in res), sum(t["found"] for t in res),
                                        sum(t["other"] for t in res), sum(t["noisy"] for t in res)])
                print(samp, name, cell.L, flush=True)
    for fname, rows in (("cells.csv", cells_rows), ("words.csv", word_rows), ("gate.csv", gate_rows),
                        ("lines.csv", line_rows), ("replay.csv", replay_rows), ("extra.csv", extra_rows)):
        with open(out / fname, "w", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)


if __name__ == "__main__":
    main()
