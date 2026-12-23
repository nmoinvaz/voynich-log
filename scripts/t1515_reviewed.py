"""T1515: recount of T214 under the reviewed code's conventions.
Usage: t1515_reviewed.py DATA_DIR OUT_DIR"""
import csv
import re
import sys
from collections import Counter
from itertools import combinations
from math import comb, exp, factorial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1515_recount import leaf, runs  # noqa: E402

LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)")
HEADER = re.compile(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])")


def load(path, keep_braces=True):
    lang, loci = {}, []
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        h = HEADER.match(raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = LOCUS.match(raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if keep_braces else "", t).replace(",", ".")
        words = [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
        if words:
            loci.append((m[1], m[2], words))
    return lang, loci


def sides(a, b):
    sa = {(s, w) for s, w in (("L", a[3]), ("R", a[4])) if w is not None}
    sb = {(s, w) for s, w in (("L", b[3]), ("R", b[4])) if w is not None}
    if not {w for _, w in sa} & {w for _, w in sb}:
        return None
    return "same" if sa & sb else "opposite"


def pct(x, n, places=1):
    return f"{100 * x / n:.{places}f}%"


def values(lang, loci):
    v = {}
    chol = runs(loci, "chol")
    kinds = Counter(sides(a, b) for a, b in combinations(chol, 2) if a[:2] != b[:2])
    pairs = sum(kinds.values())
    v["runs"] = len(chol)
    v["pairs"] = pairs
    v["share_any"] = pct(pairs - kinds[None], pairs)
    v["share_opposite"] = pct(kinds["opposite"], pairs)
    slots = Counter(w for r in chol for w in r[3:5] if w is not None)
    total = sum(slots.values())
    for i, (w, c) in enumerate(slots.most_common(8), 1):
        v[f"neighbor_{i}"] = f"{w} {c} {pct(c, total)}"
    words = [w for x in loci for w in x[2]]
    k = words.count("cthaiin")
    v["cthaiin_tokens"] = k
    v["cthaiin_share"] = pct(k, len(words), 2)
    v["cthaiin_run_slots"] = slots["cthaiin"]
    v["run_slots"] = total
    v["cthaiin_run_share"] = pct(slots["cthaiin"], total)
    for label, keep in (("A", [x for x in loci if lang.get(x[0]) == "A"]), ("all", loci)):
        n = k = s = beside = 0
        for _, _, w in keep:
            for i, x in enumerate(w):
                near = w[max(i - 1, 0):i] + w[i + 1:i + 2]
                n += 1
                s += len(near) if x == "chol" else 0
                k += x == "cthaiin"
                beside += x == "cthaiin" and "chol" in near
        e = k * s / n
        p = 1 - sum(exp(-e) * e**i / factorial(i) for i in range(beside))
        v[f"{label}_cthaiin"] = k
        v[f"{label}_beside"] = beside
        v[f"{label}_slots"] = s
        v[f"{label}_words"] = n
        v[f"{label}_expected"] = f"{e:.2f}"
        v[f"{label}_p"] = f"{p:.4f}"
        v[f"{label}_p3"] = f"{p:.3f}"
    names = Counter(f"{w[i]} {w[i + 1]}" for _, _, w in loci for i in range(len(w) - 3)
                    if w[i] == w[i + 2] != w[i + 1] == w[i + 3])
    abab = [x for x in loci for i in range(len(x[2]) - 3)
            if x[2][i] == x[2][i + 2] != x[2][i + 1] == x[2][i + 3]]
    v["abab_sites"] = len(abab)
    v["abab_list"] = ", ".join(a + (f" x{c}" if c > 1 else "") for a, c in names.most_common())
    triples = runs(loci, None, 3)
    by_word = Counter(t[2] for t in triples)
    v["triple_sites"] = len(triples)
    v["triple_words"] = len(by_word)
    v["triple_repeated"] = ", ".join(f"{w} {c}" for w, c in by_word.most_common() if c > 1)
    same = [(a, b) for a, b in combinations(triples, 2) if a[2] == b[2]]
    v["triple_pairs_sharing"] = f"{sum(sides(a, b) is not None for a, b in same)} of {len(same)}"
    ct = [t for t in triples if t[2] == "chol"]
    v["chol_triples"] = "; ".join(f"{t[0]} {t[3]} | {t[4]}" for t in ct)
    v["chol_triple_pages"] = " ".join(t[0] for t in ct)
    v["chol_triple_cthaiin"] = " ".join("L" * (t[3] == "cthaiin") + "R" * (t[4] == "cthaiin") for t in ct)
    a = sorted({leaf(x[0]) for x in abab})
    b = sorted({leaf(t[0]) for t in triples})
    n = len({leaf(x[0]) for x in loci})
    v["leaves_abab"] = str(a)
    v["leaves_triple"] = str(b)
    v["leaves_both"] = str(sorted(set(a) & set(b)))
    v["leaves_text"] = n
    v["chance_both"] = f"{100 * (1 - comb(n - len(a), len(b)) / comb(n, len(b))):.0f}%"
    return v


TARGETS = [
    ("chol_triples", None), ("runs", "354"), ("pairs", "62450"), ("share_any", "2.5%"),
    ("share_opposite", "0.9%"), ("neighbor_1", "daiin 40 5.8%"), ("neighbor_2", "chor 15 2.2%"),
    ("neighbor_3", "s 12 1.8%"), ("neighbor_4", "shol 11 1.6%"), ("neighbor_5", "or 11 1.6%"),
    ("neighbor_6", "ol 11 1.6%"), ("neighbor_7", "cthol 10 1.5%"), ("neighbor_8", "cheol 10 1.5%"),
    ("cthaiin_tokens", "12"), ("cthaiin_share", "0.03%"), ("cthaiin_run_slots", "3"),
    ("run_slots", "684"), ("cthaiin_run_share", "0.4%"), ("abab_sites", "5"),
    ("abab_list", "shol kaiin, cheor chey, d aiin, ol shey, chedy qol"), ("triple_sites", "10"),
    ("triple_words", "8"), ("triple_repeated", "chol 2, qokedy 2"), ("triple_pairs_sharing", "1 of 2"),
    ("A_cthaiin", "12"), ("A_beside", "3"), ("A_slots", "535"), ("A_words", "11194"),
    ("A_expected", "0.57"), ("A_p", "0.0206"), ("all_cthaiin", "12"), ("all_beside", "3"),
    ("all_slots", "732"), ("all_words", "34737"), ("all_expected", "0.25"), ("all_p", "0.0022"),
    ("leaves_abab", "[8, 30, 35, 75]"),
    ("leaves_triple", "[8, 14, 40, 47, 75, 76, 79, 86, 104, 108]"),
    ("leaves_both", "[8, 75]"), ("leaves_text", "99"), ("chance_both", "35%"),
]
FINDING = [
    ("chol_triple_pages", "f8v f47r"), ("chol_triple_cthaiin", "R L"), ("pairs", "62450"),
    ("share_any", "2.5%"), ("share_opposite", "0.9%"), ("A_beside", "3"), ("A_expected", "0.57"),
    ("A_p3", "0.021"), ("all_expected", "0.25"), ("all_p3", "0.002"), ("abab_sites", "5"),
    ("triple_sites", "10"), ("leaves_both", "[8, 75]"), ("chance_both", "35%"),
]


def main():
    data, out = Path(sys.argv[1]) / "ivtff", Path(sys.argv[2])
    got = {(t, keep): values(*load(data / f, keep))
           for t, f in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")) for keep in (True, False)}
    zl, it = got["ZL", True], got["IT", True]
    report = (Path(__file__).parent.parent / "results/t214.md").read_text(encoding="utf-8")
    table = re.findall(r"^\| (f\w+) \| (\w+) \| (\w+) \|$", report, re.M)
    rows = []
    for name, target in TARGETS:
        if name == "chol_triples":
            target = "; ".join(f"{p} {a} | {b}" for p, a, b in table)
        rows.append((f"report:{name}", target, zl[name]))
    rows += [(f"F212:{name}", target, zl[name]) for name, target in FINDING]
    rows += [(f"F212:IT_{name}", target, it[name]) for name, target in FINDING[:2]]
    with open(out / "checks.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["name", "T214", "recount", "tolerance", "deciding", "pass"])
        for name, target, mine in rows:
            w.writerow([name, target, mine, "exact", "yes", "yes" if str(mine) == target else "no"])
    with open(out / "loaders.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["name", "ZL_braces_kept", "ZL_braces_deleted", "IT_braces_kept", "IT_braces_deleted"])
        for name in zl:
            w.writerow([name] + [got[t, k][name] for t in ("ZL", "IT") for k in (True, False)])
    bad = [r for r in rows if str(r[2]) != r[1]]
    print(f"{len(rows) - len(bad)} of {len(rows)} match")
    for r in bad:
        print("FAIL", *r)


if __name__ == "__main__":
    main()
