"""T1408 second pass: recount under the reviewed code's convention, check the logged values and
toggle each unstated step on its own."""
import csv, math, random, re, sys
from collections import Counter
from pathlib import Path

SRC = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "results/t1408"
DRAWS = 200  # both the task row and the code
OWN_SEED, CODE_SEED = 1408, 4
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
PAGE = re.compile(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])")
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)")

# the reviewed code's convention, with the loader as it ran when T135 was logged
BASE = dict(braces="drop", unit="glyph", words="az", gap="break", comma="break", null="word",
            block="pair", before="filtered")


def load(c):
    lang, lines = {}, {"A": [], "B": []}
    for raw in SRC.read_text(encoding="utf-8").splitlines():
        if h := PAGE.match(raw):
            lang[h[1]] = h[2]
            continue
        m = LOCUS.match(raw)
        if not m or m[1] not in lang:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2])
        t = t.replace("<->", "." if c["gap"] == "break" else "")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if c["braces"] == "keep" else "", t)
        t = t.replace(",", "." if c["comma"] == "break" else "")
        tokens = [w for w in t.split(".") if w]
        good = [w for w in tokens if re.fullmatch(r"[a-z]+", w)]
        words = good if c["words"] == "az" else tokens
        length = len(words if c["before"] == "filtered" else tokens)
        if length >= 7:
            lines[lang[m[1]]].append(words[2:-2])
    return lines


def units(word, unit):
    if unit == "glyph":
        return Counter(GLYPH.findall(word))
    if unit == "char":
        return Counter(word)
    if unit == "first":
        return Counter(GLYPH.findall(word)[:1])
    return Counter([word])


def js(a, b):
    na, nb = sum(a.values()), sum(b.values())
    total = 0.0
    for k in sorted(a.keys() | b.keys()):
        p, q = a[k] / na, b[k] / nb
        mid = (p + q) / 2
        total += ((p * math.log2(p / mid) if p else 0) + (q * math.log2(q / mid) if q else 0)) / 2
    return total


def score(groups, labels):
    a, b = Counter(), Counter()
    for group, lab in zip(groups, labels):
        for word, side in zip(group, lab):
            (a if side else b).update(word)
    return js(a, b)


