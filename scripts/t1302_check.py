"""Judge T586's numbers against the recount. Usage: t1302_check.py REPO OUT
Reads OUT/{reviewed,no_*}.json and T586's t586.md, controls.md and finding F685 under REPO."""
import csv
import json
import math
import re
import sys
from pathlib import Path

REPO, OUT = Path(sys.argv[1]), Path(sys.argv[2])
MD, CTL = "results/t586/t586.md", "results/t586/controls.md"
ROOT2000 = math.sqrt(2000)
SUBSET = {"all pairs": "all", "same-glyph pairs removed": "all_diff", "inside a paragraph": "within",
          "inside a paragraph, same-glyph removed": "within_diff", "across a paragraph start": "across",
          "across a start, same-glyph removed": "across_diff", "line 1 above, later line below": "l1",
          "later line above, later line below": "later", "no gallows-initial line in the pair": "nogal",
          "no gallows-initial, same-glyph removed": "nogal_diff"}
UNSTATED = [
    ("fros", "which pages are read", "page names must match f<number><r|v>, so the rosette page is left out",
     "every page with $L A or B"),
    ("notilde", "how <~> reads", "tag removed, the words around it join", "word break"),
    ("at", "what marks a paragraph start", "<%> or an @ locus", "<%> only"),
    ("azwords", "which tokens are words", "only tokens of a-z, so words with ?, ' or @nnn; are dropped",
     "every token, ' removed"),
    ("topshare", "whose share must reach .5 in the planted test", "the top ten cells'", "the five planted cells'"),
]


def rows_of(path):
    return (REPO / path).read_text().splitlines()


