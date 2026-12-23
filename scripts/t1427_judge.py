"""Second pass of the T086 recount: the reviewed code's choices for the unstated steps.
Usage: t1427_judge.py OUTDIR"""
import csv
import hashlib
import re
import sys
from pathlib import Path

SOURCE = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
SHA256 = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
PTKF = ("p", "t", "k", "f")
BENCHED = PTKF + ("cph", "cth", "ckh", "cfh")

# step, blind choice, reviewed code's choice, description
STEPS = [
    ("pages", "any", "numbered", "which page names are read", "every page with $L", "only f<number><r|v> pages"),
    ("locus", "any", "listed", "locus indicator before P", "any", "one of @+*=~& or none"),
    ("mark", "anywhere", "at_start", "where <%> marks a paragraph", "anywhere on the line", "at the line's start"),
    ("braces", "keep", "delete", "letters inside {...}", "kept", "deleted"),
    ("tilde", "split", "join", "the <~> drawing break", "splits words", "removed, joining words"),
    ("apostrophe", "remove", "leave", "the apostrophe", "removed", "left, so the word is dropped"),
    ("filter", "all", "az", "words with ? or @nnn;", "kept", "only all-lowercase words kept"),
]
BLIND = {s[0]: s[1] for s in STEPS}
CODE = {s[0]: s[2] for s in STEPS}


def words(body, how):
    if how.get("rare"):
        body = re.sub(r"@(\d+);", lambda m: chr(0xE000 + int(m[1])), body)
    text = re.sub(r"<![^>]*>", "", body)
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    text = text.replace("<->", ".")
    if how["tilde"] == "split":
        text = text.replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\{[^}]*\}", "", text) if how["braces"] == "delete" else re.sub(r"[{}]", "", text)
    if how["apostrophe"] == "remove":
        text = text.replace("'", "")
    found = [w for w in re.split(r"[.,]", text.strip()) if w]
    if how["filter"] == "az":
        found = [w for w in found if re.fullmatch(r"[a-z\ue000-\uf8ff]+", w)]
    return found


def parse(rows, how):
    """Yields (language, place, word, file line number)."""
    page = r"f\d+[rv]\d?" if how["pages"] == "numbered" else r"f[^.>]+"
    mark = r"[@+*=~&]?" if how["locus"] == "listed" else r"."
    header = re.compile(rf"^<({page})>\s.*\$L=([AB])")
    locus = re.compile(rf"^<({page})\.\d+,{mark}P\w?>\s*(.*)")
    lang = {}
    for number, row in enumerate(rows, 1):
        found = header.match(row)
        if found:
            lang[found[1]] = found[2]
            continue
        line = locus.match(row)
        if not line or line[1] not in lang:
            continue
        body = line[2]
        start = body.lstrip().startswith("<%>") if how["mark"] == "at_start" else "<%>" in body
        for i, word in enumerate(words(body, how)):
            yield lang[line[1]], "mid" if i else "paragraph" if start else "line", word, number


def tally(rows, how, gallows):
    out = {(lang, place): [0, 0] for lang in "AB" for place in ("paragraph", "line", "mid")}
    for lang, place, word, _ in parse(rows, how):
        out[lang, place][0] += word.startswith(gallows)
        out[lang, place][1] += 1
    return out


def pct(cell):
    return format(cell[0] / cell[1], ".0%")


def span(cells):
    low, high = sorted(int(pct(c)[:-1]) for c in cells)
    return f"{low}-{high}%"


def show(t):
    return "; ".join(f"{lang} {place} {pct(c)} of {c[1]}" for (lang, place), c in t.items())


def write(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)


