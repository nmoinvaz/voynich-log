"""T1522: recount T056 under the reviewed conventions, with the stated paragraph rule.

Usage: t1522_recount.py DL REPORT OUT
"""
import collections, csv, html, math, os, random, re, statistics, sys, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1522_blind import low_priority, mi  # noqa: E402

TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
TEXTS = ["Voynich A", "Voynich B", "Latin", "Vietnamese", "Italian"]
LOADERS = ["logged", "committed"]  # {...} letters deleted, or kept
UNITS = ["paragraph", "page"]      # what an across-line pair may not cross
SHUFFLES, SEEDS = 5, 200


def zl_lines(path, loader, pages=r"f\d+[rv]\d?", tilde="join", glyphs=TOK.findall, blank="drop"):
    """P lines with words, each with its file line number, page and paragraph id."""
    lang, out, para, page_of_para, closed = {}, [], 0, None, False
    for number, raw in enumerate(open(path, encoding="utf-8"), 1):
        head = re.match(rf"<({pages})>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(rf"<({pages})\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m:
            continue
        if "<%>" in m[3] or closed or m[1] != page_of_para:
            para, page_of_para = para + 1, m[1]
        closed = "<$>" in m[3]
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        if tilde == "split":
            t = t.replace("<~>", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{[^}]*\}", "", t) if loader == "logged" else re.sub(r"\{([^}]*)\}", r"\1", t)
        words = [w for w in t.replace(",", ".").split(".") if re.fullmatch(r"[a-z]+", w)]
        if words or blank == "keep":
            out.append({"at": number, "page": m[1], "para": para, "lang": lang.get(m[1]),
                        "words": [glyphs(w) for w in words]})
    return out


def bible(path):
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", path.read_text(encoding="utf-8"), flags=re.S):
        cur = []
        for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()) + " ":
            if unicodedata.category(ch)[0] in "LM":
                cur.append(ch)
            elif cur:
                words.append(list("".join(cur)))
                cur = []
        if len(words) >= 30000:
            break
    lines = [words[i:i + 8] for i in range(0, 30000, 8)]
    return [lines[i:i + 30] for i in range(0, len(lines), 30)]


def blocks(rows, unit):
    out, last = [], None
    for r in rows:
        key = r["page"] if unit == "page" else r["para"]
        if key != last:
            out.append([])
            last = key
        out[-1].append(r["words"])
    return out


def split_pairs(groups):
    within, across = [], []
    for lines in groups:
        for line in lines:
            within += [(a[-1], b[0]) for a, b in zip(line, line[1:])]
        across += [(a[-1][-1], b[0][0]) for a, b in zip(lines, lines[1:]) if a and b]
    return within, across


def excess(ps, rngs):
    xs, ys = [p[0] for p in ps], [p[1] for p in ps]
    null = []
    for rng in rngs:
        s = ys[:]
        rng.shuffle(s)
        null.append(mi(xs, s))
    return mi(xs, ys) - sum(null) / len(null)


def values(within, across, sample_rng, within_rngs, across_rngs):
    wi = excess(sample_rng.sample(within, len(across)), within_rngs)
    ac = excess(across, across_rngs)
    return {"within": wi, "across": ac, "kept": ac / wi}


def replay(within, across):
    """The reviewed stream: sample seed 1, shuffle seeds 0 to 4."""
    seeds = range(SHUFFLES)
    return values(within, across, random.Random(1), [random.Random(s) for s in seeds],
                  [random.Random(s) for s in seeds])


def own(within, across, tag):
    sample, wi, ac = (random.Random(f"{tag}:{p}") for p in ("sample", "within", "across"))
    return values(within, across, sample, [wi] * SHUFFLES, [ac] * SHUFFLES)


def table(path):
    """Report rows: text -> quantity -> (value, file line)."""
    out = {}
    for number, line in enumerate(open(path, encoding="utf-8"), 1):
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        name = next((t for t in TEXTS if c[0].startswith(t)), None)
        if not name:
            continue
        num = lambda s: float(s.replace(",", "").replace("%", "").replace("−", "-"))
        pairs_n, sample_n = re.match(r"([\d,]+) \(sample ([\d,]+)\)", c[1]).groups()
        out[name] = {k: (v, number) for k, v in
                     [("within_pairs", num(pairs_n)), ("sample_pairs", num(sample_n)), ("across_pairs", num(c[3])),
                      ("within", num(c[2])), ("across", num(c[4])), ("kept", num(c[5]) / 100)]}
    assert list(out) == TEXTS
    return out


TOGGLES = {"reviewed": {}, "letters instead of glyph units": {"glyphs": list},
           "<~> splits words": {"tilde": "split"}, "fRos kept": {"pages": r"f(?:\d+[rv]\d?|Ros)"},
           "wordless line blocks the pair": {"blank": "keep"}}


