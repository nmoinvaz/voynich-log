"""T1605 recount under the conventions of T673's code, plus the checks and the unstated steps.

usage: t1605_code.py OUTPUT_DIR
"""
import csv
import hashlib
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1605_count as blind

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = "early/2026-12-18-scratchpad/base60_result.md"
LATIN_TXT = os.path.expanduser(
    "~/Source/voynich-research/voynich_phase28/data/source_texts/latin.txt")
LATIN_SHA = "b02e2bf8f01fc2b155e9e3ea9f7f99c39bafccca7ba9b4e5e5ad493743cbef6d"

CODE = {"braces": "delete", "arrow": "join", "odd_words": "drop", "latin": "txt",
        "rates": "code", "layout": "argument and value", "sine_round": "thirds",
        "sine_60": "written 0", "split": "code",
        "arg_order": "low first", "h2": "pairs - H1", "repeat": "n"}

# daily motion in units of 60**-4 degrees
CODE_RATES = {"sun": (0, 59, 8, 19, 37), "moon": (13, 10, 35, 1, 15)}


def voynich_words(cfg):
    words = []
    with open(blind.ZL, encoding="latin-1") as f:
        for line in f:
            if not line.startswith("<f"):
                continue
            text = line.split(">", 1)[1]
            text = re.sub(r"<![^>]*>", "", text)
            if cfg["arrow"] == "break":
                text = text.replace("<->", ".")
            if cfg["braces"] == "delete":
                text = re.sub(r"\{[^}]*\}|<[^>]*>", "", text)
            else:
                text = re.sub(r"<[^>]*>", "", text).replace("{", "").replace("}", "")
            text = re.sub(r"\[([^:\]]*)[^\]]*\]", r"\1", text)
            if cfg["odd_words"] == "strip":
                text = re.sub(r"@\d+;", "", text)
            seps = r"[.,\s=\-!]+" if cfg["split"] == "code" else r"[.,\s]+"
            for w in re.split(seps, text):
                if cfg["odd_words"] == "strip":
                    w = "" if "?" in w else re.sub(r"[^a-z]", "", w.lower())
                if re.fullmatch(r"[a-z]+", w):
                    words.append(w)
    return words


def latin_words(cfg, n):
    if cfg["latin"] == "xml":
        return blind.latin_words(n)
    with open(LATIN_TXT, "rb") as f:
        data = f.read()
    if hashlib.sha256(data).hexdigest() != LATIN_SHA:
        raise SystemExit("latin.txt changed")
    return re.findall(r"[a-z]+", data.decode("utf-8").lower())[:n]


