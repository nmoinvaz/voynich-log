#!/usr/bin/env python3
"""Recount T194 under every reading listed in results/t1320/plan.md."""
import csv
import hashlib
import itertools
import math
import random
import re
import sys
from pathlib import Path

DRAWS, SEED = 10000, 1320

STEPS = [
    ("glyph", ("benched", "eva", "runs")),
    ("uncertain", ("first", "second")),
    ("comma", ("split", "join")),
    ("drawing", ("break", "join")),
    ("unknown", ("count", "drop")),
    ("pt", ("keep", "remove")),
    ("oneword", ("keep", "remove")),
    ("comparison", ("all", "non-m")),
    ("change", ("ratio-of-means", "mean-of-ratios")),
]
PSTEPS = [("unit", ("line", "paragraph", "page")), ("sides", ("two", "one")),
          ("estimator", ("plus-one", "plain"))]

# name, T194 value, printed decimals, file:line
T194 = [(f"{lang} {name}", lang, key, val, dec, ref) for lang, ref, vals in [
    ("A", "results/t193_200.md:19", (146, 31.6, 30.8, 2.4, 0.0645)),
    ("B", "results/t193_200.md:20", (383, 44.4, 44.6, -0.5, 0.3703))]
    for (name, key, dec), val in zip([("n", "n", 0), ("glyphs before", "before", 1),
                                      ("other lines", "other", 1), ("change %", "change", 1),
                                      ("p", "p", 4)], vals)]
T194 += [(f"{lang} {key} (F196)", lang, key, val, dec, "findings.csv:197") for lang, key, val, dec in [
    ("A", "change", 2.4, 1), ("A", "p", 0.065, 3), ("B", "change", -0.5, 1), ("B", "p", 0.37, 2)]]


def read(path):
    """Paragraphs as (language, page, [(locus, type, raw text, source line)])."""
    pages, paras, cur = {}, [], None
    for num, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("#"):
            continue
        head = re.match(r"<(f\w+)>\s*(<!.*>)?", line)
        if head:
            lang = re.search(r"\$L=(\w)", head.group(2) or "")
            pages[head.group(1)] = lang.group(1) if lang else None
            cur = None
            continue
        m = re.match(r"<(f\w+)\.(\w+),.(P\w)[^>]*>\s+(.*)", line)
        if not m:
            continue
        page, locus, kind, text = m.groups()
        if "<%>" in text:
            cur = (pages[page], page, [])
            paras.append(cur)
        if cur is None or cur[1] != page:
            print("outside a paragraph, skipped:", f"{page}.{locus}", "source line", num)
            continue
        cur[2].append((f"{page}.{locus}", kind, text, num))
        if "<$>" in text:
            cur = None
    return paras


def words(text, r):
    text = re.sub(r"<->|<~>", "." if r["drawing"] == "break" else "", text)
    text = re.sub(r"<[^>]*>", "", text)
    pick = 1 if r["uncertain"] == "first" else 2
    text = re.sub(r"\[([^:\]]*):([^:\]]*)(?::[^\]]*)?\]", lambda m: m.group(pick), text)
    text = re.sub(r"[{}'\s]", "", text)
    text = re.sub(r"@\d+;", "#", text)
    if r["unknown"] == "drop":
        text = text.replace("?", "")
    if r["comma"] == "join":
        text = text.replace(",", "")
    return [w for w in re.split(r"[.,]", text) if w]


def length(word, mode):
    if mode == "eva":
        return len(word)
    word = re.sub(r"cth|ckh|cph|cfh|ch|sh", "C", word)
    if mode == "runs":
        word = re.sub(r"i+", "i", re.sub(r"e+", "e", word))
    return len(word)


def parse(paras, r):
    out = []
    for lang, page, lines in paras:
        if lang not in ("A", "B"):
            continue
        if r["pt"] == "remove":
            lines = [x for x in lines if x[1] != "Pt"]
        body = []
        # the last line of a paragraph is the paragraph-final one
        for locus, _, text, num in lines[:-1]:
            w = words(text, r)
            if not w or (len(w) < 2 and r["oneword"] == "remove"):
                continue
            body.append((locus, num, sum(length(x, r["glyph"]) for x in w[:-1]), w[-1]))
        out.append((lang, page, body))
    return out


def cases(parsed, comparison):
    res = {"A": [], "B": []}
    for pid, (lang, page, body) in enumerate(parsed):
        for i, (locus, num, before, last) in enumerate(body):
            if not last.endswith("m"):
                continue
            rest = [b for j, (_, _, b, w) in enumerate(body)
                    if j != i and (comparison == "all" or not w.endswith("m"))]
            if rest:
                res[lang].append((pid, page, locus, num, before, sum(rest) / len(rest)))
    return res


def summary(rows, change):
    n = len(rows)
    before = sum(x[4] for x in rows) / n
    other = sum(x[5] for x in rows) / n
    if change == "ratio-of-means":
        pct = (before / other - 1) * 100
    else:
        ratios = [x[4] / x[5] - 1 for x in rows if x[5] > 0]
        pct = sum(ratios) / len(ratios) * 100
    return {"n": n, "before": before, "other": other, "change": pct}