def toggles(zl, out):
    with open(out / "toggles.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("toggle unit text within_pairs across_pairs within across kept".split())
        for label, options in TOGGLES.items():
            rows = zl_lines(zl, "logged", **options)
            for unit in UNITS:
                for name in TEXTS[:2]:
                    within, across = split_pairs(blocks([r for r in rows if r["lang"] == name[-1]], unit))
                    v = replay(within, across)
                    w.writerow([label, unit, name, len(within), len(across)]
                               + [fmt(q, v[q]) for q in ("within", "across", "kept")])


def cases_for(voy, loader, name, quantity, unit):
    """File lines behind a failing pair count."""
    zl_text = "dl/ivtff/ZL3b-n.txt"
    rows = [r for r in voy[loader] if r["lang"] == name[-1]]
    out = []
    if quantity != "within_pairs" and unit == "paragraph":
        out += [f"{zl_text}:{a['at']}>{b['at']}" for a, b in zip(rows, rows[1:])
                if a["page"] == b["page"] and a["para"] != b["para"]]
    if loader == "committed":
        old = {r["at"]: len(r["words"]) for r in voy["logged"] if r["lang"] == name[-1]}
        new = {r["at"]: len(r["words"]) for r in rows}
        differ = old.items() ^ new.items() if quantity == "within_pairs" else [(a, 0) for a in old.keys() ^ new.keys()]
        out += [f"{zl_text}:{at}" for at in sorted({at for at, _ in differ})]
    return out


def fmt(q, v):
    return f"{v:.0f}" if q.endswith("pairs") else f"{v:.5f}"


def main(dl, report, out):
    low_priority()
    dl, out = Path(dl), Path(out)
    zl = dl / "ivtff" / "ZL3b-n.txt"
    target = table(report)
    target_name = "results/t056.md"
    voy = {ld: zl_lines(zl, ld) for ld in LOADERS}
    langs = {n: split_pairs(bible(dl / "bible" / f"{n}.xml")) for n in TEXTS[2:]}
    result, pairs = {}, {}
    for ld in LOADERS:
        for unit in UNITS:
            for name in TEXTS:
                if name.startswith("Voynich"):
                    rows = [r for r in voy[ld] if r["lang"] == name[-1]]
                    within, across = split_pairs(blocks(rows, unit))
                else:
                    within, across = langs[name]
                seeds = [own(within, across, f"1522:se:{name}:{k}") for k in range(SEEDS)]
                result[ld, unit, name] = {
                    "within_pairs": len(within), "sample_pairs": len(across), "across_pairs": len(across),
                    "replay": replay(within, across),
                    "judged": own(within, across, f"1522:{name}"),
                    "mean": {q: statistics.mean(s[q] for s in seeds) for q in ("within", "across", "kept")},
                    "sd": {q: statistics.stdev(s[q] for s in seeds) for q in ("within", "across", "kept")},
                    "gate": sum(s["kept"] < .5 if name.startswith("Voynich") else s["kept"] >= .8 for s in seeds),
                    "call": [s["kept"] < .5 if name.startswith("Voynich") else s["kept"] >= .8 for s in seeds],
                }
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "values.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("loader unit text within_pairs across_pairs quantity replay judged mean_200 sd_200 "
                   "gate_passes_200".split())
        for (ld, unit, name), r in result.items():
            for q in ("within", "across", "kept"):
                w.writerow([ld, unit, name, r["within_pairs"], r["across_pairs"], q,
                            fmt(q, r["replay"][q]), fmt(q, r["judged"][q]), fmt(q, r["mean"][q]),
                            fmt(q, r["sd"][q]), r["gate"] if q == "kept" else ""])
        for ld in LOADERS:
            for unit in UNITS:
                calls = [result[ld, unit, n]["call"] for n in TEXTS]
                w.writerow([ld, unit, "all five gates", "", "", "call", "", "", "", "",
                            sum(all(c) for c in zip(*calls))])
    toggles(zl, out)
    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("run deciding text quantity target value tolerance verdict cases".split())
        for ld, unit, deciding in [("logged", "paragraph", "yes"), ("logged", "page", "no"),
                                   ("committed", "paragraph", "no"), ("committed", "page", "no")]:
            for name in TEXTS:
                r = result[ld, unit, name]
                for q, (want, line) in target[name].items():
                    if q.endswith("pairs"):
                        got, tol = r[q], 0
                    else:
                        se_t = result[ld, "page", name]["sd"][q]
                        half = 0.005 if q == "kept" else 0.0005
                        got, tol = r["judged"][q], 4 * math.hypot(se_t, r["sd"][q]) + half
                    ok = abs(got - want) <= tol + 1e-12
                    cases = []
                    if not ok:
                        cases = [f"{target_name}:{line}"]
                        if q.endswith("pairs") and name.startswith("Voynich"):
                            cases += cases_for(voy, ld, name, q, unit)
                    w.writerow([f"{ld} {unit}", deciding, name, q, fmt(q, want), fmt(q, got), fmt(q, tol),
                                "pass" if ok else "fail", " ".join(cases)])
                got = r["judged"]["kept"]
                voynich = name.startswith("Voynich")
                ok = got < .5 if voynich else got >= .8
                if not ok and not voynich:
                    se_t = result[ld, "page", name]["sd"]["kept"]
                    ok = abs(got - target[name]["kept"][0]) <= 4 * math.hypot(se_t, r["sd"]["kept"]) + .005
                w.writerow([f"{ld} {unit}", deciding, name, "call", "<0.5" if voynich else ">=0.8",
                            fmt("kept", got), "", "pass" if ok else "fail",
                            "" if ok else f"{target_name}:{target[name]['kept'][1]}"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
