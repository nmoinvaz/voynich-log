"""Recount under the reviewed convention, compare with the logged values, vary one unstated step at a time."""
import csv, os, re
from pathlib import Path

SRC = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")
OUT = Path(__file__).resolve().parent.parent / "results" / "t1370"
CONVENTION = dict(braces="kept", units="glyph", drop_first_word=True, starts="reviewed", ros=False,
                  empty_lines="dropped", lexicon="same_language", swap_at="all", arbitrary="both")


def load(o):
    unit = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]" if o["units"] == "glyph" else r"[a-z]")
    page_id = r"f\w+" if o["ros"] else r"f\d+[rv]\d?"
    langs, lines = {}, []
    for raw in open(SRC, encoding="utf-8"):
        head = re.match(rf"<({page_id})>\s.*\$L=([AB])", raw)
        if head:
            langs[head[1]] = head[2]
            continue
        m = re.match(rf"<({page_id})\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or m[1] not in langs:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        mark = "<%>" in text
        start = mark or (o["starts"] == "reviewed" and m[2] == "@")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{[^}]*\}", "", text) if o["braces"] == "deleted" else re.sub(r"\{([^}]*)\}", r"\1", text)
        words = [tuple(unit.findall(w)) for w in text.replace(",", ".").split(".") if re.fullmatch("[a-z]+", w)]
        if words or o["empty_lines"] == "kept":
            lines.append((langs[m[1]], m[1], start, words))
    return lines


def paragraphs(lines, lang, o):
    out, last = [], None
    for g, page, start, words in lines:
        if g != lang:
            continue
        if o["starts"] == "mark_only":
            out.append((start, words))
            continue
        out.append((start or not out or page != last, words))
        last = page
    return out


def count(**change):
    o = {**CONVENTION, **change}
    lines, rows = load(o), {}
    for lang in "AB":
        paras = paragraphs(lines, lang, o)
        lex_from = paras if o["lexicon"] == "same_language" else paragraphs(lines, "A", o) + paragraphs(lines, "B", o)
        known = {w for first, ws in lex_from if not first for w in ws}
        skip = 1 if o["drop_first_word"] else 0
        firsts = [w for first, ws in paras if first for w in ws[skip:]]
        pf = [w for w in firsts if {"p", "f"} & set(w[1:])]
        tk = [w for w in firsts if {"t", "k"} & set(w[1:])]
        arbitrary = {"t": "k", "k": "t"} if o["arbitrary"] == "both" else {"t": "k"}
        for case, words, table in (("pf_to_tk", pf, {"p": "t", "f": "k"}), ("pf_to_kt", pf, {"p": "k", "f": "t"}),
                                   ("tk_swap", tk, arbitrary), ("tk_unchanged", tk, {})):
            lead = 0 if o["swap_at"] == "all" else 1
            hits = sum(w[:lead] + tuple(table.get(g, g) for g in w[lead:]) in known for w in words)
            rows[lang, case] = (len(words), hits, f"{100 * hits / len(words):.1f}")
    return rows


def calls(rows):
    out = {}
    for lang in "AB":
        share = {c: 100 * rows[lang, c][1] / rows[lang, c][0] for c in ("pf_to_tk", "pf_to_kt", "tk_swap")}
        best = max(share["pf_to_tk"], share["pf_to_kt"])
        out[lang] = "variant-like" if best >= 70 and best - share["tk_swap"] >= 15 else "not variant-like"
    return out


LOGGED = {("A", "pf_to_tk"): (201, "55.7", 68), ("A", "pf_to_kt"): (201, "54.7", 69),
          ("A", "tk_swap"): (338, "61.2", 70), ("A", "tk_unchanged"): (338, "62.1", 71),
          ("B", "pf_to_tk"): (590, "56.6", 72), ("B", "pf_to_kt"): (590, "57.8", 73),
          ("B", "tk_swap"): (1636, "73.2", 74), ("B", "tk_unchanged"): (1636, "77.6", 75)}
