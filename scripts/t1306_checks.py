"""Compare every number in T726's report and F821 with the recount."""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT = "results/t726/t726.md"
LINES = (ROOT / REPORT).read_text(encoding="utf-8").splitlines()
UNITS = {"Consecutive same-type labels (primary)": ("label", True),
         "Paragraph openers, pages with label pairs (reference)": ("opener_label_pages", True),
         "Paragraph openers, all pages": ("opener_all", True),
         "Post-stem words, T721 (reference)": ("stem", False),
         "Label under nearest paragraph line above (beside)": ("under", True),
         "Strata of page and type": ("page_type", False),
         "Same type, other loci skipped": ("skip", False),
         "Any two adjacent labels": ("any", False)}
TABLE = {"Labels": ("label", True), "Openers, label pages": ("opener_label_pages", True),
         "Post-stem": ("stem", False), "Label under paragraph line": ("under", False)}


def digits(s):
    return len(s.split(".")[1]) if "." in s else 0


class Checks:
    def __init__(self, data):
        self.data = data
        self.rows = []

    def add(self, name, line, t726, recount, tol, deciding, src=REPORT):
        if recount is None:
            ok = ""
        elif isinstance(t726, str) and re.fullmatch(r"\d+(\.\d+)?", t726):
            d = digits(t726)
            if tol is None:
                ok = f"{recount:.{d}f}" == t726
                recount, tol = f"{recount:.{d}f}", "exact"
            else:
                tol = tol + (0.5 * 10 ** -d if d else 0)
                ok = abs(float(t726) - recount) <= tol + 1e-12
                recount, tol = f"{recount:.{d + 1}f}", f"{tol:.{max(d, 2) + 1}f}"
        else:
            ok = str(recount) == str(t726)
            tol = "exact"
        if ok == "":
            recount, tol = "not counted", ""
        self.rows.append([name, t726, recount, tol, "yes" if deciding else "no", ok, f"{src}:{line}"])

    def p(self, name, line, t726, p, deciding):
        self.add(name, line, t726, p, None if p is None else 3 * (p * (1 - p) / 10000) ** 0.5, deciding)


def rows_after(start):
    for i in range(start, len(LINES)):
        if LINES[i].startswith("## "):
            return
        if LINES[i].startswith("|"):
            yield i + 1, [c.strip() for c in LINES[i].strip("|").split("|")]


def share(k, n, of):
    r = (k + 0.5) / (n + 1)
    return of * k / n, 3 * (of * r * (1 - r)) ** 0.5


