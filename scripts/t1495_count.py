#!/usr/bin/env python3
"""T1495: independent recount of T717, built from the reports, ledger rows and F805."""
import argparse
import json
import math
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1495_pcg import integers

READINGS = ("ZL3b", "IT2a", "GC2a")
INVENTORY = ("physical", "nolast", "split", "unknown", "short", "final", "main")
HEADER = re.compile(r"^<(f[0-9]+[rv][0-9]?|fRos)>(.*)$")
LOCUS = re.compile(r"^<(f[^.>]+)\.([0-9]+[a-z]?),(.)([A-Z][a-z0-9])[^>]*>\s*(.*)$")
GLYPH = re.compile(r"@[0-9]+;|cth|ckh|cph|cfh|ch|sh|.")
ONE = re.compile(r"@[0-9]+;|.")
SECTION_SHIFT = {"A": 0.23, "B": 0.13}
DECIDING = (("A", "1"), ("B", "2"), ("B", "3"))
REVERTS = ("readable", "split", "drop", "unknown", "paragraph", "gcmap", "ownlang", "stream",
           "calseed", "secsd")


def load(path):
    pages, loci = {}, []
    for line in path.read_text(encoding="utf-8", errors="strict").splitlines():
        if line.startswith("#"):
            continue
        if m := LOCUS.match(line):
            page, num, _, kind, text = m.groups()
            loci.append((page, num, kind, text))
        elif m := HEADER.match(line):
            pages[m[1]] = dict(re.findall(r"\$([A-Z])=([^ >]+)", m[2]))
    return pages, loci


def words_of(text, reading):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<%>", "").replace("<$>", "")
    text = re.sub(r"<[^>]*>", ".", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "").replace("'", "").replace("!", "")
    unit = ONE if reading == "GC2a" else GLYPH
    return [unit.findall(w) for w in re.split(r"[.,\s]+", text) if w]


def lines_of(reading, data, meta, opts):
    """Lines on language A or B paragraph loci, each with its inventory class."""
    pages, loci = load(data / f"{reading}-n.txt")
    rows = []
    for page, num, kind, text in loci:
        lang = meta.get(page, {}).get("L")
        if kind[0] != "P" or page == "fRos" or lang not in ("A", "B"):
            continue
        rows.append({"page": page, "num": num, "lang": lang, "end": "<$>" in text,
                     "words": words_of(text, reading)})
    vocab = {"A": set(), "B": set()}
    for row in rows:
        vocab[row["lang"]].update("".join(w) for w in row["words"])
    for i, row in enumerate(rows):
        words = row["words"]
        nxt = rows[i + 1] if i + 1 < len(rows) else None
        unread = ["?" in "".join(w) for w in words]
        split = (not row["end"] and nxt is not None and nxt["page"] == row["page"]
                 and bool(words) and bool(nxt["words"])
                 and "".join(words[-1]) + "".join(nxt["words"][0]) in vocab[row["lang"]])
        if not words or unread[-1]:
            row["class"] = "nolast"
        elif split:
            row["class"] = "split"
        elif any(unread):
            row["class"] = "unknown"
        elif len(words) < 4:
            row["class"] = "short"
        else:
            row["class"] = "final" if row["end"] else "main"
    return rows


def inventory(rows):
    out = {}
    for lang in "AB":
        sel = [r for r in rows if r["lang"] == lang]
        counts = {k: sum(r["class"] == k for r in sel) for k in INVENTORY[1:]}
        counts["physical"] = len(sel)
        out[lang] = counts
    return out


def word_sd(main_lines):
    lengths = [len(w) for r in main_lines for w in r["words"]]
    mean = sum(lengths) / len(lengths)
    return math.sqrt(sum((x - mean) ** 2 for x in lengths) / len(lengths))


def contrast(lengths):
    return lengths[-1] - sum(lengths[:-1]) / (len(lengths) - 1)


def null_sd(lines, sd):
    total = 0.0
    for x in lines:
        n = len(x)
        total += (n * sum(v * v for v in x) - sum(x) ** 2) / (n - 1) ** 2 / sd ** 2
    return math.sqrt(total) / len(lines)


def quantile(ordered, q):
    pos = q * (len(ordered) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(ordered) - 1)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (pos - lo)


