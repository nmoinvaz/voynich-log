import csv, re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/t1375"
SRC = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"

# The reviewed code's convention; each key is one step the task row and report leave unstated.
CODE = dict(letters_only=True, closes_at_end=False, tilde_splits=False, fros=False, s1_min=3,
            s2_min=3, f3_last=False, braces="keep", comma_splits=True, reading=0, glyph="bench",
            rare=False, pooled=False)

TOGGLES = [
    ("word_filter", "letters_only", False,
     "only tokens of a-z are words; tokens with @ codes, ? or apostrophes are dropped before positions are set"),
    ("paragraph_bounds", "closes_at_end", True,
     "a paragraph opens at <%>, an @ locus or a new page; <$> does not close it"),
    ("tilde", "tilde_splits", True, "<~> is deleted and does not separate words"),
    ("fRos", "fros", True, "page fRos is left out"),
    ("second_word_line_length", "s1_min", 2, "a second word counts only if its first line has 3 or more words"),
    ("later_second_line_length", "s2_min", 2, "a second word of lines 2 on counts only if its line has 3 or more words"),
    ("position_3_on", "f3_last", True, "first-line words at position 3 on leave out the last word"),
    ("braces", "braces", "drop", "letters inside {...} are kept"),
    ("comma", "comma_splits", False, "a comma separates words"),
    ("alternate_reading", "reading", 1, "[a:b] takes the first reading"),
    ("one_off_scope", "pooled", True, "one-off is counted over the paragraph words of the same language"),
    ("glyph_length", "glyph", "char", "ch, sh, cth, ckh, cph, cfh count as one glyph each"),
]

GROUPS = ["S1", "MID", "S2", "F3"]
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")


def split_words(text, o):
    text = re.sub(r"\[([^:\]]*)(?::([^:\]]*)[^\]]*)?\]",
                  lambda m: m[2] if o["reading"] and m[2] is not None else m[1], text)
    text = text.replace("<->", ".")
    if o["tilde_splits"]:
        text = text.replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\{([^}]*)\}", r"\1" if o["braces"] == "keep" else "", text)
    text = text.replace(",", "." if o["comma_splits"] else "")
    tokens = [t for t in (t.strip() for t in text.split(".")) if t]
    if o["letters_only"]:
        word = r"(?:[a-z]|@\d+;)+" if o["rare"] else r"[a-z]+"
        tokens = [t for t in tokens if re.fullmatch(word, t)]
    return tokens


