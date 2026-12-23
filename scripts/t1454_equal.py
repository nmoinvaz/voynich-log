"""T1454: T671's line-drift measure (T3) on streams cut to one token count.

usage: python3 -I -B scripts/t1454_equal.py RESEARCH_DIR OUT_DIR
RESEARCH_DIR is the checkout that scripts/coords.py and scripts/fold.py read.
"""
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAP, WINDOWS, TIE = 12000, 20, 0.01
TEXTS = ("voynich", "macer", "gazetteer")
ROW = {"voynich": "Voynich (ZL paragraphs)", "macer": "Latin prose/verse (Macer)",
       "gazetteer": "Gazetteer control"}


def below_normal():
    if sys.platform == "win32":
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def tokens(pages):
    return sum(len(line) for page in pages for line in page)


def cut(pages, start, n, mode="truncate"):
    """Tokens start to start + n in reading order, page and line boundaries kept."""
    out, pos, end = [], 0, start + n
    for page in pages:
        size = sum(map(len, page))
        if mode == "pages":
            if pos >= start and pos + size <= end:
                out.append(page)
            pos += size
            continue
        kept = []
        for line in page:
            a, b = pos, pos + len(line)
            pos = b
            if mode == "truncate":
                part = line[max(start - a, 0):max(end - a, 0)]
            elif mode == "drop":
                part = line if a >= start and b <= end else []
            else:
                part = line if b > start and a < end else []
            if part:
                kept.append(part)
        if kept:
            out.append(kept)
    return out


def judge(r, distance="difference", rounded=False):
    v, m, g = (round(r[t], 2) if rounded else r[t] for t in TEXTS)
    if distance == "log":
        d_m, d_g = abs(math.log(v / m)), abs(math.log(v / g))
    else:
        d_m, d_g = abs(v - m), abs(v - g)
    if abs(d_m - d_g) <= TIE + 1e-9:
        call = "undecided"
    else:
        call = "holds" if d_m < d_g else "fails"
    return {"d_macer": d_m, "d_gazetteer": d_g, "call": call}


def measured(drift, streams, n, start=None, mode="truncate"):
    ratios, counts = {}, {}
    for t in TEXTS:
        part = cut(streams[t], start[t] if start else 0, n, mode)
        ratios[t], counts[t] = drift(part), tokens(part)
    return ratios, counts


def line_of(path, start):
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if raw.startswith(start):
            found = number
    return "%s:%d" % (path.relative_to(HERE.parent).as_posix(), found)


