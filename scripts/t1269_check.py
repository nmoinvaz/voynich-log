"""T1269: judge T409's numbers under its code's conventions. Usage: t1269_check.py DL_DIR OUT_DIR"""

import collections
import csv
import pathlib
import random
import re
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import t1269_count as base  # noqa: E402

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
MD, LEDGER = "results/t409/t409.md", "findings.csv:434"

# step name: (what t409.md leaves unstated, the code's convention, the plan's reading)
STEPS = {
    "min_two_glyphs": ("word length", "words of one glyph are dropped, in labels and text", "any length counts"),
    "letters_only": ("apostrophes and capitals", "a word with one is dropped", "apostrophe removed, word kept"),
    "drop_at_codes": ("@nnn; codes", "a word with one is dropped", "kept, never a closer"),
    "tilde_joins": ("<~>", "joins the words on either side", "breaks words"),
    "no_fros_header": ("fRos page header", "anomaly_map.py:16 gives fRos no $I or $L", "$I=C, $L=B"),
    "no_lang_pool": ("small type and no $L", "text of pages without $L", "all text"),
    "position_marks": ("locus position marks / and !", "loci with either mark are skipped", "counted"),
    "twenty_draws": ("per-closer and first-glyph matched shares", "20 draws per label word", "the 2000 draws"),
}
AGREE = [
    ("comma", "breaks words"),
    ("<->", "breaks words"),
    ("words with ?", "dropped"),
    ("[a:b]", "first reading"),
    ("braces", "removed"),
    ("matched sampling", "with replacement, one word per label word"),
    ("interval ends", "sorted draws 10 and 1989"),
]


def words(body, on):
    body = body.replace("<~>", "" if "tilde_joins" in on else ".").replace("<->", ".")
    body = re.sub(r"<[^>]*>", "", body)
    body = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", body)
    body = re.sub(r"@\d+;", "@", body)
    body = re.sub(r"[{}]", "", body)
    for word in re.split(r"[.,]", body):
        if "letters_only" not in on:
            word = word.replace("'", "")
        elif not re.fullmatch(r"[a-z@]+", word):
            continue
        if not word or "?" in word or ("drop_at_codes" in on and "@" in word):
            continue
        if "min_two_glyphs" in on and len(GLYPH.findall(word)) < 2:
            continue
        yield word


def read(path, on):
    labels, text, page, name, fros = [], [], {}, None, 0
    for line in path.read_text(encoding="utf-8").splitlines():
        locus = re.match(r"<([^>.,]+)\.\d+,(.)(\w)\w[^>]*>\s+(.*)$", line)
        if not locus:
            head = re.match(r"<([^>.,]+)>\s*(.*)$", line)
            if head:
                name = head[1]
                page = dict(re.findall(r"\$(\w)=(\w+)", head[2]))
                if name == "fRos" and "no_fros_header" in on:
                    page = {}
            continue
        _, mark, kind, body = locus.groups()
        if "position_marks" in on and mark not in "@+=*&~":
            continue
        for word in words(body, on):
            (labels if kind == "L" else text).append((word, page.get("I"), page.get("L")))
            fros += kind == "L" and name == "fRos"
    return labels, text, fros


def pools(labels, text, on):
    by_type, by_lang = collections.defaultdict(list), collections.defaultdict(list)
    for word, kind, lang in text:
        by_type[kind].append(word)
        by_lang[lang].append(word)
    every = [word for word, _, _ in text]
    need, pool = collections.Counter(), {}
    for _, kind, lang in labels:
        key = f"{kind} {lang}"
        if len(by_type.get(kind, [])) >= base.MIN_POOL:
            source = by_type[kind]
        elif lang is None and "no_lang_pool" not in on:
            source = every
        else:
            source = by_lang.get(lang) or every
        need[key] += 1
        pool[key] = source
    return [(key, pool[key], need[key]) for key in sorted(need)]


