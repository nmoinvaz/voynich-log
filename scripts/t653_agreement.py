"""Agreement of first glyphs by position on equal-length transcription lines."""
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from random import Random
import re
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t637_openings as gc
from t636_roles import row, table

REF = gc.RESULTS / "t632/t632.md"
GROUP = "Paragraph later"


def opening(word):
    return gc.shares.old.vx.glyphs(word)[0] if re.fullmatch("[a-z]+", word) else None


def read(path, conversion=None):
    headers, rows = gc.iv.read(path)
    lines = {}
    for loc in rows:
        if not loc["ltype"].startswith("P"):
            continue
        key = loc["page"], loc["num"]
        if key in lines:
            raise ValueError("duplicate locus")
        lines[key] = tuple(opening(gc.iv.eva_word(t, conversion) if conversion else "".join(t))
                           for t in loc["toks"])
    return headers, lines


def align(zl, it, third):
    retained, unanimous = {}, set()
    losses = Counter()
    for k, a in zl.items():
        losses["lines"] += 1
        losses["rest"] += max(0, len(a)-1)
        if k not in it or k not in third:
            losses["missing"] += 1
            continue
        b, c = it[k], third[k]
        if a and b and c and a[0] is not None and a[0] == b[0] == c[0]:
            unanimous.add(k)
        if not a or not len(a) == len(b) == len(c):
            losses["length"] += 1
            continue
        losses["equal"] += 1
        losses["equal_rest"] += len(a)-1
        scores = {i: x == y == z for i, (x, y, z) in enumerate(zip(a, b, c)) if None not in (x, y, z)}
        losses["readable_open"] += int(0 in scores)
        losses["readable_rest"] += len(scores) - int(0 in scores)
        if 0 not in scores:
            losses["unreadable"] += 1
        elif len(scores) < 2:
            losses["alone"] += 1
        else:
            retained[k] = scores
    return retained, unanimous, losses


def aggregate(lines):
    pages = defaultdict(lambda: np.zeros(4, dtype=int))
    for (page, _), positions in lines.items():
        first = int(positions[0])
        pages[page] += (first, 1, sum(positions.values())-first, len(positions)-1)
    return np.array(list(pages.values()))


def gap(counts):
    a, n, b, m = counts
    return 100*(a/n - b/m)


def fixture(mutation):
    if [opening(w) for w in ("chy", "shy", "ckhy", "cthy", "cphy", "cfhy")] != [
            "ch", "sh", "ckh", "cth", "cph", "cfh"]:
        raise ValueError("glyph fixture failed")
    a = {("p", 1): ("q", "a", "k"), ("p", 2): ("a", "y"), ("p", 3): ("q", "a"),
         ("p", 4): ("t", "d")}
    b = dict(a)
    b["p", 1] = ("t", None, "k")
    b["p", 3] = ("q",)
    b["p", 4] = (None, "d")
    if mutation == "position":
        b["p", 1] = ("t", "k", None)
    matched, _, lost = align(a, b, a)
    if (matched != {("p", 1): {0: False, 2: True}, ("p", 2): {0: True, 1: True}}
            or lost["length"] != 1 or lost["unreadable"] != 1 or gap(aggregate(matched).sum(0)) != -50):
        raise ValueError("position fixture failed")


