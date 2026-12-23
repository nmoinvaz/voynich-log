"""T113 recount under the reviewed code's convention, standard library only.
Usage: t1372_checks.py OUTDIR"""
import csv
import html
import math
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

DL = Path.home() / "Source/voynich-log/dl"
MARKS = ".;:?!\u00b7\u0387\u037e"
BASE = dict(braces="delete", glyphs="ligature", places=3, norm="symbol", tokens=60000, page=300,
            colon=True, accents=True, short_in_count=True, body="raw", dot_marks=True)


def voynich(lang, o):
    out, page_lang = [], {}
    for raw in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            page_lang[head[1]] = head[2]
            continue
        locus = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not locus or page_lang.get(locus[1]) != lang:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", locus[2]).replace("<->", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1" if o["braces"] == "keep" else "", text)
        words = [w for w in text.replace(",", ".").split(".") if re.fullmatch("[a-z]+", w)]
        if words:
            pattern = "cth|ckh|cph|cfh|ch|sh|[a-z]" if o["glyphs"] == "ligature" else "[a-z]"
            out.append([re.findall(pattern, w) for w in words])
    return out


def tokens(book, o):
    raw = (DL / book / f"{book}.xml").read_text(encoding="utf-8", errors="replace")
    raw = raw[raw.find("<body"):]
    skip = "note" if o["body"] == "raw" else "note|head|bibl|rdg"
    raw = re.sub(rf"<({skip})\b.*?</\1>", " ", raw, flags=re.S)
    text = unicodedata.normalize("NFC", html.unescape(re.sub(r"<[^>]+>", " ", raw)).lower())
    if not o["accents"]:
        text = "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))
    found = re.findall(r"[^\W\d_]+|[.;:?!,\u00b7\u0387\u037e]", text)
    return found[:o["tokens"]]


def prose(book, commas, o):
    marks = MARKS if o["colon"] else MARKS.replace(":", "")
    if not o["dot_marks"]:
        marks = re.sub("[\u00b7\u0387]", "", marks)
    units, cur, brk, count = [], [], False, 0
    for t in tokens(book, o):
        if t in MARKS or t == ",":
            brk = brk or t in marks or (commas and t == ",")
            continue
        if cur and (brk or (o["page"] and count % o["page"] == 0)):
            units.append(cur)
            cur = []
        cur.append(t)
        count += 1
        brk = False
    units.append(cur)
    return units


def entropy(counts):
    total = sum(counts)
    return -sum(c / total * math.log2(c / total) for c in counts)


def info(units, end, o):
    pairs = Counter()
    for u in units:
        if len(u) < 3:
            continue
        for i, w in enumerate(u):
            if o["places"] == 3:
                place = "first" if i == 0 else "last" if i == len(u) - 1 else "mid"
            else:
                place = i == (0 if end == 0 else len(u) - 1)
            pairs[place, w[end]] += 1
    place, symbol = Counter(), Counter()
    for (p, s), c in pairs.items():
        place[p] += c
        symbol[s] += c
    hp, hs = entropy(place.values()), entropy(symbol.values())
    return (hp + hs - entropy(pairs.values())) / (hs if o["norm"] == "symbol" else hp)


def table(**change):
    o = BASE | change
    sets = {f"Voynich {x} lines": voynich(x, o) for x in "AB"}
    for book in ("herodotus", "dioscorides"):
        sets[f"{book} sentences"] = prose(book, False, o)
        sets[f"{book} clauses"] = prose(book, True, o)
    out = {}
    for name, units in sets.items():
        long = sum(len(u) >= 3 for u in units)
        n = len(units) if name.startswith("Voynich") and o["short_in_count"] else long
        out[name] = (n, info(units, 0, o), info(units, -1, o))
    return out


def call(first, last, a_first, a_last):
    if first >= a_first / 2 and last >= a_last / 2:
        return "like"
    if first < a_first / 4 and last < a_last / 4:
        return "unlike"
    return "neither"