def paragraphs(lang, o):
    page_re = r"f\w+" if o["fros"] else r"f\d+[rv]\d?"
    langs, out, last, closed = {}, [], None, False
    for raw in SRC.read_text(encoding="utf-8").splitlines():
        head = re.match(rf"<({page_re})>\s.*\$L=([AB])", raw)
        if head:
            langs[head[1]] = head[2]
            continue
        m = re.match(rf"<({page_re})\.\w+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or langs.get(m[1]) != lang:
            continue
        ws = split_words(m[3], o)
        if not ws:
            continue
        if "<%>" in m[3] or m[2] == "@" or m[1] != last or closed or not out:
            out.append([])
        out[-1].append(ws)
        last = m[1]
        closed = o["closes_at_end"] and "<$>" in m[3]
    return out


def measure(o):
    units = list if o["glyph"] == "char" else UNIT.findall
    res = {}
    for lang in "AB":
        paras = paragraphs(lang, o)
        scope = paragraphs("A", o) + paragraphs("B", o) if o["pooled"] else paras
        seen = Counter(w for p in scope for ln in p for w in ln)
        groups = {g: [] for g in GROUPS}
        for para in paras:
            first = para[0]
            if len(first) >= o["s1_min"]:
                groups["S1"].append(first[1])
            groups["F3"] += first[2:] if o["f3_last"] else first[2:-1]
            for ln in para[1:]:
                groups["MID"] += ln[1:-1]
                if len(ln) >= o["s2_min"]:
                    groups["S2"].append(ln[1])
        groups = {g: [w for w in ws if "p" not in w and "f" not in w] for g, ws in groups.items()}
        target = Counter(len(units(w)) for w in groups["S1"])
        for g, ws in groups.items():
            total, once = Counter(), Counter()
            for w in ws:
                total[len(units(w))] += 1
                once[len(units(w))] += seen[w] == 1
            have = [n for n in target if total[n]]
            matched = sum(target[n] * once[n] / total[n] for n in have) / sum(target[n] for n in have)
            res[lang, g] = dict(words=len(ws), glyphs=sum(len(units(w)) for w in ws) / len(ws),
                                raw=100 * sum(once.values()) / len(ws), matched=100 * matched)
        res[lang, "gap"] = res[lang, "S1"]["matched"] - res[lang, "MID"]["matched"]
    return res


REPORT = "results/t201_205.md"
TABLE = {  # line, words, mean glyphs, raw, matched
    ("A", "S1"): (8, "187", "4.18", "17.1", "17.1"), ("A", "MID"): (9, "6583", "3.97", "13.6", "15.4"),
    ("A", "S2"): (10, "1264", "3.88", "13.4", "16.3"), ("A", "F3"): (11, "941", "4.05", "18.6", "19.7"),
    ("B", "S1"): (12, "421", "4.78", "17.6", "17.6"), ("B", "MID"): (13, "14112", "4.49", "8.5", "10.6"),
    ("B", "S2"): (14, "1943", "4.39", "8.6", "11.3"), ("B", "F3"): (15, "2698", "4.73", "14.1", "14.6"),
}
FINDING = "findings.csv:204"
SUMMARY = [("A", "S1", "17.1"), ("A", "MID", "15.4"), ("A", "gap", "1.7"), ("B", "S1", "17.6"),
           ("B", "MID", "10.6"), ("B", "gap", "7.0"), ("B", "F3", "14.6"), ("B", "S2", "11.3")]
NOTE = [("A", "S1", "19.1"), ("A", "MID", "15.8"), ("A", "gap", "3.3")]
FIELDS = ["words", "glyphs", "raw", "matched"]


def value(res, lang, group, field):
    return res[lang, group] if group == "gap" else res[lang, group][field]


def shown(x, printed):
    return f"{x:.{len(printed.split('.')[1]) if '.' in printed else 0}f}"


def checks(res, rare):
    rows = []

    def add(name, source, target, got, deciding):
        rows.append([name, source, target, got, "exact", deciding, "yes" if got == target else "no"])

    for (lang, g), (line, *targets) in TABLE.items():
        for field, t in zip(FIELDS, targets):
            add(f"{lang} {g} {field}", f"{REPORT}:{line}", t, shown(value(res, lang, g, field), t), "yes")
    for lang, g, t in SUMMARY:
        add(f"F203 {lang} {g}", FINDING, t, shown(value(res, lang, g, "matched"), t), "yes")
    for lang, g, t in NOTE:
        add(f"F203 note {lang} {g} rare words kept", FINDING, t, shown(value(rare, lang, g, "matched"), t), "no")
    under = [res[lang, "gap"] < 3 for lang in "AB"]
    call = "undecided" if sum(under) == 1 else "spillover" if all(under) else "no spillover"
    add("call", FINDING, "undecided", call, "yes")
    return rows


def write(name, header, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    res, rare = measure(CODE), measure(dict(CODE, rare=True))
    write("recount.csv", ["loader", "language", "group"] + FIELDS,
          [[name, lang, g] + [f"{r[lang, g][k]:.6g}" for k in FIELDS]
           for name, r in (("reviewed", res), ("rare_kept", rare)) for lang in "AB" for g in GROUPS])
    rows = checks(res, rare)
    write("checks.csv", ["name", "source", "T201", "recount", "tolerance", "deciding", "pass"], rows)
    effects = []
    for step, key, alt, note in TOGGLES:
        other = measure(dict(CODE, **{key: alt}))
        changed = checks(other, rare)
        bad = [r for r in changed if r[5] == "yes" and r[6] == "no"]
        effects.append([step, note, alt, len(bad), f"{other['A', 'gap']:.1f}", f"{other['B', 'gap']:.1f}",
                        changed[-1][3]])
    write("unstated.csv", ["step", "reviewed_convention", "alternative_value", "deciding_fails_if_changed",
                           "A_gap_if_changed", "B_gap_if_changed", "call_if_changed"], effects)
    deciding = [r for r in rows if r[5] == "yes"]
    print(f"deciding {sum(r[6] == 'yes' for r in deciding)}/{len(deciding)}")
    print(f"all {sum(r[6] == 'yes' for r in rows)}/{len(rows)}")


main()