def main():
    outdir = Path(sys.argv[1])
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SHA256:
        sys.exit("ZL3b file differs from the planned one")
    rows = SOURCE.read_text(encoding="utf-8").splitlines()
    judged = tally(rows, CODE, PTKF)
    benched = tally(rows, CODE, BENCHED)

    variants = []
    for name, how, gallows in [
        ("judged: code's unstated steps, p t k f", CODE, PTKF),
        ("committed loader: code's steps, benched gallows too", CODE, BENCHED),
        ("braces kept, p t k f", CODE | {"braces": "keep"}, PTKF),
        ("braces kept, benched gallows too", CODE | {"braces": "keep"}, BENCHED),
        ("rare glyphs kept, p t k f", CODE | {"rare": True}, PTKF),
        ("rare glyphs kept, benched gallows too", CODE | {"rare": True}, BENCHED),
    ]:
        for (lang, place), c in tally(rows, how, gallows).items():
            variants.append([name, lang, place, c[0], c[1], f"{c[0] / c[1]:.6f}", pct(c)])
    write(outdir / "variants.csv", ["reading", "language", "place", "gallows", "words", "share", "percent"], variants)

    unstated = []
    for key, blind, code, step, blind_text, code_text in STEPS:
        other = tally(rows, CODE | {key: blind}, PTKF)
        changed = [f"{l} {p} {other[l, p][0]}/{other[l, p][1]} to {c[0]}/{c[1]}"
                   for (l, p), c in judged.items() if other[l, p] != c]
        unstated.append([step, blind_text, code_text, "; ".join(changed) or "none"])
    unstated.append(["all of the above together (blind to judged)", "blind pass", "reviewed code",
                     f"{show(tally(rows, BLIND, PTKF))} becomes {show(judged)}"])
    write(outdir / "unstated.csv", ["step", "blind", "reviewed_code", "effect"], unstated)

    rare = tally(rows, CODE | {"rare": True}, BENCHED)
    checks = []

    def check(name, logged, got, benched_got, tolerance, ok, deciding, where):
        checks.append([name, logged, got, tolerance, "yes" if ok else "no", deciding, benched_got, where])

    for lang, place, count, share in [("A", "paragraph", 234, "82%"), ("B", "paragraph", 467, "87%"),
                                      ("A", "line", 1323, "8%"), ("B", "line", 2000, "10%"),
                                      ("A", "mid", None, "14%"), ("B", "mid", None, "6%")]:
        where = f"results/t086_087.md:{3 if lang == 'A' else 4}"
        cell = judged[lang, place]
        if count:
            check(f"{lang} {place} words", count, cell[1], benched[lang, place][1], "exact", cell[1] == count, "yes", where)
        check(f"{lang} {place} gallows share", share, pct(cell), pct(benched[lang, place]), "whole percent",
              pct(cell) == share, "yes", where)
    for place, logged in [("line", "8-10%"), ("mid", "6-14%")]:
        got, other = (span(t[lang, place] for lang in "AB") for t in (judged, benched))
        check(f"F084 {place} range", logged, got, other, "whole percent", got == logged, "yes", "findings.csv:85")

    def rate(t, lang, place):
        return t[lang, place][0] / t[lang, place][1]

    for lang in "AB":
        for place in ("line", "mid"):
            ok = rate(judged, lang, "paragraph") > rate(judged, lang, place)
            check(f"{lang} paragraph share above {place} share", "true", str(ok).lower(),
                  str(rate(benched, lang, "paragraph") > rate(benched, lang, place)).lower(),
                  "exact", ok, "yes", "findings.csv:85")
    ok = rate(judged, "A", "line") < rate(judged, "A", "mid")
    check("A other line starts below mid-line", "true", str(ok).lower(),
          str(rate(benched, "A", "line") < rate(benched, "A", "mid")).lower(), "exact", ok, "yes", "findings.csv:85")
    for lang, logged in [("A", "83%"), ("B", "87%")]:
        cell = tally(rows, CODE | {"rare": True}, PTKF)[lang, "paragraph"]
        check(f"{lang} paragraph share, rare glyphs kept (T785)", logged, pct(cell), pct(rare[lang, "paragraph"]),
              "whole percent", pct(cell) == logged, "no", "findings.csv:85")
    write(outdir / "checks.csv", ["name", "T086", "recount", "tolerance", "pass", "deciding",
                                  "recount_with_benched", "where"], checks)

    cases = [[f"ZL3b-n.txt:{number}", lang, place, word]
             for lang, place, word, number in parse(rows, CODE)
             if (lang, place) in (("A", "mid"), ("B", "line")) and word.startswith(BENCHED) and not word.startswith(PTKF)]
    write(outdir / "cases.csv", ["where", "language", "place", "word"], cases)


if __name__ == "__main__":
    main()
