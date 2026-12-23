"""T1632: loader, stratified chi-square over df, within-stratum token permutation and planted copies.

The rules are in results/t1632/plan.md. Run as a script for the self-test.
"""
import hashlib, json, random, re, sys
from array import array
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t442_ivtff as V  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FILES = {"ZL3b": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
         "GC2a": "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f"}
VOWELS = "eoay"
MATCH = re.compile(r"(?:ch|sh)([eoay])")
MIN_N, MIN_PAGES, SEED, PERMS, GAP = 20, 30, 1632, 10000, .10
ALPHA, DRAWS = .01, 20


def load(dl, name, vowels=VOWELS):
    """Strata in sorted order as (key, pages); a page is (page id, counts per vowel). Pages under MIN_N are dropped."""
    path = Path(dl) / "ivtff" / f"{name}-n.txt"
    if hashlib.sha256(path.read_bytes()).hexdigest() != FILES[name]:
        raise SystemExit(f"{name}: unexpected SHA-256")
    table = json.loads((ROOT / "results/t442/t442b_tables.json").read_text())["GC"] if name == "GC2a" else None
    meta, loci = V.read(path)
    counts = {}
    for locus in loci:
        if locus["ltype"][0] != "P": continue
        c = counts.setdefault(locus["page"], [0] * len(vowels))
        for t in locus["toks"]:
            word = V.eva_word(t, table) if table else "".join(t)
            for v in MATCH.findall(word):
                if v in vowels: c[vowels.index(v)] += 1
    strata = {}
    for page, c in counts.items():
        if sum(c) >= MIN_N:
            key = tuple(meta[page].get(f, "?") for f in "ILH")
            strata.setdefault(key, []).append((page, c))
    return sorted(strata.items())


def table_of(pages):
    """(page sizes, one byte of vowel code per unit, in page order)."""
    sizes = [sum(c) for _, c in pages]
    units = b"".join(bytes([v]) * n for _, c in pages for v, n in enumerate(c))
    return sizes, units


def shape(sizes, units, k):
    """(present vowel codes with their weights N/C_v, df)."""
    weights = [(v, len(units) / units.count(v)) for v in range(k) if units.count(v)]
    return weights, (len(sizes) - 1) * (len(weights) - 1)


def chi2(sizes, units, weights):
    total, a = 0.0, 0
    for n in sizes:
        seg = units[a:a + n]
        a += n
        s = 0.0
        for v, w in weights:
            c = seg.count(v)
            s += c * c * w
        total += s / n
    return total - len(units)


class Shuffler:
    """Uniform permutation of a stratum's units: sort 56 random bits with the vowel code in the low byte."""

    def __init__(self, units):
        self.size = 8 * len(units)
        labels = bytearray(self.size)
        labels[0::8] = units
        self.labels = int.from_bytes(labels, "little")
        self.mask = int.from_bytes((b"\x00" + b"\xff" * 7) * len(units), "little")

    def __call__(self, rng):
        x = (int.from_bytes(rng.randbytes(self.size), "little") & self.mask) | self.labels
        keys = array("Q")
        keys.frombytes(x.to_bytes(self.size, "little"))
        return array("Q", sorted(keys)).tobytes()[0::8]


def usable(strata, k):
    """Strata that carry degrees of freedom, as (key, sizes, units, weights, df)."""
    out = []
    for key, pages in strata:
        sizes, units = table_of(pages)
        weights, df = shape(sizes, units, k)
        if df > 0: out.append((key, sizes, units, weights, df))
    return out


def score(strata, k=len(VOWELS), perms=PERMS, keep=False):
    """Pooled and per-stratum chi-square over df, each with its permutation p."""
    used = usable(strata, k)
    rng = random.Random(SEED)
    shufflers = [Shuffler(u[2]) for u in used]
    obs = [chi2(sizes, units, weights) for _, sizes, units, weights, _ in used]
    hits, stratum_hits, null = 0, [0] * len(used), []
    df = sum(u[4] for u in used)
    for _ in range(perms):
        total = 0.0
        for i, (_, sizes, _, weights, _) in enumerate(used):
            x = chi2(sizes, shufflers[i](rng), weights)
            stratum_hits[i] += x >= obs[i] - 1e-7
            total += x
        hits += total >= sum(obs) - 1e-7
        if keep: null.append(total / df)
    out = dict(ratio=sum(obs) / df, chi2=sum(obs), df=df, hits=hits, p=(1 + hits) / (1 + perms),
               pages=sum(len(u[1]) for u in used), units=sum(len(u[2]) for u in used),
               strata=[dict(section=key[0], language=key[1], hand=key[2], pages=len(sizes), units=len(units),
                            ratio=o / d, df=d, p=(1 + h) / (1 + perms))
                       for (key, sizes, units, _, d), o, h in zip(used, obs, stratum_hits)])
    if keep: out["null"] = null
    return out


def plant_mixes(units, k):
    """Two vowel mixes around the stratum mix whose e shares differ by GAP."""
    q = [units.count(v) / len(units) for v in range(k)]
    low = min(max(0.0, q[0] - GAP / 2), 1.0 - GAP)
    rest = 1 - q[0]
    return [[e] + [q[v] * (1 - e) / rest if rest else 0.0 for v in range(1, k)] for e in (low, low + GAP)]


def planted(strata, rng, k=len(VOWELS)):
    """Every page takes one of the two mixes by a fair coin and redraws its units from it."""
    out = []
    for key, pages in strata:
        _, units = table_of(pages)
        mixes = plant_mixes(units, k)
        new = []
        for page, c in pages:
            drawn = rng.choices(range(k), weights=mixes[rng.getrandbits(1)], k=sum(c))
            new.append((page, [drawn.count(v) for v in range(k)]))
        out.append((key, new))
    return out


def shuffled(strata, rng, k=len(VOWELS)):
    """The units of each stratum permuted between its pages, page sizes kept."""
    out = []
    for key, pages in strata:
        sizes, units = table_of(pages)
        mixed, a, new = Shuffler(units)(rng), 0, []
        for (page, _), n in zip(pages, sizes):
            seg = mixed[a:a + n]
            a += n
            new.append((page, [seg.count(v) for v in range(k)]))
        out.append((key, new))
    return out


def selftest():
    sizes, units = [3, 5], bytes([0, 0, 1, 0, 1, 1, 1, 1])
    weights, df = shape(sizes, units, 4)
    table = [[2, 1], [1, 4]]
    want = sum((table[i][v] - sizes[i] * t / 8) ** 2 / (sizes[i] * t / 8)
               for i in range(2) for v, t in enumerate((3, 5)))
    assert df == 1 and abs(chi2(sizes, units, weights) - want) < 1e-12
    rng, shuffle = random.Random(1), Shuffler(units)
    first = [0] * 4
    for _ in range(20000):
        s = shuffle(rng)
        assert sorted(s) == sorted(units)
        first[s[:3].count(0)] += 1
    # hypergeometric: 3 of 8 units, 3 of them zeros
    for got, want in zip(first, (10 / 56, 30 / 56, 15 / 56, 1 / 56)):
        assert abs(got / 20000 - want) < .01, first
    low, high = plant_mixes(bytes([0] * 1 + [1] * 49), 4)
    assert low[0] == 0 and high[0] == GAP and abs(sum(high) - 1) < 1e-12
    assert MATCH.findall("chocthosheeckhocphachecthhoch'oshshychal") == ["o", "e", "e", "y", "a"]
    print("self-test passed")


if __name__ == "__main__":
    selftest()
