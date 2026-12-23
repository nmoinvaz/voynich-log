import csv
import math
import random
import re
import statistics
from functools import cache
from pathlib import Path

DL = Path.home() / "Source/voynich-log/dl"
OUT = Path(__file__).resolve().parent.parent / "results/t1371"
DRAWS = 200
SEED = 1371
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")

# True = the reviewed code's convention, False = the blind pass's choice
REVIEWED = {"clean_words": True, "glyph_units": True, "min_lines": True,
            "dante_blocks": True, "dante_select": True}


@cache
def zl_lines(loader, clean):
    pages = {"A": [], "B": []}
    cur = None
    for raw in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        head = re.match(r"<f\w+>\s*(?:<!(.*)>)?", raw)
        if head:
            lang = re.search(r"\$L=(\w)", head.group(1) or "")
            cur = None
            if lang and lang.group(1) in pages:
                cur = []
                pages[lang.group(1)].append(cur)
            continue
        locus = re.match(r"<f\w+\.\w+,.P\w?>\s*(.*)", raw)
        if cur is None or not locus:
            continue
        t = locus.group(1).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
        t = re.sub(r"\{[^}]*\}", "", t) if loader == "deleted" else re.sub(r"[{}]", "", t)
        if not clean:
            t = re.sub(r"@\d+;", "*", t).replace("'", "")
        words = [w for w in re.split(r"[.,\s]+", t) if w]
        if clean:
            words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
        if words:
            cur.append(words[-1])
    return pages


@cache
def dante(select, blocks):
    text = (DL / "verse/dante.txt").read_text(encoding="utf-8-sig")
    cantos = []
    verses = []
    if select:
        body = text[text.index("Nel mezzo del cammin"):text.index("*** END OF")]
        cur = []
        cantos.append(cur)
        for line in body.splitlines():
            if "Canto " in line and "•" in line:
                cur = []
                cantos.append(cur)
            words = re.findall(r"[^\W\d_]+", line.lower().replace("’", " ").replace("'", " "))
            if line.startswith("  ") and "Canto" not in line and words:
                cur.append(words[-1])
                verses.append(words[-1])
    else:
        body = text[text.index("*** START"):text.index("*** END OF")]
        cur = None
        for line in body.splitlines()[1:]:
            s = line.strip()
            if re.match(r"(Inferno|Purgatorio|Paradiso) . Canto ", s):
                cur = []
                cantos.append(cur)
            elif cur is not None and s and s != s.upper():
                words = re.findall(r"[^\W\d_]+", s.lower())
                if words:
                    cur.append(words[-1])
                    verses.append(words[-1])
    if blocks:
        return [verses[i:i + 30] for i in range(0, len(verses), 30)]
    return cantos


def texts(loader, opt):
    v = zl_lines(loader, opt["clean_words"])
    out = {"Dante": dante(opt["dante_select"], opt["dante_blocks"]), "A": v["A"], "B": v["B"]}
    least = 4 if opt["min_lines"] else 1
    return {k: [p for p in pages if len(p) >= least] for k, pages in out.items()}


def share(pages, lag):
    hits = total = 0
    for p in pages:
        for a, b in zip(p, p[lag:]):
            hits += a == b
            total += 1
    return hits, total


@cache
def measure(loader, key, name, k):
    opt = dict(key)
    pages = texts(loader, opt)[name]
    if opt["glyph_units"]:
        ends = [[tuple(GLYPH.findall(w)[-k:]) for w in p] for p in pages]
    else:
        ends = [[w[-k:] for w in p] for p in pages]
    lags = (1, 2, 3)
    draws = {lag: [] for lag in lags}
    rng = random.Random(SEED)
    work = [list(p) for p in ends]
    for _ in range(DRAWS):
        for p in work:
            rng.shuffle(p)
        for lag in lags:
            h, n = share(work, lag)
            draws[lag].append(h / n)
    out = {}
    for lag in lags:
        h, n = share(ends, lag)
        r = h / n
        mean = statistics.fmean(draws[lag])
        ge = sum(d >= r - 1e-12 for d in draws[lag])
        out[lag] = {"share": r, "shuffled": mean, "se": statistics.stdev(draws[lag]) / math.sqrt(DRAWS),
                    "ratio": r / mean, "p": (1 + ge) / (DRAWS + 1), "hits": h, "pairs": n,
                    "lines": sum(map(len, pages)), "pages": len(pages)}
    return out