def code_tokens(text):
    """Words as T442's reader splits them: a list of unit lists."""
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    text = re.sub(r"<!.*?>|<@[^>]*>", "", text)
    text = re.sub(r"\{([^}]*)\}", r"\1", text).replace("<%>", "").replace("<$>", "")
    text = re.sub(r"<[^>]*>", "", text.replace("<->", ".").replace("<~>", "."))
    units = (re.findall(r"@[0-9]{3};|.", "".join(w.split())) for w in re.split(r"[.,]", text))
    return [u for u in units if u]


def code_lines(reading, data, zl_meta):
    """Rows with T663's classes; the words a row keeps are glyph lists, or None when unreadable."""
    path = data / f"{reading}-n.txt"
    table = None
    if reading == "GC2a" and OPTS.revert != "gcmap":
        tables = Path(__file__).resolve().parents[1] / "results/t442/t442b_tables.json"
        table = json.loads(tables.read_text())["GC"]
    meta, loci = {}, []
    for line in path.read_text(encoding="utf-8").split("\n"):
        if m := re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", line):
            meta[m[1]] = dict(re.findall(r"\$(\w)=(\w+)", m[2]))
        elif m := re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)", line):
            loci.append(m.groups())
    rows = []
    for lang in "AB":
        vocab, whole, blocks, previous = {}, set(), [], None
        for page, num, locator, kind, text in loci:
            tag = zl_meta if OPTS.revert == "ownlang" else meta
            if tag.get(page, {}).get("L") != lang or not kind.startswith("P"):
                continue
            opened = "<%>" in text or locator == "@"
            if previous != page or opened and OPTS.revert != "paragraph":
                blocks.append([])
            words = []
            for units in code_tokens(text):
                w = "".join(table.get(u, "?") for u in units) if table else "".join(units)
                if OPTS.revert == "readable" or OPTS.revert == "gcmap" and reading == "GC2a":
                    good = "?" not in w and "*" not in w
                else:
                    good = re.fullmatch("[a-z]+", w)
                unit = ONE if reading == "GC2a" and not table else GLYPH
                words.append(unit.findall(w) if good else None)
            whole.update("".join(w) for w in words if w)
            for w in words[1:-1]:
                if w:
                    key = "".join(w)
                    vocab[key] = vocab.get(key, 0) + 1
            blocks[-1].append((page, num, words))
            previous = None if "<$>" in text else page
        for block in blocks:
            guessed = []
            for i, (_, _, words) in enumerate(block):
                before = block[i - 1][2] if i else None
                if OPTS.revert == "split":
                    guessed.append(bool(i and words and words[0] and before and before[-1])
                                   and "".join(before[-1] + words[0]) in whole)
                    continue
                if not i or not words or not words[0] or not before or not before[-1]:
                    guessed.append(False)
                    continue
                first = vocab.get("".join(words[0]), 0)
                guessed.append(vocab.get("".join(before[-1] + words[0]), 0) > first or not first)
            for i, (page, num, words) in enumerate(block):
                kept = words[1:] if guessed[i] and OPTS.revert != "drop" else words
                end = i + 1 == len(block)
                sizes = [w for w in kept if w]
                if not kept or not kept[-1]:
                    cls = "nolast"
                elif not end and guessed[i + 1]:
                    cls = "split"
                elif (not all(words) if OPTS.revert == "unknown"
                      else not end and (not block[i + 1][2] or not block[i + 1][2][0])):
                    cls = "unknown"
                elif len(sizes) < 4:
                    cls = "short"
                else:
                    cls = "final" if end else "main"
                rows.append({"page": page, "num": num, "lang": lang, "end": end, "words": sizes,
                             "class": cls})
    return rows


def pick_matrix(seed, k, draws, stream):
    key = seed, k, draws, stream
    if key not in MATRIX:
        if stream == "numpy":
            flat = integers(seed, k, draws * k)
            MATRIX[key] = [flat[i * k:(i + 1) * k] for i in range(draws)]
        else:
            rng = random.Random(seed)
            MATRIX[key] = [rng.choices(range(k), k=k) for _ in range(draws)]
    return MATRIX[key]


MATRIX = {}


