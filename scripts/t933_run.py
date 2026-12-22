"""T933: do longer Voynich words have shorter inner syllables? Redesign of T932. Plan: results/t933/plan.md.
Usage: t933_run.py DL REPO OUTDIR STEP
STEP: gate | score | beside
gate reads only the manuscript's type counts per syllable count. score and beside refuse unless plan.sha256 matches plan.md
and every gate row passed."""
import csv, hashlib, random, sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t859_surprisal as B
from t884_reader import bible_tokens
from t932_run import NWORDS, OFFSETS, UNITS, call, chain, manuscript, redraw, slope, sukhotin, syllables, write

SEED = 933
NCHAIN = 20


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


def split(words, units):
    return [tuple(UNITS[units].findall(w)) for w in words]


def vowel_units(types, vowels):
    """The eva vowel set, plus each run unit of a vowel letter."""
    return vowels | {u for t in types for u in t if len(set(u)) == 1 and u[0] in vowels}


def points(words, units):
    """(syllable count capped at 5, mean inner syllable length) of each type with 3 or more, the type count and the vowels.
    words are strings."""
    vowels = sukhotin(sorted(set(split(words, "eva"))))
    types = sorted(set(split(words, units))); vowels = vowel_units(types, vowels); x, y = [], []
    for t in types:
        s = syllables(t, vowels)
        if len(s) >= 3: x.append(min(len(s), 5)); y.append(sum(s[1:-1]) / (len(s) - 2))
    return np.array(x, float), np.array(y), len(types), vowels


def words_of(pages, lang=None, without=None):
    return [w for p, l, ws in pages if p != without and lang in (None, l) for w in ws]


def chain_words(words, order, ntok, rng):
    """A glyph chain on words split into eva units, returned as strings."""
    return ["".join(t) for t in chain(split(words, "eva"), order, ntok, rng)]


def controls(dl, repo):
    """(row, name, words) for every control text."""
    for lang in B.NAT:
        w = bible_tokens(dl, lang)[0]
        for f in OFFSETS:
            a = int(f * len(w))
            if a + NWORDS <= len(w): yield "bible", f"{lang}-{f}", w[a:a + NWORDS]
    naibbe = [x for l in B.naibbe(repo) for x in l]
    for f in OFFSETS:
        a = int(f * len(naibbe))
        yield "naibbe", f"naibbe-{f}", naibbe[a:a + NWORDS]
    latin = bible_tokens(dl, "Latin")[0][:NWORDS]
    for order in (1, 2, 3):
        # Latin letters are one unit each, not eva units
        for i in range(NCHAIN):
            yield f"chain{order}", f"chain{order}:{i}", chain([tuple(x) for x in latin], order, NWORDS, prand(f"chain{order}:{i}"))


def measure_control(row, words):
    """Naibbe is Voynich-like text in eva units; Bibles and chains on Latin are one unit per letter."""
    if row == "naibbe":
        x, y, *_ = points(words, "eva"); return x, y
    types = sorted(set(map(tuple, words))); vowels = sukhotin(types); x, y = [], []
    for t in types:
        s = syllables(t, vowels)
        if len(s) >= 3: x.append(min(len(s), 5)); y.append(sum(s[1:-1]) / (len(s) - 2))
    return np.array(x, float), np.array(y)