def motion_numbers(cfg, name, count):
    """Yield the table's numbers, each a tuple of base-60 digits."""
    if cfg["rates"] == "code":
        digits = CODE_RATES[name]
    else:
        digits = blind.RATES[name]
    places = len(digits) - 1
    daily = sum(d * 60 ** (places - i) for i, d in enumerate(digits))
    for day in range(1, count + 1):
        deg, frac = divmod(day * daily % (360 * 60 ** places), 60 ** places)
        value = [deg // 60, deg % 60]
        value += [frac // 60 ** (places - i) % 60 for i in range(1, places + 1)]
        if cfg["layout"] == "argument and value":
            argument = (day % 60, day // 60 % 60)
            yield argument if cfg["arg_order"] == "low first" else argument[::-1]
            yield tuple(value)
        else:
            yield tuple(value[:4])


def sine_numbers(cfg):
    for arg in range(1, 5401):
        a = arg / 60
        v = 60 * math.sin(math.radians(a))
        if cfg["sine_round"] == "thirds":
            seconds = round(v * 216000) // 60
        else:
            seconds = round(v * 3600)
        whole = seconds // 3600
        if cfg["sine_60"] == "written 0":
            whole %= 60
        yield divmod(arg, 60)
        yield (whole, seconds // 60 % 60, seconds % 60)


def measure(cfg, words):
    m = blind.measure(words)
    pairs = blind.collections.Counter(p for w in words for p in zip(w, w[1:]))
    m["h2_cond"] = m["h2"]
    m["h2_pairs_minus_h1"] = blind.entropy(pairs) - m["h1"] if pairs else 0.0
    if cfg["h2"] == "pairs - H1":
        m["h2"] = m["h2_pairs_minus_h1"]
    m["same_pct"] = 100 * m["same_hits"] / (m["words"] - (cfg["repeat"] == "n-1"))
    return m


def rows(cfg):
    voynich = voynich_words(cfg)
    n = len(voynich)
    out = {"Voynich ZL": measure(cfg, voynich),
           "Latin prose (Apuleius)": measure(cfg, latin_words(cfg, n))}
    for name, label in (("sun", "sun mean motion"), ("moon", "moon mean motion"),
                        ("sine", "sine table")):
        if name == "sine":
            numbers = list(sine_numbers(cfg))
        else:
            numbers = list(motion_numbers(cfg, name, n))
        for style_name, style in blind.STYLES.items():
            for unit in blind.UNITS:
                words = list(blind.table_words(numbers, style, unit))
                if name != "sine":
                    words = words[:n]
                out[f"{label}, {style_name}, {unit}"] = measure(cfg, words)
    return out


COLUMNS = (("Words", "words", "{:,}"), ("Word types", "types", "{:,}"),
           ("Types seen once", "once_pct", "{:.0f}%"), ("Top 10 words", "top10_pct", "{:.1f}%"),
           ("Top 60 words", "top60_pct", "{:.1f}%"),
           ("Glyphs per word", "glyphs_per_word", "{:.1f}"),
           ("Distinct glyphs", "distinct_glyphs", "{}"), ("H1", "h1", "{:.2f}"),
           ("H2", "h2", "{:.2f}"), ("Same word twice", "same_pct", "{:.2f}%"))


def report_rows():
    with open(os.path.join(ROOT, REPORT), encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if line.startswith("|") and len(cells) == 11 and cells[0] != "Text" \
                    and not cells[0].startswith("---"):
                yield number, cells[0], cells[1:]


def cell_checks(mine):
    for number, text, cells in report_rows():
        for (title, key, fmt), target in zip(COLUMNS, cells):
            got = fmt.format(mine[text][key])
            yield f"{text}: {title}", target, got, f"{REPORT}:{number}"


def table_rows(mine):
    return {k: v for k, v in mine.items() if " = word" in k}


def span(values, fmt):
    return f"{fmt.format(min(values))} to {fmt.format(max(values))}"


def finding_checks(mine):
    """Yield (name, F752 value, recount value) for every number in F752."""
    v, latin = mine["Voynich ZL"], mine["Latin prose (Apuleius)"]
    for label, m, targets in (("Voynich", v, ("8,247", "12.2%", "1.86", "0.79%")),
                              ("Latin", latin, ("14,541", "10.2%", "3.25", "0.02%"))):
        for (title, key, fmt), target in zip(
                (("types", "types", "{:,}"), ("top 10", "top10_pct", "{:.1f}%"),
                 ("H2", "h2", "{:.2f}"), ("same word twice", "same_pct", "{:.2f}%")), targets):
            yield f"{label} {title}", target, fmt.format(m[key])
    tables = table_rows(mine)
    digit = [m for k, m in tables.items() if k.endswith("digit = word")]
    whole = [m for k, m in tables.items() if k.endswith("whole number = word")]
    yield "tables top 10 range", "0.2% to 38.5%", span([m["top10_pct"] for m in tables.values()],
                                                      "{:.1f}%")
    yield "tables H2 range", "0.00 to 5.90", span([m["h2"] for m in tables.values()], "{:.2f}")
    yield "digit = word types", "60 to 91", span([m["types"] for m in digit], "{:,}")
    yield "whole number = word types", "8,621 to 22,579", span([m["types"] for m in whole], "{:,}")
    yield "whole number = word seen once", "84% to 100%", span([m["once_pct"] for m in whole],
                                                              "{:.0f}%")
    yield "table versions", "18", str(len(tables))
    yield "sample size", "37,958", f"{v['words']:,}"
    for unit, target in (("digit = word", "27,000"), ("whole number = word", "10,800")):
        sizes = {m["words"] for k, m in tables.items() if k.startswith("sine") and k.endswith(unit)}
        yield f"sine sample, {unit}", target, " and ".join(f"{s:,}" for s in sorted(sizes))


def inside(mine, text):
    tables = table_rows(mine).values()
    return all(min(t[k] for t in tables) <= mine[text][k] <= max(t[k] for t in tables)
               for k in ("top10_pct", "h2"))


def gate_checks(mine):
    v, latin = inside(mine, "Voynich ZL"), inside(mine, "Latin prose (Apuleius)")
    yield "gate V: Voynich inside the table ranges", "true", str(v).lower()
    yield "gate L: Latin inside the table ranges", "true", str(latin).lower()
    call = "control-failed" if v and latin else "not control-failed"
    yield "call", "control-failed", call


def write_csv(path, header, body):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(body)


def main():
    out = sys.argv[1]
    variants = {"code": CODE, "braces kept": {**CODE, "braces": "keep"},
                "H2 conditional": {**CODE, "h2": "conditional"}}
    results = {name: rows(cfg) for name, cfg in variants.items()}
    mine = results["code"]

    keys = list(mine["Voynich ZL"])
    write_csv(os.path.join(out, "code.csv"), ["variant", "text"] + keys,
              [[name, text] + [f"{m[k]:.6f}" if isinstance(m[k], float) else m[k] for k in keys]
               for name, table in results.items() for text, m in table.items()])

    checks = []
    findings = "findings.csv:753"
    for name, target, got in list(finding_checks(mine)) + list(gate_checks(mine)):
        checks.append([name, target, got, "exact at printed digits", "yes" if target == got else "no",
                       "yes", findings])
    for name, target, got, source in cell_checks(mine):
        checks.append([name, target, got, "exact at printed digits", "yes" if target == got else "no",
                       "no", source])
    write_csv(os.path.join(out, "checks.csv"),
              ["name", "T673", "recount", "tolerance", "pass", "deciding", "source"], checks)

    extra = []
    for name, table in results.items():
        tables = table_rows(table)
        for label, kept in (("all 18", tables.values()),
                            ("without one-glyph-word rows",
                             [m for m in tables.values() if m["max_word_glyphs"] > 1])):
            extra.append([name, label, len(kept), span([m["h2"] for m in kept], "{:.2f}")])
    write_csv(os.path.join(out, "h2_range.csv"), ["variant", "rows", "count", "H2 range"], extra)

    calls = []
    for name, table in results.items():
        gates = [got for _, _, got in gate_checks(table)]
        v = table["Voynich ZL"]
        calls.append([name, v["words"], v["types"], f"{v['top10_pct']:.1f}%", f"{v['h2']:.2f}",
                      f"{v['same_pct']:.2f}%"] + gates)
    write_csv(os.path.join(out, "variants.csv"),
              ["variant", "Voynich words", "types", "top 10", "H2", "same word twice", "gate V",
               "gate L", "call"], calls)

    steps = (
        ("braces", "keep", "{...} letters", "deleted", "kept", "base60.py:28"),
        ("arrow", "break", "<-> drawing gap", "removed, joining the words", "word break",
         "base60.py:28"),
        ("odd_words", "strip", "words with other characters", "dropped unless all a-z",
         "only ? words dropped, other characters stripped", "base60.py:31"),
        ("latin", "xml", "Latin input file", "command-line argument; latin.txt reproduces it",
         "apuleius.xml body without notes", "base60.py:34-35,76"),
        ("rates", "ptolemy", "daily mean motion", "0;59,8,19,37 and 13;10,35,1,15",
         "Ptolemy's rates", "base60.py:43,77"),
        ("layout", "value only", "mean-motion row", "argument (2 digits) and value (6 digits)",
         "value only (4 digits)", "base60.py:48,66,82"),
        ("sine_round", "seconds", "sine rounding", "rounded to thirds, cut to seconds",
         "rounded to seconds", "base60.py:54-55"),
        ("sine_60", "written 60", "sin 90 = 60", "integer part mod 60, written 0",
         "written 60", "base60.py:38"),
        ("split", "blind", "word separators", ". , space = - !", ". , space", "base60.py:30"),
        ("h2", "conditional", "H2 formula", "H(pairs) - H1 of all glyphs",
         "H(pairs) - H(first of pair)", "base60.py:14-15"),
        ("repeat", "n-1", "same-word-twice denominator", "words", "words - 1", "base60.py:19"),
    )
    base = {r[0]: r[2] for r in checks}
    unstated = []
    for key, other, step, code, mine_blind, source in steps:
        changed = rows({**CODE, key: other})
        cells = [(n, t, g) for n, t, g, _ in cell_checks(changed)]
        deciding = list(finding_checks(changed)) + list(gate_checks(changed))
        moved = sum(g != base[n] for n, _, g in cells)
        failed = [n for n, t, g in deciding if t != g]
        unstated.append([step, code, mine_blind, source, moved, len(failed), "; ".join(failed)])
    for step, choice, source in (
            ("locus types", "every <f line", "base60.py:26"),
            ("alternate readings", "first reading", "base60.py:29"),
            ("equal sample", "first N words; sine all", "base60.py:34-35,68-69"),
            ("sine arguments", "0;1 to 90;0 in 1' steps", "base60.py:50-55"),
            ("glyph sets", "tens and units letters; ten and unit wedges; zero sign",
             "base60.py:57-61")):
        unstated.append([step, choice, "same", source, 0, 0, ""])
    write_csv(os.path.join(out, "unstated.csv"),
              ["step", "T673 code", "blind choice", "code line",
               "report cells changed by blind choice", "deciding values failing under blind choice",
               "which"], unstated)

    slips = []
    for key, other, what, source in (
            ("sine_60", "written 60", "sin 90 written as 0", "base60.py:38"),
            ("arg_order", "high first", "argument written units first, value high first",
             "base60.py:48,82")):
        changed = rows({**CODE, key: other})
        cells = [f"{n} {base[n]} -> {g}" for n, _, g, _ in cell_checks(changed) if g != base[n]]
        deciding = sum(t != g for _, t, g in
                       list(finding_checks(changed)) + list(gate_checks(changed)))
        slips.append([what, source, len(cells), deciding, "; ".join(cells)])
    write_csv(os.path.join(out, "slips.csv"),
              ["slip", "code line", "cells changed if fixed", "deciding values failing if fixed",
               "cells"], slips)

    failing = [c for c in checks if c[4] == "no"]
    print(f"checks {len(checks)} deciding {sum(c[5] == 'yes' for c in checks)} "
          f"failing {len(failing)} deciding_failing {sum(c[5] == 'yes' for c in failing)}")
    for c in failing:
        print("FAIL", c)


if __name__ == "__main__":
    main()