def targets():
    """(test, text, lag, kind, printed, source, deciding, loader note)"""
    t109 = "results/t109_112.md"
    t115 = "results/t113_116.md"
    out = []
    for test, path, first, rows in (
        ("T109", t109, 5, [("Dante", 1, "2.7 8.9 0.30 1.000"), ("Dante", 2, "66.6 8.9 7.51 0.005"),
                           ("Dante", 3, "2.6 8.9 0.29 1.000"), ("A", 1, "9.3 9.2 1.01 0.512"),
                           ("A", 2, "9.7 9.2 1.06 0.254"), ("A", 3, "8.6 9.0 0.96 0.726"),
                           ("B", 1, "10.3 10.1 1.02 0.368"), ("B", 2, "9.9 10.1 0.98 0.607"),
                           ("B", 3, "11.6 10.1 1.14 0.020")]),
        ("T115", t115, 25, [("Dante", 1, "27.2 30.9 0.88 1.000"), ("Dante", 2, "75.2 30.9 2.43 0.005"),
                            ("A", 1, "23.0 22.6 1.02 0.323"), ("B", 1, "26.6 26.4 1.01 0.438")])):
        for i, (text, lag, cells) in enumerate(rows):
            for kind, cell in zip(("share", "shuffled", "ratio", "p"), cells.split()):
                out.append((test, text, lag, kind, cell, f"{path}:{first + i}", True))
    f106 = "findings.csv:107"
    f112 = "findings.csv:113"
    extra = [("T109", "Dante", 2, "share", "66.6"), ("T109", "Dante", 2, "shuffled", "8.9"),
             ("T109", "Dante", 2, "ratio", "7.5"), ("T109", "Dante", 2, "p", "0.005"),
             ("T109", "A", 1, "ratio", "1.01"), ("T109", "A", 2, "ratio", "1.06"),
             ("T109", "A", 3, "ratio", "0.96"), ("T109", "B", 1, "ratio", "1.02"),
             ("T109", "B", 2, "ratio", "0.98"), ("T109", "B", 3, "ratio", "1.14"),
             ("T109", "B", 3, "p", "0.020")]
    out += [(*e, f106, True) for e in extra]
    extra = [("T115", "A", 1, "ratio", "1.02"), ("T115", "A", 1, "p", "0.32"),
             ("T115", "B", 1, "ratio", "1.01"), ("T115", "B", 1, "p", "0.44"),
             ("T115", "Dante", 2, "ratio", "2.43"), ("T115", "Dante", 2, "p", "0.005")]
    out += [(*e, f112, True) for e in extra]
    notes = [("T109", "B", 3, "ratio", "1.15", f106), ("T109", "B", 3, "p", "0.010", f106),
             ("T115", "A", 1, "ratio", "1.02", f112), ("T115", "A", 1, "p", "0.31", f112),
             ("T115", "B", 1, "ratio", "1.01", f112), ("T115", "B", 1, "p", "0.42", f112)]
    out += [(*e[:5], e[5] + " note", False) for e in notes]
    return out


def compare(target, got):
    test, text, lag, kind, cell, source, deciding = target
    decimals = len(cell.split(".")[1])
    scale = 0.01 if kind in ("share", "shuffled") else 1.0
    want = float(cell) * scale
    half = 0.5 * 10 ** -decimals * scale
    own = got[kind]
    if kind == "share":
        tol = half
        ok = f"{own / scale:.{decimals}f}" == cell
    else:
        if kind == "shuffled":
            se = got["se"]
        elif kind == "ratio":
            se = got["ratio"] * got["se"] / got["shuffled"]
        else:
            ht, ho = round(want * 201 - 1), round(own * 201 - 1)
            if ht <= 0 or ho <= 0 or ht >= DRAWS or ho >= DRAWS:
                pbar = (ht + ho + 1) / (2 * DRAWS + 2)
                se = math.sqrt(pbar * (1 - pbar) / DRAWS)
            else:
                se = math.sqrt(own * (1 - own) / DRAWS)
        tol = 4 * math.sqrt(2) * se + half
        ok = abs(own - want) <= tol
    return own / scale, tol / scale, ok


def rows_for(loader, opt):
    key = tuple(sorted(opt.items()))
    out = []
    for t in targets():
        test, text, lag = t[:3]
        got = measure(loader, key, text, 2 if test == "T109" else 1)[lag]
        own, tol, ok = compare(t, got)
        out.append((t, own, tol, ok))
    return out


