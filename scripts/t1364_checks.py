#!/usr/bin/env python3
"""Compare the T131 and T136 reports with the recount under the reviewed code's convention."""
import csv
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1364_recount as blind  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "results" / "t1364"
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")

# name: (what the blind pass did, what the reviewed code does, where)
STEPS = {
    "braces": ("letters inside {...} are kept", "the run behind the reports deleted them; the code "
               "committed now keeps them (changed by T155)",
               "tasks.csv T155 row; findings.csv F152, F885; scripts/t130_133.py:19"),
    "pages": ("keep every page headed $L=B", "keep only f<n>r/v pages, so fRos is dropped",
              "scripts/t130_133.py:13-15"),
    "words": ("keep every token", "keep only tokens made of a-z (apostrophe tokens go too), before taking the last word",
              "scripts/t130_133.py:20"),
    "tilde": ("<~> breaks a word", "<~> is removed with no break", "scripts/t130_133.py:19"),
    "glyphs": ("count EVA characters", "ch, sh, cth, ckh, cph, cfh count as one glyph",
               "scripts/t135_137.py:42; scripts/song_check.py:22"),
    "edge": ("fill of exactly 1.0 goes in 0.8-1.0", "fill of exactly 1.0 goes in > 1.0",
             "scripts/t135_137.py:48-49"),
}


# steps both readings share: name -> (reading used, alternative, where)
SHARED = {
    "comma": ("a comma breaks a word", "a comma joins", "scripts/t130_133.py:19"),
    "alternative": ("[a:b] takes a", "[a:b] takes b", "scripts/t130_133.py:17"),
}


def parse(on, alt=()):
    lang, out = {}, []
    page_re = (re.compile(r"^<(f\d+[rv]\d?)>\s.*\$L=([AB])") if "pages" in on
               else re.compile(r"^<(f\w+)>\s+<!.*\$L=([AB])"))
    for raw in blind.logical_lines(blind.DATA):
        m = page_re.match(raw)
        if m:
            lang[m.group(1)] = m.group(2)
            continue
        m = blind.LOCUS.match(raw)
        if not (m and lang.get(m.group(1)) == "B" and m.group(4).startswith("P")):
            continue
        text = m.group(5)
        if "comma" in alt:
            text = text.replace(",", "")
        if "alternative" in alt:
            text = re.sub(r"\[[^:\]]*:([^:\]]*)[^\]]*\]", r"\1", text)
        if "tilde" in on:
            text = text.replace("<~>", "")
        if "words" in on:
            text = text.replace("'", "?")  # words_of would drop it and let the token pass
        if "braces" in on:
            text = re.sub(r"\{[^}]*\}", "", text)
        words = blind.words_of(text)
        if "words" in on:
            words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
        if words:
            out.append((m.group(1), "<$>" in m.group(5), words))
    return out


def run(on, alt=()):
    lines = parse(on, alt)
    if "glyphs" in on:
        size = lambda l: sum(len(UNIT.findall(w)) for w in l[2])
    else:
        size = lambda l: sum(map(len, l[2]))
    pages = {}
    for l in lines:
        pages.setdefault(l[0], []).append(size(l))
    median = {p: statistics.median(v) for p, v in pages.items()}

    def by_words(l):
        n = len(l[2])
        return "<=6" if n <= 6 else "7-9" if n <= 9 else "10+"

    def by_fill(l):
        f = size(l) / median[l[0]]
        top = f >= 1.0 if "edge" in on else f > 1.0
        return "<0.8" if f < 0.8 else ">1.0" if top else "0.8-1.0"

    res, calls = {}, {}
    for task, band_of, bands in (("T131", by_words, ("<=6", "7-9", "10+")),
                                 ("T136", by_fill, ("<0.8", "0.8-1.0", ">1.0"))):
        counted = []
        for band, nf, hf, sf, no, ho, so, ratio in blind.table(lines, band_of, bands):
            res[task, band] = (str(nf), f"{100 * sf:.1f}", str(no), f"{100 * so:.1f}", f"{ratio:.2f}")
            if nf >= 30 and no >= 30:
                counted.append(0.75 <= ratio <= 1.33)
        calls[task] = "explains" if all(counted) else "refuted"
    exact_one = sum(size(l) == median[l[0]] for l in lines)
    return res, calls, lines, exact_one