F194 = [("A", "pf_to_tk", "55.7"), ("A", "pf_to_kt", "54.7"), ("B", "pf_to_tk", "56.6"),
        ("B", "pf_to_kt", "57.8"), ("A", "tk_swap", "61.2"), ("B", "tk_swap", "73.2")]


def checks(judged, beside):
    out = []

    def add(name, source, target, own, other, deciding="yes"):
        out.append([name, source, target, own, "exact", deciding, "yes" if str(target) == str(own) else "no", other])

    for key, (n, share, line) in LOGGED.items():
        source = f"results/t184_192.md:{line}"
        add(f"{key[0]} {key[1]} words", source, n, judged[key][0], beside[key][0])
        add(f"{key[0]} {key[1]} share", source, share, judged[key][2], beside[key][2])
    for lang, case, share in F194:
        add(f"F194 {lang} {case} share", "findings.csv:195", share, judged[lang, case][2], beside[lang, case][2])
    own, other = calls(judged), calls(beside)
    for lang in "AB":
        add(f"{lang} call", "findings.csv:195", "not variant-like", own[lang], other[lang])
        below = all(float(judged[lang, c][2]) < float(judged[lang, "tk_unchanged"][2])
                    for c in ("pf_to_tk", "pf_to_kt"))
        kept = all(float(beside[lang, c][2]) < float(beside[lang, "tk_unchanged"][2])
                   for c in ("pf_to_tk", "pf_to_kt"))
        add(f"F194 {lang} p,f swaps below unchanged t,k", "findings.csv:195", "yes",
            "yes" if below else "no", "yes" if kept else "no", "no")
    return out


STEPS = [
    ("letters inside {...}", "braces", "deleted", "kept, as the committed loader does (blind: kept in the first run)"),
    ("units", "units", "letters", "ch sh cth ckh cph cfh are one glyph each, so bench gallows neither count nor swap"),
    ("first word of a first line", "drop_first_word", False, "left out of the first-line words"),
    ("paragraph start", "starts", "mark_only", "<%> or an @ locator or a page change (blind: <%> only)"),
    ("fRos pages", "ros", True, "left out: the page pattern takes f<number><r|v> only"),
    ("lines with no readable word", "empty_lines", "kept", "dropped before paragraphs are built"),
    ("known-word lexicon", "lexicon", "both", "types on non-first lines of the same language (blind: same)"),
    ("positions swapped", "swap_at", "not_initial", "every occurrence, the first glyph included (blind: same)"),
    ("arbitrary swap", "arbitrary", "t_to_k", "t to k and k to t at once (blind: same; the report says t to k)"),
]


def main():
    base, deleted = count(), count(braces="deleted")
    table = checks(base, deleted)
    with open(OUT / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "source", "T192", "recount", "tolerance", "deciding", "pass", "braces_deleted_loader"])
        w.writerows(table)
    with open(OUT / "rows.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["loader", "language", "case", "words", "known", "share_pct"])
        for loader, rows in (("braces_kept", base), ("braces_deleted", deleted)):
            w.writerows([loader, *key, *value] for key, value in rows.items())
    with open(OUT / "unstated.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "reviewed_convention", "alternative", "deciding_values_failing_under_alternative", "effect"])
        for step, key, value, text in STEPS:
            alt = count(**{key: value})
            failed = sum(r[5] == "yes" and r[6] == "no" for r in checks(alt, deleted))
            effect = "; ".join(f"{k[0]} {k[1]} {base[k][0]}/{base[k][2]} -> {alt[k][0]}/{alt[k][2]}"
                               for k in base if (base[k][0], base[k][2]) != (alt[k][0], alt[k][2]))
            if calls(alt) != calls(base):
                effect += "; call changes"
            w.writerow([step, text, f"{key}={value}", failed, effect or "none"])
    deciding = [r for r in table if r[5] == "yes"]
    print(f"deciding {sum(r[6] == 'yes' for r in deciding)}/{len(deciding)} pass; "
          f"all {sum(r[6] == 'yes' for r in table)}/{len(table)} pass")
    print("braces-deleted loader matches", sum(str(r[2]) == str(r[7]) for r in table), "of", len(table))
    print("calls", calls(base), calls(deleted))


if __name__ == "__main__":
    main()