def signflip(rows):
    """p for every unit, side and estimator."""
    out = {}
    for unit in PSTEPS[0][1]:
        sums = {}
        for k, (pid, page, locus, _, before, other) in enumerate(rows):
            key = {"line": k, "paragraph": pid, "page": page}[unit]
            sums[key] = sums.get(key, 0.0) + before - other
        vals = list(sums.values())
        total = sum(vals)
        rng = random.Random(SEED)
        two = one = 0
        base = math.fsum(vals)
        for _ in range(DRAWS):
            bits = rng.getrandbits(len(vals))
            s = base - 2 * math.fsum(v for i, v in enumerate(vals) if bits >> i & 1)
            two += abs(s) >= abs(total) - 1e-9
            one += (s >= total - 1e-9) if total >= 0 else (s <= total + 1e-9)
        for sides, hits in (("two", two), ("one", one)):
            out[unit, sides, "plus-one"] = (hits + 1) / (DRAWS + 1)
            out[unit, sides, "plain"] = hits / DRAWS
    return out


def judge(val, mine, key, dec):
    half = 0.5 * 10 ** -dec if dec else 0
    if key == "p":
        tol = 3 * math.sqrt(mine * (1 - mine) / DRAWS) + half
    else:
        tol = half
    return tol, abs(mine - val) <= tol + 1e-12


def write(path, header, rows):
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main(data, outdir):
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    print("sha256", hashlib.sha256(Path(data).read_bytes()).hexdigest())
    paras = read(Path(data))
    names = [s for s, _ in STEPS]
    cache, grid, results = {}, [], []
    counts = [t for t in T194 if t[2] != "p"]
    for choice in itertools.product(*(o for _, o in STEPS)):
        r = dict(zip(names, choice))
        key = choice[:7]
        if key not in cache:
            cache[key] = parse(paras, r)
        rows = cases(cache[key], r["comparison"])
        s = {lang: summary(rows[lang], r["change"]) for lang in "AB"}
        ok = [judge(val, s[lang][k], k, dec)[1] for _, lang, k, val, dec, _ in counts]
        results.append((choice, s, ok))
        grid.append([*choice, *(f"{s[lang][k]:.4f}" for lang in "AB" for k in s[lang]), sum(ok)])
    cols = [f"{lang} {k}" for lang in "AB" for k in ("n", "before", "other", "change")]
    write(out / "grid.csv", [*names, *cols, "matches_of_10"], grid)

    print("readings", len(results))
    for i, t in enumerate(counts):
        print(f"{t[0]}: matched by {sum(ok[i] for _, _, ok in results)} readings")
    full = [c for c, _, ok in results if all(ok)]
    print("readings matching all counts and changes:", len(full))
    for c in full:
        print("  ", dict(zip(names, c)))

    primary = tuple(o[0] for _, o in STEPS)
    pres = {}
    preading = []
    for c in [primary] + [c for c in full if c != primary]:
        r = dict(zip(names, c))
        rows = cases(cache[c[:7]], r["comparison"])
        pres[c] = (rows, {lang: signflip(rows[lang]) for lang in "AB"})
        for k in pres[c][1]["A"]:
            pa, pb = pres[c][1]["A"][k], pres[c][1]["B"][k]
            ptests = [judge(val, {"A": pa, "B": pb}[lang], key, dec)[1]
                      for _, lang, key, val, dec, _ in T194 if key == "p"]
            preading.append([*c, *k, f"{pa:.4f}", f"{pb:.4f}", sum(ptests)])
    write(out / "pvalues.csv", [*names, *(s for s, _ in PSTEPS), "A p", "B p", "matches_of_4"], preading)

    # judged reading: the first that matches everything, else the primary one
    judged, pkey = primary, ("line", "two", "plus-one")
    best = -1
    for row in preading:
        c = tuple(row[:len(names)])
        if c in full and row[-1] > best:
            judged, pkey, best = c, tuple(row[len(names):len(names) + 3]), row[-1]
    r = dict(zip(names, judged))
    rows = pres[judged][0]
    s = {lang: summary(rows[lang], r["change"]) for lang in "AB"}
    checks = []
    for name, lang, key, val, dec, ref in T194:
        mine = pres[judged][1][lang][pkey] if key == "p" else s[lang][key]
        tol, ok = judge(val, mine, key, dec)
        checks.append([name, val, f"{mine:.4f}" if key != "n" else mine, f"{tol:.5f}", "yes",
                       "yes" if ok else "no", ref])
    for lang in "AB":
        pct, p = s[lang]["change"], pres[judged][1][lang][pkey]
        verdict = "squeeze" if pct >= 5 and p < 0.01 else "filler" if pct <= -5 else "neither"
        checks.append([f"{lang} squeeze or filler rule", "neither", verdict, "exact", "yes",
                       "yes" if verdict == "neither" else "no", "results/t193_200.md:19"])
    write(out / "checks.csv", ["name", "T194", "recount", "tolerance", "deciding", "pass", "file_line"], checks)
    print("judged reading:", r, pkey)
    for row in checks:
        print("  ", *row[:3], row[5])

    sens = []
    for step, (name, options) in enumerate(STEPS):
        for opt in options:
            c = primary[:step] + (opt,) + primary[step + 1:]
            _, sm, ok = next(x for x in results if x[0] == c)
            sens.append([name, opt, *(f"{sm[lang][k]:.4f}" for lang in "AB" for k in sm[lang]), sum(ok)])
    write(out / "sensitivity.csv", ["step", "option", *cols, "matches_of_10"], sens)

    write(out / "lines.csv", ["lang", "locus", "source_line", "glyphs_before", "other_mean", "difference"],
          [[lang, x[2], x[3], x[4], f"{x[5]:.4f}", f"{x[4] - x[5]:.4f}"] for lang in "AB" for x in rows[lang]])


if __name__ == "__main__":
    main(*sys.argv[1:])
