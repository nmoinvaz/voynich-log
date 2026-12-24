"""T1768 loaders and statistic; see results/t1768/plan.md."""
import collections, hashlib, html, math, random, re, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
_HOME_DL = Path.home() / "Source/voynich-log/dl"
# the shared modules read these paths from argv when imported
_argv, sys.argv = sys.argv, [sys.argv[0], str(Path(__file__).parent.parent), str(_HOME_DL / "bible"), "unused", str(_HOME_DL)]
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t392_cv_language import SKIP, alphabetic, norm  # noqa: E402
sys.argv = _argv

DL = _HOME_DL
BIBLES, OUT = DL / "bible", Path(__file__).resolve().parent.parent / "results/t1768"
MINW, MINE, MINQ, MINLANG, BAR, SEED = 40000, 20, 30, 60, .40, 1768
SEEN = ("Coptic-NT", "Latin")
CONTROL = ("English", "German", "French", "Spanish", "Dutch")
STOPS = ".։۔׃܁܂"
SHA = {"ZL3b-n": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
       "IT2a-n": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"}


def names():
    """T402's selection, without tokenized copies."""
    out = []
    for p in sorted(BIBLES.glob("*.xml")):
        if p.stem.endswith("-tok") or p.stem in SKIP: continue
        ws = [x for x in (norm(w) for w in bible_u(BIBLES, p.stem)) if x]
        if len(ws) >= MINW and alphabetic(ws): out.append(p.stem)
    return out


def sentences(name):
    raw = (BIBLES / f"{name}.xml").read_text(encoding="utf-8")
    segs = re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S)
    return split(" ".join(html.unescape(s) for s in segs), STOPS + (":" if name == "Armenian-PART" else ""))


def split(text, stops):
    text = unicodedata.normalize("NFD", text.lower())
    table = {}
    for c in set(text):
        cat = unicodedata.category(c)[0]
        table[ord(c)] = "\0" if c in stops else None if cat == "M" else c if cat == "L" else " "
    return [ws for ws in (part.split() for part in text.translate(table).split("\0")) if ws]


def voynich():
    out = {}
    for key, f in (("ZL", "ZL3b-n"), ("IT", "IT2a-n")):
        path = DL / f"ivtff/{f}.txt"
        assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA[f], f
        L = lines(path)
        for lg in "AB": out[f"{key} {lg}"] = [[tuple(w) for w in l[2]] for l in L if l[0] == lg]
    return out


def recut(sents, rng):
    out = []
    for s in sents:
        letters = "".join(s)
        cuts = [0, *sorted(rng.sample(range(1, len(letters)), len(s) - 1)), len(letters)]
        out.append([letters[a:b] for a, b in zip(cuts, cuts[1:])])
    return out


def count(sents):
    across, inside = collections.Counter(), collections.Counter()
    for s in sents:
        across.update((a[-1], b[0]) for a, b in zip(s, s[1:]))
        for w in s: inside.update(zip(w, w[1:]))
    return across, inside


def expected(table):
    n = sum(table.values()); rows, cols = collections.Counter(), collections.Counter()
    for (x, y), c in table.items(): rows[x] += c; cols[y] += c
    return {(x, y): rows[x] * cols[y] / n for x in rows for y in cols}


def cells(across, inside):
    """Qualifying pairs as (pair, across log O/E, inside log O/E)."""
    ea, ei = expected(across), expected(inside)
    keys = sorted(k for k, e in ea.items() if e >= MINE and ei.get(k, 0) >= MINE)
    return [(k, math.log(across[k] / ea[k]) if across[k] else -math.inf, math.log((inside[k] + .5) / ei[k])) for k in keys]


def ranks(v):
    order = sorted(range(len(v)), key=v.__getitem__); out = [0.] * len(v); i = 0
    while i < len(order):
        j = i
        while j < len(order) and v[order[j]] == v[order[i]]: j += 1
        for k in order[i:j]: out[k] = (i + j - 1) / 2
        i = j
    return out


def spearman(a, b):
    ra, rb = ranks(a), ranks(b); m = (len(a) - 1) / 2
    num = math.fsum((x - m) * (y - m) for x, y in zip(ra, rb))
    return num / math.sqrt(math.fsum((x - m) ** 2 for x in ra) * math.fsum((y - m) ** 2 for y in rb))


def rho(C):
    return spearman([c[1] for c in C], [c[2] for c in C])


def start_share(sents):
    ws = [w for s in sents for w in s][:120000]; c = collections.Counter(ws)
    base = [w for w, n in c.items() if n >= 2 and len(w) >= 4]
    return sum(any(len(w) - k >= 3 and w[k:] in c for k in (1, 2)) for w in base) / len(base)


def self_test():
    assert abs(spearman([1, 2, 3, 4], [1, 3, 2, 4]) - .8) < 1e-12
    assert ranks([2, -math.inf, 2, 5, -math.inf]) == [2.5, .5, 2.5, 4, .5]
    assert split("Ab, cd. E\u0301f 3gh", ".") == [["ab", "cd"], ["ef", "gh"]]
    across, inside = count([["ab", "ba", "ab"]])
    assert across == {("b", "b"): 1, ("a", "a"): 1} and inside == {("a", "b"): 2, ("b", "a"): 1}
    assert expected(across)[("a", "b")] == .5
    r = recut([["abc", "de", "f"]], random.Random(1))
    assert len(r[0]) == 3 and "".join(r[0]) == "abcdef" and all(r[0])