def checks(r):
    out = []

    def add(name, ref, theirs, mine, tol, deciding, ok):
        out.append({"name": name, "source": ref, "T586": theirs, "recount": mine,
                    "tolerance": tol, "deciding": "yes" if deciding else "no", "pass": "yes" if ok else "NO"})

    def exact(name, ref, theirs, mine, deciding=False):
        add(name, ref, theirs, mine, "exact", deciding, str(theirs).replace(",", "") == str(mine))

    def drawn(name, ref, theirs, mine, se, deciding=False, scale=1.0):
        text = str(theirs).rstrip("%")
        places = len(text.split(".")[1]) if "." in text else 0
        value = mine * scale
        tol = 3 * se * scale + 0.5 * 10 ** -places
        add(name, ref, theirs, f"{value:.4f}", f"{tol:.4f}", deciding, abs(float(text) - value) <= tol + 1e-12)

    def mi_z(name, ref, theirs, cell, deciding=False):
        drawn(name, ref, theirs, cell["z"], cell["se_z"], deciding)

    def ratio(name, ref, theirs, cell, deciding=False):
        oe = cell["value"] / cell["mean"]
        drawn(name, ref, theirs, oe, oe * cell["sd"] / cell["mean"] / ROOT2000, deciding)

    def cell(lang, x, y, table="cells"):
        c = r[lang][table].get(f"{x}>{y}")
        return c or {"o": 0, "e": 0.0, "sd": 0.0}

    def pair(name, ref, lang, x, y, o=None, e=None, oe=None, z=None, deciding=False, table="cells"):
        c = cell(lang, x, y, table)
        if o is not None:
            exact(f"{name} O", ref, o, c["o"], deciding)
        if e is not None:
            drawn(f"{name} E", ref, e, c["e"], c["sd"] / ROOT2000)
        if oe is not None:
            v = c["o"] / c["e"]
            drawn(f"{name} O/E", ref, oe, v, v * c["sd"] / c["e"] / ROOT2000, deciding)
        if z is not None:
            v = (c["o"] - c["e"]) / c["sd"]
            drawn(f"{name} z", ref, z, v, math.sqrt((1 + v * v / 2) / 2000))

    # finding F685
    line = next(i for i, t in enumerate(rows_of("findings.csv"), 1) if t.startswith("F685,"))
    F = f"findings.csv:{line}"
    for lang, n, diff, later, l1, across, gal, share, ctl, succ, null, end, plant in (
            ("A", "1,443", "8.5", "13.9", "0.8", "0.8", "0.30", "0.56", "0.47", "0.27", "0.20", "-1.5", 18),
            ("B", "2,384", "14.4", "8.2", "0.4", "1.0", "0.55", "0.54", "0.45", "0.21", "0.18", "-0.9", 20)):
        d = r[lang]
        s = d["subsets"]
        exact(f"F685 {lang} same-page pairs", F, n, d["counts"]["pairs"], True)
        mi_z(f"F685 {lang} same-glyph removed MI z", F, diff, s["open:all_diff"], True)
        mi_z(f"F685 {lang} later->later MI z", F, later, s["open:later"], True)
        mi_z(f"F685 {lang} line 1->2 MI z", F, l1, s["open:l1"], True)
        mi_z(f"F685 {lang} across a start MI z", F, across, s["open:across"], True)
        mi_z(f"F685 {lang} last glyph->opening inside paragraphs MI z", F, end, s["end:within"], True)
        ratio(f"F685 {lang} gallows>gallows O/E", F, gal, d["gallows"]["gal>gal"], True)
        drawn(f"F685 {lang} top ten share of positive excess", F, share, d["shares"]["pos_share"],
              d["shares"]["se"]["pos_share"], True)
        drawn(f"F685 {lang} top ten share, shuffled 95th percentile", F, ctl, d["pool"]["pos_share"]["p95"],
              d["pool"]["pos_share"]["se"], True)
        exact(f"F685 {lang} top successor share", F, succ, f"{d['counts']['successor']:.2f}", True)
        drawn(f"F685 {lang} top successor share, shuffled", F, null, d["successor"]["all"]["mean"],
              d["successor"]["all"]["sd"] / ROOT2000, True)
        p = (d["plant"]["joint"] + 0.5) / (d["plant"]["datasets"] + 1)
        drawn(f"F685 {lang} planted habit found of 20", F, plant, p * 20 if d["plant"]["joint"] < d["plant"]["datasets"]
              else 20.0, math.sqrt(20 * p * (1 - p)), True)
    for lang, x, y, oe in (("A", "o", "q", "2.02"), ("A", "q", "ch", "2.61"), ("B", "q", "ch", "3.43"),
                           ("B", "q", "sh", "3.02"), ("B", "d", "q", "1.74")):
        pair(f"F685 {lang} {x}>{y}", F, lang, x, y, oe=oe, deciding=True)

    # t586.md
    md = rows_of(MD)
    lang, kind, section = None, None, ""
    for i, text in enumerate(md, 1):
        ref = f"{MD}:{i}"
        if text.startswith("### "):
            section = text[4:]
            kind = "end" if section.startswith("Last glyph") else "open"
            continue
        head = re.match(r"\*\*([AB])\*\*: (.*)", text)
        cols = [c.strip() for c in text.strip("|").split("|")] if text.startswith("|") else []
        if section.startswith(("Opening", "Last glyph")) and cols and cols[0] in SUBSET:
            name = SUBSET[cols[0]]
            for lg, (n, z, oe) in zip("AB", (cols[1:4], cols[4:7])):
                s = r[lg]["subsets"][f"{kind}:{name}"]
                exact(f"{lg} {kind} {name} pairs", ref, n, s["n"])
                mi_z(f"{lg} {kind} {name} MI z", ref, z, s)
                if oe != "-":
                    ratio(f"{lg} {kind} {name} same-glyph O/E", ref, oe, r[lg]["same"][f"{kind}:{name}"])
        elif section.startswith("The ten cells") and head:
            lang = head[1]
            d = r[lang]
            got = re.search(r"total excess ([\d.]+) bits \(MI ([\d.]+), null ([\d.]+)\); top ten share (\d+%); "
                            r"diagonal share (-?\d+%)", head[2])
            a = d["subsets"]["open:all"]
            se = a["sd"] / ROOT2000
            drawn(f"{lang} total excess", ref, got[1], d["shares"]["total_excess"], se)
            exact(f"{lang} MI of the data", ref, got[2], f"{a['value']:.3f}")
            drawn(f"{lang} null mean MI", ref, got[3], a["mean"], se)
            drawn(f"{lang} top ten share of total excess", ref, got[4], d["shares"]["total_share"],
                  d["shares"]["se"]["total_share"], scale=100)
            diag = sum(c["share"] for k, c in d["shares"]["cells"].items() if k.split(">")[0] == k.split(">")[1])
            spread = math.sqrt(sum(c["se"] ** 2 for k, c in d["shares"]["cells"].items()
                                   if k.split(">")[0] == k.split(">")[1]))
            drawn(f"{lang} diagonal share", ref, got[5], diag, spread, scale=100)
        elif section.startswith("The ten cells") and len(cols) == 8 and cols[2].isdigit():
            x, y, o, e, oe, z, share, rev = cols
            name = f"{lang} top cell {x}>{y}"
            pair(name, ref, lang, x, y, o=o, e=e, oe=oe, z=z)
            c = r[lang]["shares"]["cells"][f"{x}>{y}"]
            drawn(f"{name} share", ref, share, c["share"], c["se"], scale=100)
            listed = (lang, x, y) in (("A", "o", "q"), ("A", "q", "ch"), ("B", "q", "ch"), ("B", "q", "sh"),
                                      ("B", "d", "q"))
            if listed:
                exact(f"F685 {lang} {x}>{y} count", ref, o, cell(lang, x, y)["o"], True)
            pair(f"{'F685 ' if listed else ''}{lang} reverse {y}>{x}", ref, lang, y, x, oe=rev, deciding=listed)
        elif section.startswith("Concentration") and len(cols) == 3 and cols[1]:
            for lg, v in zip("AB", cols[1:]):
                d = r[lg]
                if cols[0].startswith("Concentration"):
                    drawn(f"{lg} concentration", ref, v, d["shares"]["concentration"], d["shares"]["se"]["concentration"])
                elif cols[0].startswith("Same") and "Concentration" in md[i - 2]:
                    drawn(f"{lg} concentration, shuffled 95th", ref, v, d["pool"]["concentration"]["p95"],
                          d["pool"]["concentration"]["se"])
                elif cols[0].startswith("Exploratory: top ten share"):
                    drawn(f"{lg} top ten share of positive excess", ref, v, d["shares"]["pos_share"],
                          d["shares"]["se"]["pos_share"])
                elif cols[0].startswith("Same") and "top ten share" in md[i - 2]:
                    drawn(f"{lg} top ten share, shuffled 95th", ref, v, d["pool"]["pos_share"]["p95"],
                          d["pool"]["pos_share"]["se"])
                elif cols[0].startswith("Top-successor share, data"):
                    data, null = re.match(r"([\d.]+) \(([\d.]+)\)", v).groups()
                    exact(f"{lg} top successor share", ref, data, f"{d['counts']['successor']:.2f}")
                    drawn(f"{lg} top successor share, shuffled", ref, null, d["successor"]["all"]["mean"],
                          d["successor"]["all"]["sd"] / ROOT2000)
                elif "cells needed" in cols[0]:
                    half, median = re.match(r"(\d+) \((\d+)\)", v).groups()
                    exact(f"{lg} cells for half the positive excess", ref, half, d["shares"]["half"])
                    exact(f"{lg} cells for half, shuffled median", ref, median, round(d["pool"]["half_median"]))
                elif cols[0].startswith("Top-successor share z"):
                    for name, z in zip(("all", "all_diff"), v.split(" / ")):
                        mi_z(f"{lg} successor share z {name}", ref, z, d["successor"][name])
        elif section.startswith("Gallows") and cols and cols[0] in r["A"]["gallows"]:
            for lg, (o, e, oe, z) in zip("AB", (cols[1:5], cols[5:9])):
                g = r[lg]["gallows"][cols[0]]
                decide = cols[0] in ("gal>gal", "same_gallows", "other_gallows")
                tag = f"{'F685 ' if decide else ''}{lg} {cols[0]}"
                exact(f"{tag} O", ref, o, g["value"], decide)
                drawn(f"{lg} {cols[0]} E", ref, e, g["mean"], g["sd"] / ROOT2000)
                ratio(f"{tag} O/E", ref, oe, g, decide)
                mi_z(f"{lg} {cols[0]} z", ref, z, g)
        elif section.startswith("Cells with") and (head or text.startswith("Closing")):
            if head:
                parts, table, label = [(head[1], head[2])], "cells", "strong"
            else:
                parts, table, label = re.findall(r"([AB]): ([^;]*)", text.split(": ", 1)[1]), "end_cells", "closing"
            for lg, listed in parts:
                found = re.findall(r"([a-z]+)>([a-z]+) (\d+)/([\d.]+) \(z (-?[\d.]+)\)", listed)
                for x, y, o, e, z in found:
                    pair(f"{lg} {label} cell {x}>{y}", ref, lg, x, y, o=o, e=e, z=z, table=table)
                strong = [k for k, c in r[lg][table].items()
                          if c["e"] >= 5 and c["sd"] and abs((c["o"] - c["e"]) / c["sd"]) >= 4]
                exact(f"{lg} {label} cells, same set", ref, " ".join(sorted(f"{x}>{y}" for x, y, *_ in found)) or "none",
                      " ".join(sorted(strong)) or "none")
        elif section.startswith("Power") and len(cols) == 5 and cols[0] in "AB" and cols[0]:
            lg, which, n, median, z = cols
            k = "open" if which == "opening" else "end"
            p = r[lg]["power"][k]
            exact(f"{lg} {k} power size", ref, n, p["n"])
            drawn(f"{lg} {k} power median z", ref, median, p["median_z"], p["se"])
            mi_z(f"{lg} {k} across z (power table)", ref, z, r[lg]["subsets"][f"{k}:across"])

    # controls.md: planted habit and the F325 reproduction
    f325 = {"line start -> next line start F F MI z": ("FF", "z"), "line end -> next line start L F MI z": ("LF", "z"),
            "word i -> word i+1 L L MI z": ("LL", "z"), "same opening O/E": ("FF", "oe"),
            "two lines down same-glyph O/E": ("two", "oe"), "same word twice O/E": ("word", "oe")}
    for i, text in enumerate(rows_of(CTL), 1):
        ref = f"{CTL}:{i}"
        cols = [c.strip() for c in text.strip("|").split("|")] if text.startswith("|") else []
        if len(cols) == 5 and cols[0] in f325:
            name, lg = cols[0], cols[1]
            key, what = f325[name]
            c = r[lg]["f325"][key]
            drawn(f"{lg} F325 {name}", ref, cols[2], c[what], c["se_" + what])
        elif len(cols) == 7 and cols[0] in ("A", "B") and "/" in cols[1]:
            lg = cols[0]
            p = r[lg]["plant"]
            q = (p["top5"] + 0.5) / (p["datasets"] + 1)
            drawn(f"{lg} planted, five cells in top ten of 20", ref, cols[1].split("/")[0],
                  20 * p["top5"] / p["datasets"], math.sqrt(20 * q * (1 - q)))
            for label, v, key in (("top ten share", cols[3], "total_share"), ("MI z", cols[4], "z"),
                                  ("concentration", cols[5], "concentration")):
                drawn(f"{lg} planted median {label}", ref, v, p["median_" + key], p["se_median_" + key])
    return out