def measure(lines, c, seed):
    groups = [[units(w, c["unit"]) for w in line] for line in lines]
    parity = [[i % 2 == 0 for i in range(len(g))] for g in groups]
    shift = 0 if c["block"] == "pair" else 1
    block = [[((i + shift) // 2) % 2 == 0 for i in range(len(g))] for g in groups]
    x, b = score(groups, parity), score(groups, block)
    rng = random.Random(seed)
    null = []
    for _ in range(DRAWS):
        if c["null"] == "word":
            labels = [[rng.random() < 0.5 for _ in g] for g in groups]
        else:
            labels = [rng.sample(lab, len(lab)) for lab in parity]
        null.append(score(groups, labels))
    m = sum(null) / DRAWS
    s = math.sqrt(sum((v - m) ** 2 for v in null) / (DRAWS - 1))
    hits = sum(v < x for v in null)
    return dict(lines=len(lines), parity_js=x, block_js=b, null_mean=m, null_sd=s,
                parity=x / m, block=b / m, hits=hits, pct=hits / DRAWS,
                max_ratio=max(null) / m)


def run(c, seed):
    return {lang: measure(lines, c, seed) for lang, lines in load(c).items()}


LOGGED = {"A": dict(lines=897, parity=1.07, block=1.70, pct=68),
          "B": dict(lines=2061, parity=1.46, block=2.33, pct=96)}
WHERE = {"A": "results/t135_137.md:5", "B": "results/t135_137.md:6"}


def check(res):
    rows = []
    for lang, t in LOGGED.items():
        r = res[lang]
        rows.append((f"{lang} lines", t["lines"], r["lines"], "exact", r["lines"] == t["lines"], lang))
        for key in ("parity", "block"):
            se = r[key] * r["null_sd"] / (r["null_mean"] * math.sqrt(DRAWS))
            tol = 4 * math.sqrt(2) * se + 0.005
            rows.append((f"{lang} {key} ratio", f"{t[key]:.2f}", f"{r[key]:.4f}", f"{tol:.4f}",
                         abs(r[key] - t[key]) <= tol, lang))
        p, q = r["pct"], t["pct"] / 100
        if p in (0, 1) or q in (0, 1):
            pbar = (r["hits"] + q * DRAWS + 1) / (2 * DRAWS + 2)
        else:
            pbar = p
        tol = 4 * math.sqrt(2) * math.sqrt(pbar * (1 - pbar) / DRAWS) * 100 + 0.5
        rows.append((f"{lang} parity percentile", t["pct"], f"{100 * p:.1f}", f"{tol:.2f}",
                     abs(100 * p - t["pct"]) <= tol, lang))
    return rows


def call(res):
    return all(res[L]["parity"] < res[L]["block"] for L in "AB")


def survives(res):
    """T135's own rule on the manuscript side; the controls are taken as printed (Dante 100%)."""
    return any(r["parity"] >= 1.5 and r["hits"] == DRAWS and r["parity"] > r["block"]
               for r in res.values())


def write(name, header, rows):
    with (OUT / name).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    main_res = run(BASE, OWN_SEED)
    rows = []
    for name, logged, got, tol, ok, lang in check(main_res):
        rows.append((name, logged, got, tol, "yes", "pass" if ok else "FAIL", WHERE[lang]))
        rows.append(("F133 " + name, logged, got, tol, "yes", "pass" if ok else "FAIL",
                     "findings.csv:134"))
    rows.append(("call: parity ratio below block ratio, A and B", "yes",
                 "yes" if call(main_res) else "no", "exact", "yes",
                 "pass" if call(main_res) else "FAIL", "findings.csv:134"))
    rows.append(("T135 rule: alternation survives", "no", "yes" if survives(main_res) else "no",
                 "exact", "yes", "FAIL" if survives(main_res) else "pass", "findings.csv:134"))
    write("checks.csv", ("name", "T135", "recount", "tolerance", "deciding", "pass", "where"), rows)

    loaders = []
    for braces in ("drop", "keep"):
        for seed in (OWN_SEED, CODE_SEED):
            res = run(dict(BASE, braces=braces), seed)
            for lang, r in res.items():
                loaders.append((braces, seed, lang, r["lines"], f"{r['parity_js']:.8f}",
                                f"{r['block_js']:.8f}", f"{r['null_mean']:.8f}",
                                f"{r['parity']:.4f}", f"{r['block']:.4f}", f"{100 * r['pct']:.1f}",
                                f"{r['max_ratio']:.4f}"))
    write("loaders.csv", ("braces", "seed", "language", "lines", "parity_js", "block_js",
                          "split_mean_js", "parity_ratio", "block_ratio", "percentile",
                          "largest_split_ratio"), loaders)

    toggles = [("convention", {}), ("braces kept", dict(braces="keep")),
               ("unit: whole words", dict(unit="word")),
               ("unit: EVA letters", dict(unit="char")),
               ("unit: first glyph of each word", dict(unit="first")),
               ("tokens with other characters kept", dict(words="all")),
               ("length counted before the word filter", dict(before="raw")),
               ("comma does not break words", dict(comma="join")),
               ("drawing gap does not break words", dict(gap="join")),
               ("random split shuffles parity labels within each line", dict(null="line")),
               ("block pairs start one word later", dict(block="shifted"))]
    out = []
    for label, change in toggles:
        res = run(dict(BASE, **change), OWN_SEED)
        failed = [n for n, *_, ok, _ in check(res) if not ok]
        out.append([label] + [f"{res[L]['lines']}" for L in "AB"]
                   + [f"{res[L][k]:.3f}" for L in "AB" for k in ("parity", "block", "pct")]
                   + ["yes" if call(res) else "no", "; ".join(failed)])
    write("variants.csv", ("toggle", "A_lines", "B_lines", "A_parity", "A_block", "A_share_below",
                           "B_parity", "B_block", "B_share_below", "call_holds", "failed_rows"), out)
    for name in ("checks.csv", "loaders.csv", "variants.csv"):
        print(f"== {name}\n" + (OUT / name).read_text())


if __name__ == "__main__":
    main()