def bootstrap(by_page, seed, draws=2000):
    """by_page: list of (sum of D, line count) per page."""
    k = len(by_page)
    sums = [t for t, _ in by_page]
    counts = [c for _, c in by_page]
    stream = ("numpy" if OPTS.convention == "code" and seed == 663 and OPTS.revert != "stream"
              else "python")
    means = [sum(map(sums.__getitem__, pick)) / sum(map(counts.__getitem__, pick))
             for pick in pick_matrix(seed, k, draws, stream)]
    means.sort()
    return quantile(means, 0.025), quantile(means, 0.975)


def page_totals(pages, values):
    out = {}
    for page, value in zip(pages, values):
        s, c = out.get(page, (0.0, 0))
        out[page] = (s + value, c + 1)
    return list(out.values())


def sd_of(xs):
    mean = sum(xs) / len(xs)
    return math.sqrt(sum((x - mean) ** 2 for x in xs) / (len(xs) - 1))


def cells_of(rows, meta, sections):
    out = {}
    for r in rows:
        hand = meta.get(r["page"], {}).get("H")
        if hand not in tuple("12345"):
            continue
        group = meta[r["page"]].get("I", "?") if sections else "*"
        out.setdefault((r["lang"], hand, group), []).append(r)
    return dict(sorted(out.items()))


def score_cell(lines, gate_shift, sd=None):
    main = [r for r in lines if r["class"] == "main"]
    final = [r for r in lines if r["class"] == "final"]
    if not main or not final:
        return None
    sd = sd or word_sd(main)
    lengths = [[len(w) for w in r["words"]] for r in final]
    pages = [r["page"] for r in final]
    values = [contrast(x) / sd for x in lengths]
    totals = page_totals(pages, values)
    mean = sum(values) / len(values)
    low, high = bootstrap(totals, 663)
    reps = [bootstrap(totals, 10000 + i) for i in range(OPTS.reps)]
    cell = {"pages": len(set(pages)), "lines": len(final), "sd": sd, "mean": mean,
            "low": low, "high": high,
            "se_low": sd_of([a for a, _ in reps]) if reps else 0.0,
            "se_high": sd_of([b for _, b in reps]) if reps else 0.0,
            "null_sd": null_sd(lengths, sd)}
    rng = random.Random(717)
    hits = unplanted = 0
    lows = []
    for _ in range(20):
        shuffled = []
        for x in lengths:
            y = sorted(x)
            rng.shuffle(y)
            shuffled.append(contrast(y) / sd)
        planted = [v + gate_shift for v in shuffled]
        lo = bootstrap(page_totals(pages, planted), 663)[0]
        lows.append(lo)
        hits += lo > 0
        unplanted += bootstrap(page_totals(pages, shuffled), 663)[0] > 0
    cell.update(hits=hits, unplanted=unplanted, min_low=min(lows), max_low=max(lows))
    rng = random.Random(717 if OPTS.convention == "code" and OPTS.revert != "calseed" else 663)
    z = []
    for _ in range(200):
        total = 0.0
        for x in lengths:
            y = sorted(x)
            rng.shuffle(y)
            total += contrast(y) / sd
        z.append(total / len(lengths) / cell["null_sd"])
    cell["z"] = z
    return cell


def moments(z):
    n = len(z)
    mean = sum(z) / n
    var = sum((v - mean) ** 2 for v in z) / n
    m4 = sum((v - mean) ** 4 for v in z) / n
    return mean, var, math.sqrt(var / n), math.sqrt(max(m4 - var * var, 0.0) / n)


