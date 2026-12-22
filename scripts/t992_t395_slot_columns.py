"""T395: did the scribe choose each column of his word table on its own (a volvelle's rings, the digits of a number, a table's
coordinates), or are the columns chosen together, as when spelling words?
Slots follow Stolfi's layers: a word is crust prefix, mantle prefix, core, mantle suffix, crust suffix. Core: one gallows unit
(k t p f ckh cth cph cfh). Mantle: ch, sh, e. Crust: every other unit. With a core, the units before it are crust then mantle and those
after it mantle then crust. Without a core, a mantle block goes to the mantle suffix (chedy is the tail of qokchedy) and leading crust
to the crust prefix; a crust-only word goes to the crust suffix. A word with two cores, or crust and mantle out of that order, does not
conform; coverage is reported. Each slot's value is its string (or empty).
Dependence: TC = sum of slot entropies minus the joint entropy over tokens; the null shuffles each slot's values across tokens on its
own (20 times), which keeps every column's use and breaks their ties. D = (TC - null TC) / sum of slot entropies. Sparsity S = word
types attested / mean types in the null copies.
Comparators: Korean syllable blocks (initial, vowel, final jamo; a phonetic slot script), Latin and Italian syllables (onset,
nucleus, coda), the Timm generator text (same parse), and independent columns drawn from each Voynich cell's slot marginals.
Rule, fixed before running. Calibration: independent columns give |D| <= .02 and S .9-1.1; Korean, Latin and Italian syllables give
D >= .05. Voynich (ZL, IT2a x A, B): "independent columns" if D <= .02 and S >= .8 in all four; "bound, as in spelling" if D >= .05 in
all four; otherwise undecided. Comparisons with Timm and the syllable scripts are descriptive.
Usage: t395_slot_columns.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
import vx  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402

FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
CORE, MANTLE = {"k", "t", "p", "f", "ckh", "cth", "cph", "cfh"}, {"ch", "sh", "e"}
SLOTS = ["crust prefix", "mantle prefix", "core", "mantle suffix", "crust suffix"]
NSH, NW, SEED = 20, 40000, 395
VOW = set("aeiouy")


def layer(g): return "C" if g in CORE else "M" if g in MANTLE else "K"


def parse(u):
    """Units -> 5 slot strings, or None if the word does not conform."""
    L = [layer(g) for g in u]
    if L.count("C") > 1: return None
    def split(part, lay, order):
        """part must be all of order[0] then all of order[1]; returns the two strings."""
        k = 0
        while k < len(part) and lay[k] == order[0]: k += 1
        if any(x != order[1] for x in lay[k:]): return None
        return "".join(part[:k]), "".join(part[k:])
    if "C" in L:
        c = L.index("C"); a = split(u[:c], L[:c], "KM"); b = split(u[c + 1:], L[c + 1:], "MK")
        if a is None or b is None: return None
        return (a[0], a[1], u[c], b[0], b[1])
    if "M" not in L: return ("", "", "", "", "".join(u))
    i = L.index("M"); j = len(L) - L[::-1].index("M")
    if any(x != "M" for x in L[i:j]): return None
    return ("".join(u[:i]), "", "", "".join(u[i:j]), "".join(u[j:]))


def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())


def tc(rows):
    k = len(rows[0]); marg = sum(H(collections.Counter(r[i] for r in rows)) for i in range(k))
    return marg - H(collections.Counter(rows)), marg


def dep(rows, rnd):
    t, marg = tc(rows); cols = list(zip(*rows)); nt, ny = [], []
    for _ in range(NSH):
        sh = [rnd.sample(c, len(c)) for c in cols]; r2 = list(zip(*sh)); nt.append(tc(r2)[0]); ny.append(len(set(r2)))
    return dict(D=(t - sum(nt) / NSH) / marg, S=len(set(rows)) / (sum(ny) / NSH), TC=t, H=marg, n=len(rows), k=len(rows[0]))


def pair_mi(rows, rnd):
    k = len(rows[0]); out = {}
    for i in range(k):
        for j in range(i + 1, k):
            a = [(r[i], r[j]) for r in rows]; hi, hj = H(collections.Counter(x for x, _ in a)), H(collections.Counter(y for _, y in a))
            mi = hi + hj - H(collections.Counter(a)); nul = []
            for _ in range(5):
                ys = rnd.sample([y for _, y in a], len(a)); nul.append(hi + hj - H(collections.Counter(zip([x for x, _ in a], ys))))
            out[(i, j)] = (mi - sum(nul) / 5) / (min(hi, hj) or 1)
    return out


def korean(bib):
    out = []
    for w in bible_u(bib, "Korean")[:NW]:
        for ch in w:
            o = ord(ch) - 0xAC00
            if 0 <= o < 11172: out.append((o // 588, (o % 588) // 28, o % 28))
    return out


def syllables(bib, lang):
    out = []
    for w in bible_u(bib, lang)[:NW]:
        s = "".join(c for c in unicodedata.normalize("NFD", w.lower()) if "a" <= c <= "z")
        if not s: continue
        runs, cur = [], ""
        for ch in s:
            if cur and ((ch in VOW) != (cur[-1] in VOW)): runs.append(cur); cur = ""
            cur += ch
        runs.append(cur)
        nuclei = [i for i, r in enumerate(runs) if r[0] in VOW]
        if not nuclei: continue
        for n_, i in enumerate(nuclei):
            before = runs[i - 1] if i > 0 and runs[i - 1][0] not in VOW else ""
            after = runs[i + 1] if i + 1 < len(runs) and runs[i + 1][0] not in VOW else ""
            onset = before if n_ == 0 else before[-1:]
            coda = after if n_ == len(nuclei) - 1 else after[:-1]
            out.append((onset, runs[i], coda))
    return out


def timm(repo):
    p = repo / "voynich_phase6/data/timm_generated_text.txt"
    return [vx.glyphs(w) for l in open(p) if not l.startswith("#") for w in l.split() if w.isalpha()]


def voy(ws):
    p = [parse(u) for u in ws]; return [x for x in p if x], sum(x is not None for x in p) / len(p)


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); rnd = random.Random(SEED)
    cells = {}
    for k, f in FILES.items():
        L = lines(repo / f)
        for lg in "AB": cells[f"{k} {lg}"] = [list(w) for l in L if l[0] == lg for w in l[2]]
    res, cov = {}, {}
    for name, ws in cells.items():
        rows, cov[name] = voy(ws); res[f"Voynich {name}"] = dep(rows, rnd)
    calib = {}
    for name, ws in cells.items():
        rows, _ = voy(ws); cols = list(zip(*rows)); ind = [tuple(rnd.choice(c) for c in cols) for _ in rows]
        calib[f"Independent columns ({name} marginals)"] = dep(ind, rnd)
    tr, cov["Timm"] = voy(timm(repo)); ref = {"Timm generator": dep(tr, rnd), "Korean syllable blocks": dep(korean(bib), rnd)}
    for lg in ("Latin", "Italian"): ref[f"{lg} syllables"] = dep(syllables(bib, lg), rnd)
    cal_ok = all(abs(r["D"]) <= .02 and .9 <= r["S"] <= 1.1 for r in calib.values()) and \
        all(ref[x]["D"] >= .05 for x in ("Korean syllable blocks", "Latin syllables", "Italian syllables"))
    vs = [r for n, r in res.items()]
    if not cal_ok: verdict = "control-failed"
    elif all(r["D"] <= .02 and r["S"] >= .8 for r in vs): verdict = "independent columns"
    elif all(r["D"] >= .05 for r in vs): verdict = "bound, as in spelling"
    else: verdict = "undecided"
    md = ["## T395: slot columns, chosen on their own or together?\n",
          "Slots (Stolfi's layers): " + ", ".join(SLOTS) + ". Coverage (tokens that conform): " + ", ".join(f"{k} {v:.1%}" for k, v in cov.items()) + ".\n",
          "| Text | Slots | Tokens | Sum of slot entropies (bits) | TC (bits) | D (excess / sum) | Sparsity S |", "|---|---:|---:|---:|---:|---:|---:|"]
    for grp in (res, calib, ref):
        for n, r in grp.items(): md.append(f"| {n} | {r['k']} | {r['n']:,} | {r['H']:.6f} | {r['TC']:.6f} | {r['D']:.6f} | {r['S']:.6f} |")
    md.append(f"\nCalibration: {'pass' if cal_ok else 'FAIL'}.\n")
    md += ["### Which columns are tied (excess MI over the smaller slot entropy, ZL)\n", "| Pair | ZL A | ZL B | Timm |", "|---|---:|---:|---:|"]
    pm = {n: pair_mi(voy(cells[n])[0], rnd) for n in ("ZL A", "ZL B")}; pm["Timm"] = pair_mi(tr, rnd)
    for (i, j) in pm["ZL A"]: md.append(f"| {SLOTS[i]} – {SLOTS[j]} | {pm['ZL A'][(i, j)]:.6f} | {pm['ZL B'][(i, j)]:.6f} | {pm['Timm'][(i, j)]:.6f} |")
    md.append(f"\nVerdict: {verdict}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