def gate(dl, repo, out):
    counts = [["reading", "units", "types", "syl3", "syl4", "syl5plus", "vowels"]]; got = {}
    for reading, pages in manuscript(dl).items():
        for units in UNITS:
            x, _, n, vowels = points(words_of(pages), units)
            got[reading, units] = [n] + [int((x == k).sum()) for k in (3, 4, 5)]
            counts.append([reading, units] + got[reading, units] + [" ".join(sorted(vowels))])
        assert got[reading, "eva"] == got[reading, "runs"]
    margins = dict(zip((3, 4, 5), got["ZL3b", "eva"][1:]))
    write(out / "counts.csv", counts)
    texts = [["row", "text", "types3plus", "b", "se", "natural_like", "off_natural"]]; rates = defaultdict(list)
    for row, name, words in controls(dl, repo):
        x, y = measure_control(row, words); b, se = slope(x, y)
        nat, off = redraw(x, y, margins, nrng(f"redraw:{name}"))
        rates[row].append((nat, off))
        texts.append([row, name, len(x), f"{b:.5f}", f"{se:.5f}", f"{nat:.4f}", f"{off:.4f}"])
    write(out / "controls.csv", texts)
    rules = {"bible": lambda n, o: n >= .65 and o <= .05, "naibbe": lambda n, o: o >= .95, "chain1": lambda n, o: n <= .10}
    rows = [["row", "texts", "natural_like", "off_natural", "gate"]]
    for row, v in rates.items():
        n, o = (float(np.mean([a[i] for a in v])) for i in (0, 1))
        rows.append([row, len(v), f"{n:.4f}", f"{o:.4f}", ("pass" if rules[row](n, o) else "fail") if row in rules else "beside"])
    write(out / "gate.csv", rows)
    for r in counts + rows: print(*r)


def passed(out):
    want = (out / "plan.sha256").read_text().split()[0]
    if hashlib.sha256((out / "plan.md").read_bytes()).hexdigest() != want: sys.exit("plan.md changed")
    with open(out / "gate.csv") as f: rows = list(csv.DictReader(f))
    ok = {r["row"] for r in rows if r["gate"] == "pass"}
    return ok == {"bible", "naibbe", "chain1"} and not any(r["gate"] == "fail" for r in rows)


HEAD = ["types3plus", "syl3", "syl4", "syl5plus", "b", "se", "call", "vowels"]


def measure(words, units):
    x, y, _, vowels = points(words, units); b, se = slope(x, y)
    return [len(x), int((x == 3).sum()), int((x == 4).sum()), int((x == 5).sum()), f"{b:.5f}", f"{se:.5f}", call(b, se),
            " ".join(sorted(vowels))]


def score(dl, out):
    if not passed(out):
        (out / "verdict.txt").write_text("control-failed\n"); sys.exit("gate failed")
    rows = [["reading", "units"] + HEAD]
    for reading, pages in manuscript(dl).items():
        for units in UNITS: rows.append([reading, units] + measure(words_of(pages), units))
    calls = [r[2 + HEAD.index("call")] for r in rows[1:]]
    verdict = ("supported" if all(c == "natural-like" for c in calls) else
               "refuted" if all(c == "off-natural" for c in calls) else "undecided")
    write(out / "results.csv", rows)
    (out / "verdict.txt").write_text(verdict + "\n")
    for r in rows: print(*r)
    print("verdict", verdict)


def beside(dl, out):
    if not passed(out): sys.exit("gate failed")
    ms = manuscript(dl)
    rows = [["row", "reading", "units"] + HEAD]
    chains = [["reading", "units", "chains", "b_mean", "b_min", "b_max", "natural_like", "off_natural"]]
    for reading, pages in ms.items():
        for units in UNITS:
            for lang in ("A", "B"): rows.append([lang, reading, units] + measure(words_of(pages, lang=lang), units))
            rows.append(["no-fRos", reading, units] + measure(words_of(pages, without="fRos"), units))
        words = words_of(pages)
        texts = [chain_words(words, 2, len(words), prand(f"beside:{reading}:{i}")) for i in range(NCHAIN)]
        for units in UNITS:
            got = []
            for t in texts:
                x, y, *_ = points(t, units); got.append(slope(x, y))
            b = [g[0] for g in got]; c = Counter(call(*g) for g in got)
            chains.append([reading, units, NCHAIN, f"{np.mean(b):.5f}", f"{min(b):.5f}", f"{max(b):.5f}", c["natural-like"], c["off-natural"]])
    write(out / "beside.csv", rows); write(out / "chain.csv", chains)
    for r in rows + chains: print(*r)


if __name__ == "__main__":
    dl, repo, out, step = sys.argv[1:5]
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    if step == "gate": gate(dl, repo, out)
    elif step == "score": score(dl, out)
    elif step == "beside": beside(dl, out)
    else: sys.exit(__doc__)