def recount(path, on):
    """Every compared value as name -> (value, standard error or None)."""
    labels, text, fros = read(path, on)
    total = len(labels)
    have = collections.Counter(c for word, _, _ in labels for c in base.cells(word))
    out = {"label words": (total, None), "fRos label words": (fros, None)}
    for cell in base.NAMES:
        out["label " + cell] = (have[cell] / total, None)
    shares = base.draw(pools(labels, text, on), random.Random(1269))
    for cell in base.NAMES:
        values = shares[cell]
        if cell != "closer" and "twenty_draws" in on:
            batches = [statistics.fmean(values[i:i + 20]) for i in range(0, len(values), 20)]
            se = statistics.stdev(batches)
        else:
            se = statistics.stdev(values) / len(values) ** 0.5
        out["matched " + cell] = (statistics.fmean(values), se)
    boot = random.Random(409)
    ends = [base.bounds(boot.choices(shares["closer"], k=base.DRAWS)) for _ in range(base.BOOTS)]
    low, high = base.bounds(shares["closer"])
    out["interval low"] = (low, statistics.stdev(e[0] for e in ends))
    out["interval high"] = (high, statistics.stdev(e[1] for e in ends))
    share = out["label closer"][0]
    out["answer"] = ("less" if share < low else "more" if share > high else "as text", None)
    top = collections.Counter(base.first(word) for word, _, _ in labels).most_common(6)
    out["first glyph order"] = (" ".join(g for g, _ in top), None)
    for end, sign in (("y", 1), ("m", 1), ("n", -1)):
        gap = out[f"label end {end}"][0] - out[f"matched end {end}"][0]
        out[f"direction end {end}"] = ("higher" if gap > 0 else "lower", None)
    return out


def exact(path, on):
    """Label closers and the exact chance that matched text has that many or fewer."""
    labels, text, _ = read(path, on)
    dist = [1.0]
    for _, source, n in pools(labels, text, on):
        p = sum(base.closer(w) != "other" for w in source) / len(source)
        for _ in range(n):
            dist = [a * (1 - p) + b * p for a, b in zip(dist + [0.0], [0.0] + dist)]
    seen = sum(base.closer(word) != "other" for word, _, _ in labels)
    return len(labels), seen, sum(dist[:seen + 1])


def targets():
    """T409's printed values: transcription, name, value, deciding, where."""
    rows = []
    table = {
        "ZL": dict(line=7, words="1072", closer="0.924", matched="0.940", low="0.921", high="0.957",
                   ends="0.43/0.37 0.08/0.13 0.14/0.18 0.15/0.17 0.06/0.02 0.05/0.06 0.01/0.00 0.08/0.06",
                   firsts="o 0.57 0.35,d 0.10 0.09,y 0.07 0.04,ch 0.07 0.17,a 0.06 0.08,s 0.04 0.03", row=16),
        "IT": dict(line=8, words="945", closer="0.924", matched="0.943", low="0.923", high="0.962",
                   ends="0.41/0.40 0.08/0.13 0.16/0.18 0.15/0.15 0.06/0.02 0.06/0.07 0.01/0.00 0.08/0.06",
                   firsts="o 0.55 0.31,d 0.10 0.10,y 0.08 0.05,ch 0.07 0.16,a 0.06 0.08,s 0.04 0.04", row=18),
    }
    for t, v in table.items():
        top = f"{MD}:{v['line']}; {LEDGER}"
        rows += [(t, "label words", v["words"], True, top), (t, "label closer", v["closer"], True, top),
                 (t, "matched closer", v["matched"], True, top), (t, "interval low", v["low"], True, top),
                 (t, "interval high", v["high"], True, top), (t, "answer", "as text", True, top)]
        for end, pair in zip(("y", "n", "l", "r", "m", "s", "g", "other"), v["ends"].split()):
            label, matched = pair.split("/")
            where = f"{MD}:{v['row']}" + (f"; {LEDGER}" if end == "n" else "")
            rows += [(t, "label end " + end, label, end == "n", where),
                     (t, "matched end " + end, matched, end == "n", where)]
        for item in v["firsts"].split(","):
            glyph, label, matched = item.split()
            cell = "o" if glyph == "o" else "first " + glyph
            where = f"{MD}:{v['row'] + 1}" + (f"; {LEDGER}" if glyph == "o" else "")
            rows += [(t, "label " + cell, label, glyph == "o", where),
                     (t, "matched " + cell, matched, glyph == "o", where)]
        rows.append((t, "first glyph order", "o d y ch a s", False, f"{MD}:{v['row'] + 1}"))
        rows += [(t, "direction end y", "higher", True, LEDGER), (t, "direction end m", "higher", True, LEDGER),
                 (t, "direction end n", "lower", True, LEDGER)]
    rows.append(("ZL", "fRos label words", "145", True, LEDGER))
    return rows