def main():
    read = lambda n: json.loads((OUT / n).read_text())
    main_checks = checks(read("reviewed.json"))
    with (OUT / "checks.csv").open("w", newline="") as h:
        w = csv.DictWriter(h, list(main_checks[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(main_checks)
    base = {c["name"] + "@" + c["source"]: c for c in main_checks}
    rows = []
    for step, question, theirs, mine in UNSTATED:
        other = checks(read(f"no_{step}.json"))
        decide = [c for c in other if c["deciding"] == "yes"]
        failed = [f"{c['name']} {c['recount']} vs {c['T586']}" for c in decide if c["pass"] == "NO"]
        moved = sum(c["tolerance"] == "exact" and c["name"] + "@" + c["source"] in base
                    and c["recount"] != base[c["name"] + "@" + c["source"]]["recount"] for c in other)
        rows.append([step, question, theirs, mine, moved, len(failed), "; ".join(failed)])
    with (OUT / "unstated.csv").open("w", newline="") as h:
        w = csv.writer(h, lineterminator="\n")
        w.writerow(["step", "left open", "reviewed code", "first pass", "exact values changed if reverted",
                    "deciding checks failing if reverted", "which"])
        w.writerows(rows)
    decide = [c for c in main_checks if c["deciding"] == "yes"]
    bad = [c for c in main_checks if c["pass"] == "NO"]
    print(f"deciding {sum(c['pass'] == 'yes' for c in decide)}/{len(decide)} pass, "
          f"all {len(main_checks) - len(bad)}/{len(main_checks)} pass")
    for c in bad:
        print(c["deciding"], c["source"], c["name"], "T586", c["T586"], "recount", c["recount"], "tol", c["tolerance"])
    for row in rows:
        print(row[0], row[4], row[5], row[6])


main()