LOGGED = {"Voynich A lines": (1557, "2.5", "2.1"), "Voynich B lines": (2467, "3.9", "2.6"),
          "herodotus sentences": (2985, "0.5", "0.9"), "herodotus clauses": (6334, "1.2", "2.0"),
          "dioscorides sentences": (3202, "0.5", "1.8"), "dioscorides clauses": (6381, "1.2", "3.0")}


def pct(x):
    return f"{100 * x:.1f}"


def checks(got, committed):
    yield ["name", "T113", "recount", "recount_unrounded", "committed_loader", "tolerance", "deciding", "pass"]

    def row(name, logged, mine, full="", other="", tol="exact", deciding="yes"):
        return [name, logged, mine, full, other, tol, deciding, "yes" if str(logged) == str(mine) else "no"]

    for name, (units, first, last) in LOGGED.items():
        g, c = got[name], committed[name]
        yield row(f"{name} units", units, g[0], other=c[0])
        for label, logged, i in (("first info %", first, 1), ("last info %", last, 2)):
            yield row(f"{name} {label}", logged, pct(g[i]), f"{100 * g[i]:.4f}", pct(c[i]), "last digit")

    def both(f):
        return f(got), f(committed)

    prose_rows = [n for n in LOGGED if not n.startswith("Voynich")]

    def span(rows, i):
        return lambda t: f"{pct(min(t[n][i] for n in rows))}-{pct(max(t[n][i] for n in rows))}"

    clauses = ["herodotus clauses", "dioscorides clauses"]
    voyn = ["Voynich A lines", "Voynich B lines"]
    for name, logged, f in (("F110 clause last info range %", "2.0-3.0", span(clauses, 2)),
                            ("F110 Voynich last info range %", "2.1-2.6", span(voyn, 2)),
                            ("F110 clause first info %", "1.2-1.2", span(clauses, 1)),
                            ("F110 Voynich first info range %", "2.5-3.9", span(voyn, 1))):
        m, c = both(f)
        yield row(name, logged, m, other=c, tol="last digit")

    def calls(t):
        a = t["Voynich A lines"]
        return " ".join(call(t[n][1], t[n][2], a[1], a[2]) for n in prose_rows)

    m, c = both(calls)
    yield row("call per prose row (unrounded)", "neither neither neither neither", m, other=c, tol="same")

    def miss(t):
        return f"{100 * (t['Voynich A lines'][1] / 2 - max(t[n][1] for n in clauses)):.2f}"

    m, c = both(miss)
    yield row("F110 caveat: first info short of half A (points)", "0.05", m, other=c,
              tol="last digit", deciding="no")


STEPS = [("braces", "keep", "Letters inside {...}: deleted by the loader as logged, kept by the committed one"),
         ("glyphs", "eva", "Symbol: cth ckh cph cfh ch sh are one symbol each, else one EVA letter"),
         ("places", 2, "Place has three values (first, middle, last) rather than edge or not"),
         ("norm", "place", "Information is divided by symbol entropy rather than place entropy"),
         ("tokens", None, "Prose is cut to the first 60000 tokens, punctuation included"),
         ("page", 0, "Prose is paged every 300 words and a page end also ends a unit"),
         ("colon", False, "The colon counts as a sentence mark"),
         ("dot_marks", False, "The raised dot counts as a sentence mark"),
         ("accents", False, "Greek accents and breathings are kept in the symbol"),
         ("body", "clean", "Only notes are removed from the TEI body; headings stay"),
         ("short_in_count", False, "Voynich unit counts include lines of 1 or 2 words; prose counts do not")]


def main(outdir):
    got, committed = table(), table(braces="keep")
    with open(outdir / "checks.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(checks(got, committed))
    with open(outdir / "unstated.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "reviewed_convention", "alternative", "values_changed", "effect"])
        for key, alt, text in STEPS:
            other = table(**{key: alt})
            changed = []
            for name in got:
                a, b = got[name], other[name]
                for label, i in (("units", 0), ("first", 1), ("last", 2)):
                    x, y = (a[i], b[i]) if i == 0 else (pct(a[i]), pct(b[i]))
                    if x != y:
                        changed.append(f"{name} {label} {x}->{y}")
            w.writerow([key, text, "off" if alt in (None, 0, False) else alt, len(changed), "; ".join(changed)])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