def write(name, header, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    kept = rows_for("kept", REVIEWED)
    deleted = rows_for("deleted", REVIEWED)
    checks = []
    for (t, own_d, tol_d, ok_d), (_, own_k, tol_k, ok_k) in zip(deleted, kept):
        test, text, lag, kind, cell, source, deciding = t
        note = not deciding
        checks.append([f"{test} {text} lag {lag} {kind}", source, cell,
                       f"{own_k if note else own_d:.5f}", f"{tol_k if note else tol_d:.5f}",
                       "yes" if deciding else "no", "pass" if (ok_k if note else ok_d) else "FAIL",
                       f"{own_k:.5f}", "pass" if ok_k else "FAIL", "kept" if note else "deleted"])
    got = {(test, name): measure("deleted", tuple(sorted(REVIEWED.items())), name, k)
           for test, k in (("T109", 2), ("T115", 1)) for name in ("Dante", "A", "B")}
    lags = [got["T109", n][lag] for n in ("A", "B") for lag in (1, 2, 3)]
    control = got["T109", "Dante"][2]["ratio"]
    if any(g["ratio"] >= 1.3 and g["p"] < 0.01 for g in lags):
        call109 = "rhyme-like"
    elif all(g["ratio"] < 1.1 for g in lags):
        call109 = "refuted"
    else:
        call109 = "undecided"
    one = [got["T115", n][1] for n in ("A", "B")]
    if any(g["ratio"] >= 1.2 and g["p"] < 0.01 for g in one):
        call115 = "assonance-like"
    elif all(g["ratio"] < 1.1 for g in one):
        call115 = "refuted"
    else:
        call115 = "undecided"
    for name, source, want, own in (
            ("T109 Dante control", "tasks.csv:110", "pass", "pass" if control >= 1.5 else "fail"),
            ("T109 call", "findings.csv:107", "undecided", call109),
            ("T115 Dante check", "tasks.csv:116", "pass", "pass" if got["T115", "Dante"][2]["ratio"] > 1 else "fail"),
            ("T115 call", "findings.csv:113", "refuted", call115)):
        checks.append([name, source, want, own, "", "yes", "pass" if own == want else "FAIL", "", "", "deleted"])
    write("checks.csv", ["name", "source", "target", "recount", "tolerance", "deciding", "pass",
                         "recount_kept_loader", "pass_kept_loader", "judged_loader"], checks)

    values = []
    for loader in ("deleted", "kept"):
        for test, k in (("T109", 2), ("T115", 1)):
            for name in ("Dante", "A", "B"):
                got = measure(loader, tuple(sorted(REVIEWED.items())), name, k)
                for lag, g in got.items():
                    values.append([loader, test, name, lag, g["pages"], g["lines"], g["hits"], g["pairs"]]
                                  + [f"{g[c]:.8f}" for c in ("share", "shuffled", "ratio", "p")])
    write("recount.csv", ["loader", "test", "text", "lag", "pages", "lines", "hits", "pairs",
                          "share", "shuffled", "ratio", "p"], values)

    steps = [
        ("clean_words", "A word counts only if it is all a-z (words with ?, @nnn; or apostrophes are dropped, so the line's last word is the last clean one)",
         "scripts/vx.py:38", "Every token is kept"),
        ("glyph_units", "A glyph is cth, ckh, cph, cfh, ch, sh or one letter", "scripts/song_check.py:22",
         "One transliteration character"),
        ("min_lines", "Pages with fewer than 4 lines are left out", "scripts/t109_112.py:32", "Every page"),
        ("dante_blocks", "A Dante page is 30 consecutive verses, across cantos", "scripts/t106_verse.py:13", "A canto"),
        ("dante_select", "Dante verses are the two-space-indented lines from 'Nel mezzo', without 'Canto'; apostrophes split words",
         "scripts/t106_verse.py:23", "Non-title lines under canto headings"),
    ]
    out = []
    for key, step, where, blind in steps:
        alt = rows_for("deleted", {**REVIEWED, key: False})
        bad = [(t, own) for t, own, _, ok in alt if t[6] and not ok]
        moved = sum(f"{a[1]:.5f}" != f"{b[1]:.5f}" for a, b in zip(alt, deleted) if a[0][3] == "share")
        worst = "; ".join(f"{t[0]} {t[1]} lag {t[2]} {t[3]} {own:.3f} v {t[4]}" for t, own in bad[:3])
        out.append([step, where, blind, moved, len(bad), worst])
    bad_kept = [(t, own) for t, own, _, ok in kept if t[6] and not ok]
    moved = sum(f"{a[1]:.5f}" != f"{b[1]:.5f}" for a, b in zip(kept, deleted) if a[0][3] == "share")
    out.append(["Letters inside {...} are deleted (the loader as logged)", "issue #974",
                "Letters kept (present vx.py:37)", moved, len(bad_kept),
                "; ".join(f"{t[0]} {t[1]} lag {t[2]} {t[3]} {own:.3f} v {t[4]}" for t, own in bad_kept[:3])])
    write("unstated.csv", ["step_taken", "where", "blind_alternative", "share_cells_moved",
                           "deciding_fails_with_alternative", "examples"], out)

    for label, rows in (("deleted", deleted), ("kept", kept)):
        dec = [r for r in rows if r[0][6]]
        print(label, "deciding", len(dec), "pass", sum(r[3] for r in dec))
    print("notes under kept pass", sum(r[3] for r in kept if not r[0][6]), "of", sum(not r[0][6] for r in kept))


main()