def controls(zl, language, mutation):
    copy = dict(zl)
    if mutation == "self":
        k = next(k for k, w in zl.items() if len(w) >= 2 and all(w))
        copy[k] = ("changed", *zl[k][1:])
    trial, _, _ = align(zl, zl, copy)
    a, n, b, m = aggregate(trial).sum(0)
    if (a, b) != (n, m):
        raise ValueError("self agreement failed")
    rng = Random(653)
    starts = [(k, 0) for k in trial]
    all_words = [(k, i) for k, v in trial.items() for i in v]
    pools = {lang: [zl[k][0] for k in trial if language[k] == lang] for lang in "AB"}
    alternatives = {(lang, g): [h for h in values if h != g]
                    for lang, values in pools.items() for g in set(values)}
    draws = [[], []]
    for _ in range(20):
        for j, universe in enumerate((starts, all_words)):
            changed = {k: list(v) for k, v in zl.items()}
            for k, i in rng.sample(universe, (len(universe)+10)//20):
                if mutation == "plant" and j == 0:
                    continue
                changed[k][i] = rng.choice(alternatives.get((language[k], zl[k][i]), pools[language[k]]))
            selected, _, _ = align(zl, zl, changed)
            draws[j].append(gap(aggregate(selected).sum(0)))
    hits = sum(g <= -4 for g in draws[0])
    clean = sum(abs(g) < 2 for g in draws[1])
    table("ZL controls in percentage points", "Change Trials Min-gap Max-gap Passes")
    row("None", 1, "0", "0", f"{a}/{n} and {b}/{m}")
    for kind, values, ok in zip(("Opening", "Any"), draws, (hits, clean)):
        row(kind, len(values), f"{min(values):+.3f}", f"{max(values):+.3f}", ok)
    if hits != 20 or clean < 18:
        raise SystemExit("agreement controls failed")


def baseline(path, zl, language):
    lines = list(gc.shares.load(path))
    keys = [k for lang in "AB" for k, values in zl.items() if language[k] == lang and any(values)]
    # The older reader strips this tag where the alignment reader splits a word.
    _, loci = gc.iv.read(path)
    joined = {(r["page"], r["num"]): gc.iv.tokens(r["raw"].replace("<~>", ""))[0]
              for r in loci if "<~>" in r["raw"] and r["ltype"].startswith("P")}
    count = 0
    for line, k in zip(lines, keys, strict=True):
        if [w[0] for w in line[-1]] != [g for g in zl[k] if g]:
            tokens = [opening("".join(t)) for t in joined.get(k, ())]
            if [w[0] for w in line[-1]] != [g for g in tokens if g]:
                raise ValueError(f"ZL tokenization differs at {k}")
            count += 1
    print(f"\nZL lines with a different token sequence from the gap rule: {count}.")
    ref = shares(lines)
    saved = REF.read_text()
    for (lg, g), (hits, n) in ref.items():
        if f"| {lg} | {GROUP} | {g} | ZL3b | {hits}/{n} |" not in saved:
            raise ValueError("T632 later-line shares differ")
    return dict(zip(keys, lines)), ref


def shares(lines):
    estimates = gc.shares.expected(lines)
    starts = Counter((lg, words[0][0]) for lg, role, _, _, words in lines if role == "later")
    return {(lg, g): (starts[lg, g], estimates[lg, GROUP, g]["total"])
            for lg in "AB" for g in gc.shares.GLYPHS}


def bootstrap(matched):
    pages = aggregate(matched)
    rng = Random(653)
    n = len(pages)
    stats = [gap(pages[rng.choices(range(n), k=n)].sum(0)) for _ in range(2000)]
    lo, hi = np.percentile(stats, [2.5, 97.5])
    totals = pages.sum(0)
    delta = gap(totals)
    if delta <= -5 and hi < 0:
        verdict = "less reliable"
    elif lo >= -3 and hi <= 3:
        verdict = "as reliable"
    else:
        verdict = "undecided"
    return n, totals, delta, lo, hi, verdict

def report(zl, it, third, language, original, ref):
    details = {}
    table("ZL inventory and eligibility", "Section Lines Missing Unequal Equal Unreadable-open No-rest Kept Kept-share")
    for lang in ("A", "B", "AB"):
        subset = {k: v for k, v in zl.items() if language[k] in lang}
        details[lang] = align(subset, it, third)
        selected, _, c = details[lang]
        row(lang, c["lines"], c["missing"], c["length"], c["equal"], c["unreadable"], c["alone"],
            len(selected), f"{len(selected)/c['lines']:.2%}")
    table("Position coverage", "Section Group ZL Equal Readable-all Used Used/ZL")
    for lg, (selected, _, c) in details.items():
        used = sum(len(s)-1 for s in selected.values())
        row(lg, "First", c["lines"], c["equal"], c["readable_open"], len(selected),
            f"{len(selected)/c['lines']:.2%}")
        row(lg, "Rest", c["rest"], c["equal_rest"], c["readable_rest"], used, f"{used/c['rest']:.2%}")
    table("Agreement and bootstrap interval in points",
          "Section Pages First Initial-% Rest Rest-% Gap Low High Decision")
    for lg, (selected, _, _) in details.items():
        pages, (a, n, b, m), delta, lo, hi, verdict = bootstrap(selected)
        row(lg, pages, f"{a}/{n}", f"{a/n:.3%}", f"{b}/{m}", f"{b/m:.3%}", f"{delta:+.3f}",
            f"{lo:+.3f}", f"{hi:+.3f}", verdict)
    lines, unanimous, _ = details["AB"]
    table("ZL later lines", "Sample Section Glyph T632 Open/total Share Relative-change Within-20%")
    robust = True
    for label, keep in (("Test", lines), ("Test-unanimous", lines.keys() & unanimous),
                        ("All-unanimous", unanimous)):
        current = shares([line for k, line in original.items() if k in keep])
        for key, (k, n) in current.items():
            base = Fraction(*ref[key])
            value = Fraction(k, n)
            change = value/base - 1
            passed = abs(change) <= Fraction(1, 5)
            if label == "Test-unanimous":
                robust &= passed
            row(label, *key, f"{float(base):.3%}", f"{k}/{n}", f"{float(value):.3%}",
                f"{float(change):+.2%}", "yes" if passed else "no")
    print("\nSecondary rule " + ("passed." if robust else "failed."))


def main(repo, dl, mutation):
    gc.shares.old.vx.setup(repo, dl)
    fixture(mutation)
    folder = repo / "voynich_20261028/data"
    path = folder / "ZL3b-n.txt"
    headers, raw = read(path)
    zl = {k: v for k, v in raw.items() if headers[k[0]].get("L") in ("A", "B")}
    language = {k: headers[k[0]]["L"] for k in zl}
    print("# T653 · Word initials at the margin")
    controls(zl, language, mutation)
    original, ref = baseline(path, zl, language)
    _, it = read(folder / "IT2a-n.txt")
    conversion = gc.mapping.tables()["GC"]
    gc.fixture(conversion)
    _, third = read(dl / "ivtff/GC2a-n.txt", conversion)
    report(zl, it, third, language, original, ref)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[4]),
         next((s.split("=")[1] for s in sys.argv if s.startswith("--mutate=")), ""))
