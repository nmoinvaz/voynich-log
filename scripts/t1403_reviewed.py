"""Recount under the reviewed code's conventions, with one-step toggles and checks.
Usage: t1403_reviewed.py ZL3b OUTDIR"""
import csv, json, math, random, re, statistics, sys

GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z\ue000-\ue3ff]")
LETTER = re.compile("[a-z\ue000-\ue3ff]")
MEASURES = ("first", "custos", "lastword")
DRAWS = 200
# conventions of the reviewed code, with the loader as it ran when logged
JUDGED = {"braces": "delete", "locus": "P", "rosettes": False, "min_lines": 4, "reading": "first",
          "comma": True, "rare": False, "units": "compound", "pairs": "page", "seed": 7}


def load(path, c):
    pages, lang = {"A": {}, "B": {}}, {}
    head_re = r"<(f\w+)>\s.*\$L=([AB])" if c["rosettes"] else r"<(f\d+[rv]\d?)>\s.*\$L=([AB])"
    page_re = r"f\w+" if c["rosettes"] else r"f\d+[rv]\d?"
    kind = r"P\w?" if c["locus"] == "P" else r"\w+"
    para = 0
    for raw in open(path, encoding="utf-8"):
        head = re.match(head_re, raw)
        if head:
            lang[head[1]] = head[2]
            continue
        loc = re.match(rf"<({page_re})\.(\d+),[@+*=~&]?{kind}>\s*(.*)", raw)
        if not loc or lang.get(loc[1]) not in pages:
            continue
        t = loc[3]
        start, end = "<%>" in t, "<$>" in t
        if c["rare"]:
            t = re.sub(r"@(\d{3});", lambda m: chr(0xE000 + int(m[1])), t)
        pick = 1 if c["reading"] == "first" else 2
        t = re.sub(r"\[([^:\]]*)(?::([^:\]]*)[^\]]*)?\]", lambda m: m[pick] or m[1], t)
        t = t.replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        if c["braces"] == "delete":
            t = re.sub(r"\{[^}]*\}", "", t)
        else:
            t = re.sub(r"\{([^}]*)\}", r"\1", t)
        t = t.replace(",", "." if c["comma"] else "")
        words = [w for w in t.strip().split(".") if w and all(LETTER.fullmatch(x) for x in w)]
        para += start
        if words:
            unit = GLYPH if c["units"] == "compound" else LETTER
            line = (unit.findall(words[0])[0], unit.findall(words[-1])[-1], unit.findall(words[-1])[0])
            key = (loc[1], para) if c["pairs"] == "paragraph" else loc[1]
            pages[lang[loc[1]]].setdefault(key, []).append(line)
        para += end
    return {k: [p for p in v.values() if len(p) >= c["min_lines"]] for k, v in pages.items()}


def shares(pages):
    hits, n = [0, 0, 0], 0
    for lines in pages:
        for a, b in zip(lines, lines[1:]):
            n += 1
            hits[0] += a[0] == b[0]
            hits[1] += a[1] == b[0]
            hits[2] += a[2] == b[0]
    return [h / n for h in hits], hits, n


def measure(pages, seed):
    real, hits, n = shares(pages)
    rng = random.Random(seed)
    draws = [shares([rng.sample(p, len(p)) for p in pages])[0] for _ in range(DRAWS)]
    out = {"pages": len(pages), "lines": sum(map(len, pages)), "pairs": n}
    for i, name in enumerate(MEASURES):
        col = [d[i] for d in draws]
        mean = sum(col) / DRAWS
        ge = sum(x >= real[i] for x in col)
        out[name] = {"hits": hits[i], "real": real[i], "shuffled": mean, "sd": statistics.stdev(col),
                     "ratio": real[i] / mean, "ge": ge, "p": (1 + ge) / (DRAWS + 1)}
    return out


def run(path, **change):
    c = JUDGED | change
    return {lang: measure(p, c["seed"]) for lang, p in load(path, c).items()}


# report table rows: lang, measure, report line, finding id, real, shuffled, ratio, p (as printed)
TARGET = [("A", "first", 5, "F124", "4.9", "12.3", "0.39", "1.000"),
          ("B", "first", 6, "F124", "8.1", "14.4", "0.56", "1.000"),
          ("A", "custos", 12, "F125", "6.2", "6.3", "1.00", "0.567"),
          ("A", "lastword", 13, "F125", "13.2", "10.8", "1.22", "0.005"),
          ("B", "custos", 14, "F125", "7.5", "6.8", "1.11", "0.050"),
          ("B", "lastword", 15, "F125", "8.3", "8.2", "1.02", "0.398")]
FINDING = {"T127": 125, "T128": 126, "F124": 125, "F125": 126}
SCALE = {"real": 100, "shuffled": 100, "ratio": 1, "p": 1}


def digits(text):
    return len(text.split(".")[1])