def judge(got):
    rows = []
    for t, name, printed, deciding, where in targets():
        value, se = got[t][name]
        digits = len(printed.partition(".")[2])
        if se is None:
            shown = f"{value:.6f}" if isinstance(value, float) else str(value)
            ok = (f"{value:.{digits}f}" if isinstance(value, float) else str(value)) == printed
            rows.append([t, name, printed, shown, "exact", ok, deciding, "", ok, where])
        else:
            half, gap = 0.5 * 10 ** -digits, abs(value - float(printed))
            rows.append([t, name, printed, f"{value:.6f}", f"{3 * se:.6f} + {half}", gap <= 3 * se + half,
                         deciding, f"{se:.6f}", gap <= 3 * se, where])
    return rows


def main():
    data, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    every = frozenset(STEPS)
    run = lambda on: {t: recount(data / rel, on) for t, rel in base.FILES.items()}
    reviewed, plan = run(every), run(frozenset())

    with open(out / "counts.csv", newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["name"] == "label words" or row["name"] == "label closer":
                value = plan[row["transcription"]][row["name"]][0]
                if abs(value - float(row["value"])) > 1e-6:
                    sys.exit(f"all steps reverted does not give the committed counts: {row}")

    checks = judge(reviewed)
    with open(out / "checks.csv", "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(("name", "T409", "recount", "tolerance", "pass", "transcription", "deciding", "se",
                         "pass_without_rounding", "where", "plan_reading"))
        for t, name, printed, value, tol, ok, deciding, se, strict, where in checks:
            before = plan[t][name][0]
            before = f"{before:.6f}" if isinstance(before, float) else before
            writer.writerow((name, printed, value, tol, "yes" if ok else "no", t, "yes" if deciding else "no", se,
                             "yes" if strict else "no", where, before))

    with open(out / "exact.csv", "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(("reading", "transcription", "label_words", "label_closers", "p_that_few_or_fewer", "call"))
        readings = (("code", every), ("code, fRos header fixed", every - {"no_fros_header"}), ("plan", frozenset()))
        for reading, on in readings:
            for t, rel in base.FILES.items():
                total, seen, p = exact(data / rel, on)
                writer.writerow((reading, t, total, seen, f"{p:.6f}", "less" if p < 0.005 else "not less"))

    def line(got):
        return "; ".join(
            f"{t} n={g['label words'][0]} closer={g['label closer'][0]:.4f} o={g['label o'][0]:.4f} "
            f"matched={g['matched closer'][0]:.4f} [{g['interval low'][0]:.4f},{g['interval high'][0]:.4f}] "
            f"{g['answer'][0]}" for t, g in got.items())

    with open(out / "unstated.csv", "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(("step", "code_convention", "plan_reading", "deciding_fails_if_reverted", "effect_if_reverted"))
        for step, (what, code, mine) in STEPS.items():
            got = run(every - {step})
            fails = sum(1 for r in judge(got) if r[6] and not r[5])
            writer.writerow((what, code, mine, fails, line(got)))
        for what, code in AGREE:
            writer.writerow((what, code, "same", 0, "none"))

    print("reviewed:", line(reviewed))
    print("plan:", line(plan))
    for label, subset in (("deciding", [r for r in checks if r[6]]), ("other", [r for r in checks if not r[6]])):
        print(f"{label}: {sum(r[5] for r in subset)} of {len(subset)} pass, "
              f"{sum(r[8] for r in subset)} without rounding")
        for r in subset:
            if not r[5] or not r[8]:
                print(" ", "FAIL" if not r[5] else "strict-only", r[0], r[1], "T409", r[2], "got", r[3], r[4], r[9])


if __name__ == "__main__":
    main()
