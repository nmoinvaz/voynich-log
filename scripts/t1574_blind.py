"""Blind pass of the T112 recount: repeat ratios for Voynich and thinned chant."""
import collections, csv, operator, os, random, re, statistics, sys

DL = os.path.expanduser("~/Source/voynich-log/dl")
UNITS, PAGE, SEEDS = 600000, 300, 20
LAGS = range(1, 11)
csv.field_size_limit(10**9)


def voynich():
    words = {"A": [], "B": []}
    lang = None
    for line in open(DL + "/ivtff/ZL3b-n.txt", encoding="utf-8", errors="replace"):
        head = re.match(r"<f[^.>]+>\s+<!(.*)>", line)
        if head:
            m = re.search(r"\$L=(\w)", head.group(1))
            lang = m.group(1) if m else None
            continue
        m = re.match(r"<f[^>]*\.[^>]*>\s*(.*)", line)
        if not m or lang not in words:
            continue
        t = re.sub(r"<[^>]*>", "", m.group(1))
        t = re.sub(r"\{[^}]*\}", "", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        words[lang] += [w for w in re.split(r"[.,\s]+", t) if w and "?" not in w]
    return words


def ratios(seq):
    obs = [0] * 11
    exp = [0.0] * 11
    for s in range(0, len(seq), PAGE):
        p = seq[s:s + PAGE]
        n = len(p)
        if n < 2:
            continue
        share = sum(c * (c - 1) for c in collections.Counter(p).values()) / (n * (n - 1))
        for d in LAGS:
            if n > d:
                obs[d] += sum(map(operator.eq, p, p[d:]))
                exp[d] += share * (n - d)
    r = [obs[d] / exp[d] for d in LAGS]
    return r[0], r[1], sum(r[2:]) / 8


class Chant:
    """Units of one coding, with the units that hold a repeated note marked."""

    def __init__(self, chants, split):
        self.units = []
        self.mixed = []  # (unit index, [(note, repeated)])
        for v in chants:
            prev = None
            for raw in split.split(v):
                notes = re.sub(r"[^89a-hj-s]", "", raw.lower()) if raw else ""
                if not notes:
                    continue
                flags = []
                for c in notes:
                    flags.append((c, c == prev))
                    prev = c
                if any(f for _, f in flags):
                    self.mixed.append((len(self.units), flags))
                self.units.append(notes)
            if len(self.units) >= UNITS * 1.6:
                break
        self.repeats = sum(f for _, fl in self.mixed for _, f in fl)

    def draws(self, seed):
        rng = random.Random(seed)
        return [(i, [rng.random() if f else 2.0 for _, f in fl], "".join(c for c, _ in fl))
                for i, fl in self.mixed]

    def merged(self, draws, q):
        out = self.units[:]
        for i, r, s in draws:
            out[i] = "".join([c for c, x in zip(s, r) if x >= q])
        out = [u for u in out if u]
        assert len(out) >= UNITS
        return out[:UNITS]


def match(chant, draws):
    lo, hi = 0.0, 1.0
    for _ in range(12):
        mid = (lo + hi) / 2
        if ratios(chant.merged(draws, mid))[0] > 1.25:
            lo = mid
        else:
            hi = mid
    q = (lo + hi) / 2
    return q, ratios(chant.merged(draws, q))


def main():
    print("kind,name,units,lag1,lag2,mean310")
    for k, w in voynich().items():
        print("voynich,%s,%d,%.4f,%.4f,%.4f" % ((k, len(w)) + ratios(w)))
    chants = [r["volpiano"] for r in csv.DictReader(open(DL + "/cantus/csv/chant.csv", encoding="utf-8"))
              if r["volpiano"]]
    print("note,volpiano chants,%d" % len(chants), flush=True)
    for name, split in (("word", re.compile(r"---")), ("neume", re.compile(r"-+"))):
        c = Chant(chants, split)
        d = c.draws(0)
        for i in range(11):
            print("sweep,%s q=%.1f,%d,%.4f,%.4f,%.4f" % ((name, i / 10, UNITS) + ratios(c.merged(d, i / 10))), flush=True)
        q, r = match(c, d)
        print("matched,%s q=%.4f,%d,%.4f,%.4f,%.4f" % ((name, q, UNITS) + r), flush=True)
        runs = [(q, r)] + [match(c, c.draws(s)) for s in range(1, SEEDS)]
        cols = [[x[0] for x in runs]] + [[x[1][j] for x in runs] for j in range(3)]
        for lab, fn in (("mean", statistics.mean), ("sd", statistics.stdev)):
            v = [fn(col) for col in cols]
            print("%s,%s q=%.5f,%d,%.5f,%.5f,%.5f" % ((lab, name, v[0], UNITS) + tuple(v[1:])), flush=True)


main()