REPORT = {
    ("T131", "<=6"): ("249", "6.8", "157", "7.6", "0.89", "results/t130_133.md:13"),
    ("T131", "7-9"): ("171", "7.6", "537", "15.3", "0.50", "results/t130_133.md:14"),
    ("T131", "10+"): ("55", "16.4", "1298", "23.8", "0.69", "results/t130_133.md:15"),
    ("T136", "<0.8"): ("363", "7.2", "122", "12.3", "0.58", "results/t135_137.md:14"),
    ("T136", "0.8-1.0"): ("87", "13.8", "552", "21.6", "0.64", "results/t135_137.md:15"),
    ("T136", ">1.0"): ("25", "4.0", "1318", "20.4", "0.20", "results/t135_137.md:16"),
}
COLS = ("final lines", "final -m %", "other lines", "other -m %", "ratio")


def rows(res, calls):
    for key, rep in REPORT.items():
        for col, want, got in zip(COLS, rep, res[key]):
            yield f"{key[0]} {key[1]} {col}", want, got, rep[5]
    for band, cols in (("<=6", (4,)), ("7-9", (1, 3, 4)), ("10+", (1, 3, 4))):
        for i in cols:
            yield f"F129 {band} {COLS[i]}", REPORT["T131", band][i], res["T131", band][i], "findings.csv:130"
    for band, cols in (("<0.8", (1, 3)), ("0.8-1.0", (1, 3)), (">1.0", (0, 1, 3))):
        for i in cols:
            yield f"F134 {band} {COLS[i]}", REPORT["T136", band][i], res["T136", band][i], "findings.csv:135"
    ratios = [res["T136", b][4] for b in ("<0.8", "0.8-1.0", ">1.0")]
    yield "F134 lowest ratio", "0.20", min(ratios), "findings.csv:135"
    yield "F134 highest ratio", "0.64", max(ratios), "findings.csv:135"
    yield "T131 call", "refuted", calls["T131"], "findings.csv:130"
    yield "T136 call", "refuted", calls["T136"], "findings.csv:135"


def write(name, header, body):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(body)


def main():
    on = set(STEPS)
    res, calls, lines, exact_one = run(on)
    first = {r[0]: r[2] for r in rows(*run(set())[:2])}
    table = list(rows(res, calls))
    later = {r[0]: r[2] for r in rows(*run(on - {"braces"})[:2])}
    write("checks.csv", ("name", "T136", "recount", "tolerance", "deciding", "pass", "source", "committed_code", "blind"),
          [(n, want, got, "exact", "yes", "yes" if want == got else "no", src, later[n], first[n])
           for n, want, got, src in table])
    failed = [r for r in table if r[1] != r[2]]

    body = []
    for step, (mine, theirs, where) in STEPS.items():
        r2, c2 = run(on - {step})[:2]
        other = list(rows(r2, c2))
        changed = [f"{a[0]} {a[2]} -> {b[2]}" for a, b in zip(table, other)
                   if a[2] != b[2] and a[0].startswith(("T131", "T136"))]
        body.append((step, mine, theirs, where, sum(a[1] != a[2] for a in other),
                     "kept" if c2 == calls else "changed", "; ".join(changed) or "none"))
    for step, (used, alternative, where) in SHARED.items():
        r2, c2 = run(on, (step,))[:2]
        other = list(rows(r2, c2))
        changed = [f"{a[0]} {a[2]} -> {b[2]}" for a, b in zip(table, other)
                   if a[2] != b[2] and a[0].startswith(("T131", "T136"))]
        body.append((step, used + " (same in both)", used, where, sum(a[1] != a[2] for a in other),
                     "kept" if c2 == calls else "changed",
                     f"under '{alternative}': " + ("; ".join(changed) or "none")))
    write("unstated.csv", ("step", "first pass", "reviewed code", "where",
                           "failing checks if first-pass reading", "calls", "values that move"), body)

    print(f"lines {len(lines)} final {sum(l[1] for l in lines)} fill_exactly_1 {exact_one}")
    for key in REPORT:
        print(*key, *res[key])
    print(f"calls {calls}")
    print(f"checks {len(table)} failed {len(failed)}")
    print(f"failed with the committed code's braces {sum(r[1] != later[r[0]] for r in table)}")
    print(f"failed in the blind pass {sum(r[1] != first[r[0]] for r in table)}")
    for r in failed:
        print("FAIL", *r)


if __name__ == "__main__":
    main()