def build(data):
    c = Checks(data)
    reading, section = None, None
    for no, text in enumerate(LINES, 1):
        cells = [x.strip() for x in text.strip("|").split("|")] if text.startswith("|") else []
        head = re.match(r"##+ (?:(ZL3b|IT2a): )?(.*)", text)
        if head:
            reading, section = head[1] or reading, head[2]
        if section and section.startswith("Units") and cells and cells[0] in data:
            u = data[cells[0]]["units"]
            for key, val in zip(("loci", "label_loci", "label_pages", "unreadable", "pairs", "pages",
                                 "opener_pairs", "under", "under_pages"), cells[1:]):
                c.add(f"{cells[0]} units {key}", no, val, u[key], None, True)
        m = re.match(r"(ZL3b|IT2a) pairs by type: (.*)\. Label loci by type: (.*)\. Markers: (\{.*\})\.", text)
        if m:
            r, u = m[1], data[m[1]]["units"]
            for kind, n, pages in re.findall(r"(L.) (\d+) \((\d+) pages\)", m[2]):
                c.add(f"{r} pairs of type {kind}", no, n, u["pairs_type"].get(kind, 0), None, False)
                c.add(f"{r} pages with pairs of type {kind}", no, pages, u["pages_type"].get(kind, 0), None, False)
            for kind, n in re.findall(r"(L.) (\d+)", m[3]):
                c.add(f"{r} label loci of type {kind}", no, n, u["loci_type"].get(kind, 0), None, False)
            for mark, n in re.findall(r"'(.)': (\d+)", m[4]):
                c.add(f"{r} label loci with marker {mark}", no, n, u["markers"].get(mark, 0), None, False)
        if section == "Power gate (exchanged data only)" and cells and cells[0] in data:
            r, g = cells[0], data[cells[0]]["gate"]
            for key, val, rec in (("pairs", cells[1], g["pairs"]), ("pages", cells[2], g["pages"]),
                                  ("exact E", cells[3], g["E"]), ("planted total", cells[6], g["target"])):
                c.add(f"{r} gate {key}", no, val, rec, None, True)
            c.add(f"{r} gate null sd", no, cells[4], g["sd"], 3 * g["sd_se"], True)
            c.add(f"{r} gate cut", no, cells[5], g["cut"], 3 * g["cut_se"], True)
            for key, val, k in (("completed", cells[7], g["done"]), ("detected", cells[8], g["detected"]),
                                ("false", cells[9], g["false"])):
                rec, tol = share(k, g["trials"], 20)
                c.add(f"{r} gate {key} of 20", no, val, rec, tol, True)
            rec = "testable" if 20 * g["detected"] / g["trials"] >= 16 else "untestable"
            c.add(f"{r} gate verdict", no, cells[10], rec, None, True)
        if reading and cells and cells[0] in UNITS and len(cells) == 8:
            name, deciding = UNITS[cells[0]]
            s = data[reading]["score"].get(name)
            tag = f"{reading} {name}"
            if s is None:
                for key, val in zip(("pairs", "pages", "O", "E", "O/E", "lo", "hi", "p"),
                                    cells[1:6] + cells[6].split(" to ") + [cells[7]]):
                    c.add(f"{tag} {key}", no, val, None, None, deciding)
                continue
            for key, val, rec in zip(("pairs", "pages", "O", "E", "O/E"), cells[1:6],
                                     (s["pairs"], s["strata"], s["O"], s["E"], s["OE"])):
                c.add(f"{tag} {key}", no, val, rec, None, deciding)
            lo, hi = cells[6].split(" to ")
            c.add(f"{tag} interval low", no, lo, s["lo"], 3 * s["lo_se"], deciding)
            c.add(f"{tag} interval high", no, hi, s["hi"], 3 * s["hi_se"], deciding)
            c.p(f"{tag} p", no, cells[7], s["p"], deciding)
        if section == "O/E per pair (descriptive)" and cells and cells[0] in TABLE:
            name, deciding = TABLE[cells[0]]
            t = data[reading]["table"].get(name)
            for pair, val in zip(("y>o", "y>d", "o>q", "d>q", "s>q", "q>ch", "q>sh"), cells[1:]):
                m = re.match(r"(\d+)/([\d.]+)(?: = ([\d.]+))?", val)
                o, e = t["pair"][pair] if t else (None, None)
                for key, v, rec in (("O", m[1], o), ("E", m[2], e), ("O/E", m[3], o / e if t and e else None)):
                    if v is not None:
                        c.add(f"{reading} {name} {pair} {key}", no, v, rec, None, deciding)
        if section == "same-glyph pairs" and cells and len(cells) == 8 and cells[0] not in ("Class", "---"):
            g = cells[0]
            here = data[reading]["table"]
            lo, le = here["label"]["same"][g]
            oo, oe = here["opener_label_pages"]["same"][g]
            ao, ae = here["opener_all"]["same"][g]
            for key, val, rec in (("label O", cells[1], lo), ("label E", cells[2], le),
                                  ("label O/E", cells[3], lo / le if le else None),
                                  ("opener O", cells[4], oo), ("opener E", cells[5], oe),
                                  ("opener O/E", cells[6], oo / oe if oe else None),
                                  ("all-page opener O/E", cells[7], ao / ae if ae else None)):
                if val != "-":
                    c.add(f"{reading} same {g} {key}", no, val, rec, None, True)
        if section == "exploratory, chains and types" and cells and re.fullmatch("L.", cells[0]):
            s = data[reading]["type"][cells[0]]
            tag = f"{reading} type {cells[0]}"
            for key, val, rec in zip(("pairs", "pages", "O", "E", "O/E"), cells[1:6],
                                     (s["pairs"], s["strata"], s["O"], s["E"], s["OE"])):
                c.add(f"{tag} {key}", no, val, rec, None, False)
            lo, hi = cells[6].split(" to ")
            c.add(f"{tag} interval low", no, lo, s["lo"], 3 * s["lo_se"], False)
            c.add(f"{tag} interval high", no, hi, s["hi"], 3 * s["hi_se"], False)
            c.p(f"{tag} p", no, cells[7], s["p"], False)
        m = re.search(r"total (\d+) against mean ([\d.]+), p ([\d.]+)\.$", text)
        if m and text.startswith("Label classes"):
            s = data[reading]["chain"]
            c.add(f"{reading} chain total", no, m[1], s["O"], None, False)
            c.add(f"{reading} chain mean", no, m[2], s["mean"], 3 * s["sd"] / 100, False)
            c.p(f"{reading} chain p", no, m[3], s["p"], False)
        m = re.match(r"(ZL3b|IT2a) calibration .* fired in (\d+) of 200 .* mean O/E ([\d.]+) ", text)
        if m:
            s = data[m[1]]["calibration"]
            rec, tol = share(s["fires"], s["sets"], 200)
            c.add(f"{m[1]} calibration fires", no, m[2], rec, tol, False)
            c.add(f"{m[1]} calibration mean O/E", no, m[3], s["OE"], 3 * s["OE_sd"] / 200 ** 0.5, False)
        m = re.match(r"(ZL3b|IT2a) verdict|## (ZL3b|IT2a): observed \(verdict", text)
        if m:
            r = m[1] or m[2]
            s, ref = data[r]["score"]["label"], data[r]["score"]["opener_label_pages"]
            gate = data[r]["gate"]
            if ref["pairs"] < 100 or ref["E"] < 10:
                ref = data[r]["score"]["opener_all"]
            if 20 * gate["detected"] / gate["trials"] < 16:
                word = "untestable"
            elif s["O"] > s["E"] and s["p"] < 0.05:
                word = "labels carry it"
            elif s["p"] >= 0.05 and s["hi"] < ref["OE"]:
                word = "labels do not"
            else:
                word = "mixed"
            c.add(f"{r} verdict", no, re.search(r"\*\*(.*?)\*\*", text)[1], word, None, True)
    zl, it = data["ZL3b"], data["IT2a"]
    under, label = zl["score"]["under"], zl["score"]["label"]
    f = next(i for i, x in enumerate((ROOT / "findings.csv").read_text(encoding="utf-8").splitlines(), 1)
             if x.startswith("F821,"))
    for name, val, rec, tol in (
            ("pairs", "643", label["pairs"], None), ("pages", "46", zl["units"]["pages"], None),
            ("total", "39", label["O"], None), ("expected", "31.7", label["E"], None),
            ("O/E", "1.23", label["OE"], None), ("interval low", "1.05", label["lo"], 3 * label["lo_se"]),
            ("interval high", "1.38", label["hi"], 3 * label["hi_se"]),
            ("p", ".024", label["p"], 3 * (label["p"] * (1 - label["p"]) / 10000) ** 0.5),
            ("IT2a O/E", "1.18", it["score"]["label"]["OE"], None),
            ("IT2a p", ".0498", it["score"]["label"]["p"],
             3 * (it["score"]["label"]["p"] * (1 - it["score"]["label"]["p"]) / 10000) ** 0.5),
            ("under-line O/E", ".89", under["OE"], None),
            ("opener O/E", "1.61", zl["score"]["opener_label_pages"]["OE"], None),
            ("opener low", "1.42", zl["score"]["opener_label_pages"]["lo"], 3 * zl["score"]["opener_label_pages"]["lo_se"]),
            ("opener high", "1.83", zl["score"]["opener_label_pages"]["hi"], 3 * zl["score"]["opener_label_pages"]["hi_se"])):
        c.add(f"F821 {name}", f, "0" + val if val.startswith(".") else val, rec, tol, True, "findings.csv")
    fires = [data[r]["calibration"]["fires"] for r in ("ZL3b", "IT2a")]
    for r, val, k in zip(("ZL3b", "IT2a"), ("15", "19"), fires):
        rec, tol = share(k, 200, 200)
        c.add(f"F821 {r} calibration fires", f, val, rec, tol, False, "findings.csv")
    for r, val in (("ZL3b", "0.40"), ("IT2a", "0.31")):
        p = data[r]["chain"]["p"]
        c.add(f"F821 {r} chain p", f, val, p, 3 * (p * (1 - p) / 10000) ** 0.5, False, "findings.csv")
    for word, pick, val in (("lowest", min, "1.09"), ("highest", max, "1.40")):
        rec = pick(data[r]["type"][k]["OE"] for r in data for k in ("L0", "Lf", "Ln", "Ls", "Lt", "Lz"))
        c.add(f"F821 by type {word} O/E", f, val, rec, None, False, "findings.csv")
    c.add("F821 share of labels opening with o, percent", f, "85", 100 * zl["units"]["o_share"], 2.5, False, "findings.csv")
    stem = zl["score"].get("stem")
    c.add("F821 post-stem total", f, "49", stem and stem["O"], None, False, "findings.csv")
    c.add("F821 post-stem expected", f, "31.36", stem and stem["E"], None, False, "findings.csv")
    c.add("F821 post-stem O/E", f, "1.56", stem and stem["OE"], None, False, "findings.csv")
    if stem:
        for val, rec, name in (("49", stem["O"], "total"), ("31.3649", stem["E"], "expected"), ("452", stem["pairs"], "pairs")):
            c.add(f"reproduction line, ZL3b post-stem {name}", 5, val, rec, None, False)
    for r in ("ZL3b", "IT2a"):
        rec, tol = share(data[r]["gate"]["detected"], data[r]["gate"]["trials"], 20)
        c.add(f"F821 {r} gate detected of 20", f, "20", rec, tol, True, "findings.csv")
        rec, tol = share(data[r]["gate"]["false"], data[r]["gate"]["trials"], 20)
        c.add(f"F821 {r} gate false of 20", f, "0", rec, tol, True, "findings.csv")
    line = next(i for i, x in enumerate(LINES, 1) if x.startswith("- The seven pairs are mostly out of reach"))
    c.add("share of labels opening with o, percent (ZL3b)", line, "85", 100 * zl["units"]["o_share"], 2.5, False)
    table = zl["table"]["label"]["pair"]
    ending = [n for n in table if n.split(">")[1] in ("q", "ch", "sh")]
    c.add("pairs ending in q, ch or sh", line, "4", len(ending), None, False)
    c.add("their expected total", line, "2", sum(table[n][1] for n in ending), 0, False)
    return c.rows


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text())
    rows = build(data)
    with open(sys.argv[2], "w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["name", "T726", "recount", "tolerance", "deciding", "pass", "source"])
        w.writerows(rows)
    for flag in ("yes", "no"):
        part = [r for r in rows if r[4] == flag]
        print(flag, "rows", len(part), "pass", sum(r[5] is True for r in part),
              "fail", sum(r[5] is False for r in part), "not counted", sum(r[5] == "" for r in part))
    for r in rows:
        if r[5] is False:
            print(r)