def main():
    global OPTS
    ap = argparse.ArgumentParser()
    ap.add_argument("data", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--inventory", action="store_true")
    ap.add_argument("--reps", type=int, default=40)
    ap.add_argument("--convention", choices=("first", "code"), default="first")
    ap.add_argument("--revert", choices=REVERTS, help="with --convention code, undo one step")
    OPTS = ap.parse_args()
    meta = load(OPTS.data / "ZL3b-n.txt")[0]
    OPTS.out.mkdir(parents=True, exist_ok=True)
    inv = ["reading\tlang\t" + "\t".join(INVENTORY)
           + "\tfinal_assigned\tfinal_omitted\tmain_assigned\tmain_omitted"]
    cell_rows = ["reading\tlang\thand\tgroup\tpages\tlines\tword_sd\tnull_sd\tmean\tlow\tse_low"
                 "\thigh\tse_high\thits\tunplanted\tmin_low\tmax_low"]
    section_rows = ["reading\tlang\tfinal_lines\traw_d\tsd\tstandardized_d"]
    calls, z_all, z_cells = [], [], ["reading\tlang\thand\tmean\tvariance\tmean_in_se"]
    for reading in READINGS:
        rows = (code_lines(reading, OPTS.data, meta) if OPTS.convention == "code"
                else lines_of(reading, OPTS.data, meta, OPTS))
        for lang in "AB":
            pooled = [r for r in rows if r["lang"] == lang]
            sd = word_sd([r for r in pooled if r["class"] == "main"])
            values = [contrast([len(w) for w in r["words"]]) for r in pooled if r["class"] == "final"]
            raw = sum(values) / len(values)
            section_rows.append(f"{reading}\t{lang}\t{len(values)}\t{raw:.6f}\t{sd:.6f}\t{raw / sd:.6f}")
        for lang, counts in inventory(rows).items():
            extra = []
            for cls in ("final", "main"):
                sel = [r for r in rows if r["lang"] == lang and r["class"] == cls]
                got = sum(meta[r["page"]].get("H") in tuple("12345") for r in sel)
                extra += [got, len(sel) - got]
            inv.append("\t".join(map(str, [reading, lang] + [counts[k] for k in INVENTORY] + extra)))
        if OPTS.inventory:
            continue
        hand_cells = {}
        for sections in (False, True):
            for (lang, hand, group), lines in cells_of(rows, meta, sections).items():
                if sections and sum(r["class"] == "final" for r in lines) < 20:
                    continue
                hand_sd = sections and OPTS.convention == "code" and OPTS.revert != "secsd"
                sd = hand_cells[lang, hand]["sd"] if hand_sd else None
                c = score_cell(lines, SECTION_SHIFT[lang], sd)
                if c is None:
                    continue
                digits = 6 if OPTS.convention == "first" else 9
                cell_rows.append("\t".join(
                    [reading, lang, hand, group, str(c["pages"]), str(c["lines"])]
                    + [f"{c[k]:.{digits}f}" for k in ("sd", "null_sd", "mean", "low", "se_low", "high", "se_high")]
                    + [str(c["hits"]), str(c["unplanted"]), f"{c['min_low']:.6f}", f"{c['max_low']:.6f}"]))
                if not sections:
                    hand_cells[lang, hand] = c
                    z_all += c["z"]
                    mean, var, se, _ = moments(c["z"])
                    if OPTS.convention == "code":
                        row = f"{mean:.9f}\t{var:.9f}\t{mean * math.sqrt(len(c['z'])):.9f}"
                    else:
                        row = f"{mean:.6f}\t{var:.6f}\t{mean / se:.5f}"
                    z_cells.append(f"{reading}\t{lang}\t{hand}\t{row}")
        testable = [hand_cells[k] for k in DECIDING if k in hand_cells and hand_cells[k]["hits"] >= 16]
        above = sum(c["low"] > 0 for c in testable)
        call = ("untestable" if len(testable) < 2 else "shared" if above == len(testable)
                else "one hand's" if above == 1 else "mixed")
        calls.append(f"{reading}\t{len(testable)}\t{above}\t{call}")
    (OPTS.out / "inventory.tsv").write_text("\n".join(inv) + "\n")
    if OPTS.inventory:
        return
    mean, var, se_mean, se_var = moments(z_all)
    (OPTS.out / "pooled.tsv").write_text("\n".join(section_rows) + "\n")
    (OPTS.out / "cells.tsv").write_text("\n".join(cell_rows) + "\n")
    (OPTS.out / "calibration_cells.tsv").write_text("\n".join(z_cells) + "\n")
    (OPTS.out / "calibration.tsv").write_text(
        "draws\tmean\tse_mean\tvariance\tse_variance\n"
        f"{len(z_all)}\t{mean:.6f}\t{se_mean:.6f}\t{var:.6f}\t{se_var:.6f}\n")
    (OPTS.out / "calls.tsv").write_text("reading\ttestable\tabove_zero\tcall\n" + "\n".join(calls) + "\n")


if __name__ == "__main__":
    main()