def main():
    research, out = sys.argv[1], Path(sys.argv[2])
    below_normal()
    # coords.py and fold.py read their folders from argv when imported
    sys.argv = ["coords.py", research, str(HERE)]
    sys.path.insert(0, str(HERE))
    import coords
    import fold
    import t1454_second as second

    streams = {"voynich": coords.as_words(fold.voynich()), "macer": coords.as_words(fold.latin()),
               "gazetteer": coords.gazetteer()}
    lengths = {t: tokens(streams[t]) for t in TEXTS}
    n = min(CAP, *lengths.values())

    ratios, counts = measured(coords.drift, streams, n)
    assert set(counts.values()) == {n}, counts
    main_call = judge(ratios)
    full = {t: coords.drift(streams[t]) for t in TEXTS}

    windows = []
    for i in range(WINDOWS):
        start = {t: i * (lengths[t] - n) // (WINDOWS - 1) for t in TEXTS}
        r, c = measured(coords.drift, streams, n, start)
        assert set(c.values()) == {n}, c
        windows.append({"window": i, "start": start, "ratios": r, **judge(r)})
    calls = ("holds", "fails", "undecided")
    shares = {k: sum(w["call"] == k for w in windows) / WINDOWS for k in calls}

    checks = []

    def check(name, text, expected, got, where, digits=2):
        ok = "%.*f" % (digits, expected) == "%.*f" % (digits, got)
        checks.append([name, text, "%.*f" % (digits, expected), "%.*f" % (digits, got),
                       "pass" if ok else "fail", where])

    committed = HERE / "coords_result.md"
    for t, value in zip(TEXTS, (1.22, 1.18, 1.57)):
        check("full stream vs coords_result.md", t, value, full[t],
              line_of(committed, "| " + ROW[t]))
    check("first 12,000 vs T1444", "voynich", 1.42, ratios["voynich"],
          line_of(HERE / "coords.py", "def drift"))

    data = Path(research) / "voynich_20261028" / "data" / "ZL3b-n.txt"
    own = second.read_pages(data, second.DEFAULT)
    check("second reader and routine, cut", "voynich", ratios["voynich"],
          second.overlap(cut(own, 0, n)), line_of(HERE / "t1454_second.py", "def read_pages"), 10)
    for t in TEXTS[1:]:
        check("second routine, cut", t, ratios[t], second.overlap(cut(streams[t], 0, n)),
              line_of(HERE / "t1454_second.py", "def overlap"), 10)

    checks.append(["frozen rule: Voynich nearer Macer than the gazetteer", "voynich",
                   "dM %.4f < dG %.4f - .01" % (main_call["d_macer"], main_call["d_gazetteer"]),
                   main_call["call"], "pass" if main_call["call"] == "holds" else "fail",
                   "findings.csv:%d" % next(
                       i for i, raw in enumerate((HERE.parent / "findings.csv")
                                                 .read_text(encoding="utf-8").splitlines(), 1)
                       if raw.startswith("F749,"))])

    variants = []

    def variant(name, r, **how):
        variants.append({"name": name, "ratios": r, **judge(r, **how)})

    variant("adopted", ratios)
    variant("line at the limit left out", measured(coords.drift, streams, n, mode="drop")[0])
    variant("line at the limit kept whole", measured(coords.drift, streams, n, mode="whole")[0])
    variant("whole pages only", measured(coords.drift, streams, n, mode="pages")[0])
    variant("ratios rounded to 2 decimals before judging", ratios, rounded=True)
    variant("distance as absolute log ratio", ratios, distance="log")
    variant("no cut (T671 as run)", full)
    variant("only the Voynich cut", {**full, "voynich": ratios["voynich"]})
    for key, value in (("braces", "keep"), ("tilde", "break"), ("comma", "join"),
                       ("pages", "all"), ("loci", "all"), ("unreadable", "keep")):
        pages = second.read_pages(data, dict(second.DEFAULT, **{key: value}))
        variant("Voynich reader %s=%s" % (key, value),
                {**ratios, "voynich": coords.drift(cut(pages, 0, n))})

    triples = {k: 0 for k in calls}
    for a in windows:
        for b in windows:
            for c in windows:
                r = {"voynich": a["ratios"]["voynich"], "macer": b["ratios"]["macer"],
                     "gazetteer": c["ratios"]["gazetteer"]}
                triples[judge(r)["call"]] += 1

    ranges = {t: [min(w["ratios"][t] for w in windows), max(w["ratios"][t] for w in windows)]
              for t in TEXTS}
    result = {
        "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (
            data, Path(research) / "research" / "2026-11-18-opcheor-paralleles" / "latin" / "vers.tsv")},
        "lengths": lengths, "N": n, "ratios": ratios, **main_call, "full_stream": full,
        "exploratory": {"shares": shares, "ranges": ranges,
                        "all_triples": {k: v / WINDOWS ** 3 for k, v in triples.items()},
                        "windows": windows},
        "variants": variants,
    }

    out.mkdir(parents=True, exist_ok=True)
    (out / "result.json").write_text(json.dumps(result, indent=1) + "\n",
                                     encoding="utf-8", newline="\n")
    with open(out / "checks.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["check", "text", "expected", "got", "status", "file_line"])
        w.writerows(checks)

    print("lengths", lengths, "N", n)
    print("ratios", {t: round(ratios[t], 4) for t in TEXTS}, main_call)
    print("full", {t: round(full[t], 4) for t in TEXTS})
    print("windows (exploratory)", shares, "triples", result["exploratory"]["all_triples"])
    print("ranges", ranges)
    for v in variants:
        print("%-46s %s dM %.4f dG %.4f %s" % (
            v["name"], " ".join("%.4f" % v["ratios"][t] for t in TEXTS),
            v["d_macer"], v["d_gazetteer"], v["call"]))
    for row in checks:
        print(row)


if __name__ == "__main__":
    main()