def tolerance(field, printed, own):
    half = 0.5 * 10 ** -digits(printed)
    if field == "real":
        return 0.0
    se_mean = own["sd"] / math.sqrt(DRAWS)
    if field == "shuffled":
        return 4 * math.sqrt(2) * se_mean * 100 + half
    if field == "ratio":
        return 4 * math.sqrt(2) * own["real"] / own["shuffled"] ** 2 * se_mean + half
    t, p = float(printed), own["p"]
    floor = 1 / (DRAWS + 1)
    if any(x <= floor + 5e-4 or x >= 1 for x in (t, p)):
        hits_t = max(0, round(t * (DRAWS + 1)) - 1)
        p = (hits_t + own["ge"] + 1) / (2 * DRAWS + 2)
        return 4 * math.sqrt(2 * p * (1 - p) / DRAWS) + half
    return 4 * math.sqrt((t * (1 - t) + p * (1 - p)) / DRAWS) + half


def matches(field, printed, value, tol):
    v = value * SCALE[field]
    if field == "real":
        return f"{v:.{digits(printed)}f}" == printed
    return abs(v - float(printed)) <= tol


def calls(res):
    def call(cells, high, label):
        if any(c["ratio"] >= high and c["p"] < 0.01 for c in cells):
            return label
        return "refuted" if all(c["ratio"] < 1.1 for c in cells) else "undecided"
    return {"T127": call([res[x]["first"] for x in "AB"], 1.3, "clef-like"),
            "T128": call([res[x][m] for x in "AB" for m in ("custos", "lastword")], 1.5, "custos-like")}


if __name__ == "__main__":
    path, out = sys.argv[1], sys.argv[2]
    judged, committed = run(path), run(path, braces="keep")
    steps = {"braces": "keep", "min_lines": 1, "rosettes": True, "locus": "all", "reading": "second",
             "comma": False, "rare": True, "units": "letter", "pairs": "paragraph", "seed": 1403}
    toggles = {k: run(path, **{k: v}) for k, v in steps.items()}
    rare_kept = run(path, braces="keep", rare=True)
    with open(f"{out}/judged.json", "w") as f:
        json.dump({"judged": judged, "committed_loader": committed, "toggles": toggles,
                   "committed_rare": rare_kept,
                   "calls": {"judged": calls(judged), "committed_loader": calls(committed),
                             "seed_1403": calls(toggles["seed"])}}, f, indent=1, sort_keys=True)
        f.write("\n")
    rows = []
    for lang, m, line, fid, *printed in TARGET:
        for field, text in zip(("real", "shuffled", "ratio", "p"), printed):
            own = judged[lang][m]
            tol = tolerance(field, text, own)
            d = digits(text) + (0 if field == "real" else 2)
            rows.append([f"{fid} {lang} {m} {field}", text, f"{own[field] * SCALE[field]:.{digits(text) + 2}f}",
                         f"{tol:.{digits(text) + 2}f}", "yes", "pass" if matches(field, text, own[field], tol) else "fail",
                         f"{committed[lang][m][field] * SCALE[field]:.{digits(text) + 2}f}",
                         "pass" if matches(field, text, committed[lang][m][field], tol) else "fail",
                         f"results/t127_129_092.md:{line}"])
    for name, want in (("T127", "refuted"), ("T128", "undecided")):
        got, other = calls(judged)[name], calls(committed)[name]
        rows.append([f"{name} call", want, got, "exact", "yes", "pass" if got == want else "fail",
                     other, "pass" if other == want else "fail", f"findings.csv:{FINDING[name]}"])
    # later values quoted in the finding caveats, each against the reader it names
    later = [("F124 caveat A real, rare kept", "4.9", "real", toggles["rare"]["A"]["first"]),
             ("F124 caveat A shuffled, rare kept", "12.2", "shuffled", toggles["rare"]["A"]["first"]),
             ("F124 caveat B real, rare kept", "8.0", "real", toggles["rare"]["B"]["first"]),
             ("F124 caveat B shuffled, rare kept", "14.4", "shuffled", toggles["rare"]["B"]["first"]),
             ("F125 caveat A lastword ratio, braces kept", "1.21", "ratio", committed["A"]["lastword"]),
             ("F125 caveat A lastword p, braces kept", "0.005", "p", committed["A"]["lastword"])]
    for name, text, field, own in later:
        tol = tolerance(field, text, own)
        rows.append([name, text, f"{own[field] * SCALE[field]:.{digits(text) + 2}f}", f"{tol:.{digits(text) + 2}f}",
                     "no", "pass" if matches(field, text, own[field], tol) else "fail", "", "",
                     f"findings.csv:{FINDING[name[:4]]}"])
    with open(f"{out}/checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T127_T128", "recount", "tolerance", "deciding", "pass",
                    "committed_loader", "committed_pass", "source"])
        w.writerows(rows)
    for k, res in toggles.items():
        moved = []
        for lang, m, line, fid, *printed in TARGET:
            bad = [fl for fl, text in zip(("real", "shuffled", "ratio", "p"), printed)
                   if not matches(fl, text, res[lang][m][fl], tolerance(fl, text, res[lang][m]))]
            r = res[lang][m]
            moved.append(f"{lang} {m} {r['real']:.1%}/{r['shuffled']:.1%}/{r['ratio']:.2f}/{r['p']:.3f}"
                         + (f" fails {'+'.join(bad)}" if bad else ""))
        print(k, "->", steps[k], "|", "; ".join(moved), "|", calls(res))
    print("judged", calls(judged), "committed", calls(committed))
    print({x: (judged[x]["pages"], judged[x]["lines"], judged[x]["pairs"]) for x in "AB"})
