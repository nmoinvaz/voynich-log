"""T1508: T740 recounted under the reviewed code's conventions, and compared with its printed values.

Usage: t1508_recount.py DL OUTDIR
"""
import csv, json, pathlib, random, re, statistics, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import t1508_count as blind

ROOT = pathlib.Path(__file__).resolve().parent.parent
ALL = {"markup", "frame", "gcmap", "atstart", "order", "gate", "slots"}
EFFECTS = {
    "markup": "apostrophes stay, so a word holding one is unreadable; <@..> and other tags are removed",
    "frame": "page tags need a folio number, so fRos is left out of the frame",
    "gcmap": "GC2a units are converted with results/t442/t442b_tables.json; a word with an unmapped unit is unreadable",
    "atstart": "an @ locus starts a paragraph as <%> does",
    "order": "pages are taken sorted by name, not in file order",
    "gate": "20 thinned copies, then 20 unthinned copies with new placements from the same stream",
    "slots": "in the exchange check each group is the first g slots of its page, not its actual slots",
}


BLIND_CLEAN = blind.clean


def code_clean(text):
    text = text.replace("<%>", "").replace("<$>", "")
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    text = text.replace("<~>", "<->")
    text = re.sub(r"<!.*?>|<(?!->)[^>]*>", "", text)
    return text.replace("{", "").replace("}", "")


def convert(text, table):
    """Replace GC units by EVA, leaving markup and separators."""
    text = blind.clean(text)
    out = []
    for part in re.split(r"(<[^>]*>|[.,])", text):
        if not part or part in ".," or part.startswith("<"):
            out.append(part)
        else:
            out.append("".join(table.get(u, "?") for u in re.findall(r"@\d{3};|.", part) if not u.isspace()))
    return "".join(out)


def load(dl, use):
    blind.clean = code_clean if "markup" in use else BLIND_CLEAN
    table = json.loads((ROOT / "results/t442/t442b_tables.json").read_text())["GC"]
    meta, frame = blind.read(dl / "ivtff" / blind.FILES["ZL"])
    if "frame" in use:
        frame = [l for l in frame if re.fullmatch(r"f\d+[rv]\d?", l[0])]
    keys = [(p, n) for p, n, _ in frame]
    data, inventory = {}, {}
    for reading, name in blind.FILES.items():
        _, lines = blind.read(dl / "ivtff" / name)
        if "frame" in use:
            lines = [l for l in lines if re.fullmatch(r"f\d+[rv]\d?", l[0])]
        role = blind.roles(lines)
        if "atstart" in use:
            at = {(m[1], m[2]) for m in re.finditer(r"^<(f[^.>]+)\.([^,>]+),@P",
                                                      (dl / "ivtff" / name).read_text(encoding="utf-8"), re.M)}
            starts = [i == 0 or lines[i - 1][0] != p or "<%>" in t or (p, n) in at or "<$>" in lines[i - 1][2]
                      for i, (p, n, t) in enumerate(lines)]
            role = {(p, n): (starts[i], i + 1 == len(lines) or starts[i + 1] or "<$>" in t)
                    for i, (p, n, t) in enumerate(lines)}
        text = {(p, n): t for p, n, t in lines}
        if reading == "GC" and "gcmap" in use:
            text = {k: convert(t, table) for k, t in text.items()}
        pages = {}
        inv = dict.fromkeys(["ZL-frame", "Missing", "No-gap", "Eligible", "Original-commas", "Used-commas",
                             "Used-gaps"], 0)
        for key in keys:
            inv["ZL-frame"] += 1
            if key not in text:
                inv["Missing"] += 1
                continue
            readas = "ZL" if "gcmap" in use else reading
            gaps, words = blind.parse_line(text[key], readas)
            inv["Original-commas"] += blind.clean(text[key]).count(",")
            if not gaps:
                inv["No-gap"] += 1
                continue
            inv["Eligible"] += 1
            inv["Used-commas"] += sum(gaps)
            inv["Used-gaps"] += len(gaps)
            first, final = role[key]
            kind = "Final" if final and not first else "First" if first and not final else \
                "Middle" if not first and not final else None
            pages.setdefault(key[0], []).append({"gaps": gaps, "words": words, "role": kind})
        for lines_ in pages.values():
            median = statistics.median(l["words"] for l in lines_)
            for l in lines_:
                l["long"] = l["words"] >= median
        if "order" in use:
            pages = dict(sorted(pages.items()))
        data[reading] = pages
        inventory[reading] = inv
    return meta, data, inventory


def exchange(pages, slots):
    if not slots:
        return {g: dict(v, sim_sd=v["sim_sd"]) for g, v in blind.exchange(pages).items()}
    rng = random.Random(740)
    totals = [[0] * blind.DRAWS for _ in blind.GROUPS]
    for lines in pages:
        tables = [blind.page_table(lines, g) for g in blind.GROUPS]
        n, m = tables[0][0], tables[0][1]
        for d in range(blind.DRAWS):
            picked = sorted(rng.sample(range(n), m))
            for j, t in enumerate(tables):
                totals[j][d] += sum(s < t[2] for s in picked)
    out = {}
    for j, g in enumerate(blind.GROUPS):
        observed = sum(blind.page_table(l, g)[3] for l in pages)
        v = totals[j]
        out[g] = {"sim_mean": statistics.fmean(v), "sim_sd": statistics.pstdev(v),
                  "p_low": (sum(x <= observed for x in v) + 1) / (blind.DRAWS + 1)}
    return out


def gate(pages, separate):
    if not separate:
        return blind.gate(pages)
    rng = random.Random(740)
    hits = []
    for keep in (.8, 1.0):
        count = 0
        for _ in range(blind.COPIES):
            cells = []
            for lines in pages:
                n, m, nf, _ = blind.page_table(lines, "Final")
                final = sum(s < nf for s in rng.sample(range(n), m))
                kept = sum(rng.random() < keep for _ in range(final))
                cells.append((kept, (m - (final - kept)) * nf / n))
            count += blind.interval(cells, random.Random(740))["high"] < 1
        hits.append(count)
    return {"detected": hits[0], "unthinned_detected": hits[1], "testable": hits[0] >= 16}


def run(dl, use, full=True):
    meta, data, inventory = load(dl, use)
    result = {"inventory": inventory, "gate": {}, "rows": {}, "exchange": {}}
    for reading, pages in data.items():
        result["gate"][reading] = gate(list(pages.values()), "gate" in use)
        for sample in ("All", "A", "B"):
            chosen = [v for p, v in pages.items() if sample == "All" or meta[p].get("L") == sample]
            for group in blind.GROUPS:
                result["rows"][f"{sample}|{group}|{reading}"] = blind.row(chosen, group)
        if full:
            result["exchange"][reading] = exchange(list(pages.values()), "slots" in use)
    low = [result["rows"][f"All|Final|{r}"] for r in blind.FILES]
    result["decision"] = "room effect" if all(x["high"] < 1 for x in low) else \
        "gap count only" if all(x["low"] <= 1 <= x["high"] for x in low) else "mixed"
    return result


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def check(result):
    """One row per target value: name, source, T740, recount, tolerance, deciding, pass."""
    out = []

    def add(name, source, target, own, tol, deciding):
        passed = target == own if isinstance(target, str) else abs(float(target) - own) <= tol + 1e-9
        out.append([name, source, target, own if isinstance(own, str) else round(own, 6),
                    round(tol, 6), "yes" if deciding else "no", "pass" if passed else "FAIL"])

    def end_tol(row, end):
        return 4 * 2 ** .5 * row["se_" + end] + .0005

    def binom_tol(a, b, n, edges, half, scale):
        if a in edges or b in edges:
            pbar = (a * n + b * n + 1) / (2 * n + 2)
            se_a = se_b = (pbar * (1 - pbar) / n) ** .5
        else:
            se_a, se_b = (a * (1 - a) / n) ** .5, (b * (1 - b) / n) ** .5
        return 4 * scale * (se_a ** 2 + se_b ** 2) ** .5 + half

    def gate_tol(a, b):
        return binom_tol(a / 20, b / 20, 20, (0, 1), .5, 20)

    text = (ROOT / "results/t740/tables.md").read_text().split("\n")
    for number, line in enumerate(text, 1):
        if not line.startswith("|") or line.startswith("|---"):
            continue
        c = cells(line)
        src = f"results/t740/tables.md:{number}"
        if len(c) == 5 and c[0] in ("ZL", "GC"):
            g = result["gate"][c[0]]
            for i, key in ((1, "detected"), (2, "unthinned_detected")):
                add(f"gate {key} {c[0]}", src, int(c[i]), g[key], gate_tol(int(c[i]), g[key]), True)
            add(f"gate need {c[0]}", src, int(c[3]), 16, 0, True)
            add(f"gate testable {c[0]}", src, c[4], "yes" if g["testable"] else "no", 0, True)
        elif len(c) == 11 and c[0] in ("All", "A", "B"):
            row = result["rows"][f"{c[0]}|{c[1]}|{c[2]}"]
            name = f"{c[0]} {c[1]} {c[2]}"
            for i, key in ((3, "pages"), (4, "gaps"), (5, "marks")):
                add(f"{name} {key}", src, int(c[i]), row[key], 0, True)
            add(f"{name} expected", src, float(c[6]), row["expected"], .005, True)
            add(f"{name} ratio", src, float(c[7]), row["ratio"], .0005, True)
            for i, key in ((8, "low"), (9, "high")):
                add(f"{name} {key}", src, float(c[i]), row[key], end_tol(row, key), True)
            add(f"{name} empty", src, int(c[10]), row["empty"], 0, True)
        elif len(c) == 6 and c[1] in ("ZL", "GC"):
            row = result["rows"][f"All|{c[0]}|{c[1]}"]
            ex = result["exchange"][c[1]][c[0]]
            name = f"exchange {c[0]} {c[1]}"
            add(f"{name} exact mean", src, float(c[2]), row["expected"], .005, True)
            sd = float(c[4])
            add(f"{name} simulated mean", src, float(c[3]), ex["sim_mean"],
                4 * ((sd ** 2 + ex["sim_sd"] ** 2) / 10000) ** .5 + .005, False)
            add(f"{name} SD", src, sd, ex["sim_sd"], 4 * ((sd ** 2 + ex["sim_sd"] ** 2) / 19998) ** .5 + .005, False)
            a, b = float(c[5]), ex["p_low"]
            edges = (0, 1, 1 / 10001, 10000 / 10001, .0001, .9999)
            add(f"{name} lower p", src, a, b, binom_tol(a, b, 10000, edges, .00005, 1), False)
    for r in ("ZL", "GC"):
        g = json.loads((ROOT / f"results/t740/gate_{r}.json").read_text())
        for key in ("pages", "gaps"):
            own = result["rows"][f"All|Final|{r}"]["pages"] if key == "pages" else result["inventory"][r]["Used-gaps"]
            add(f"gate json {r} {key}", f"results/t740/gate_{r}.json", g[key], own, 0, False)
        s = json.loads((ROOT / f"results/t740/score_{r}.json").read_text())
        for label, v in s.items():
            row = result["rows"][f"{label}|{r}"]
            for key in ("expected", "ratio", "low", "high"):
                add(f"json {label} {r} {key}", f"results/t740/score_{r}.json", v[key], row[key], 1e-9, False)
    # F832 and the issue's hypothesis
    f = "findings.csv F832"
    quoted = {("All", "Final"): ((329, 295.6, 1.113, 1.012, 1.214), (379, 329.6, 1.150, 1.052, 1.250))}
    for (sample, group), values in quoted.items():
        for r, (marks, expected, ratio, low, high) in zip(("ZL", "GC"), values):
            row = result["rows"][f"{sample}|{group}|{r}"]
            add(f"F832 {r} marks", f, marks, row["marks"], 0, True)
            add(f"F832 {r} expected", f, expected, row["expected"], .05, True)
            add(f"F832 {r} ratio", f, ratio, row["ratio"], .0005, True)
            add(f"F832 {r} low", f, low, row["low"], end_tol(row, "low"), True)
            add(f"F832 {r} high", f, high, row["high"], end_tol(row, "high"), True)
    for sample, group, zl, gc, half in (("A", "Final", 1.258, 1.177, .0005), ("B", "Final", 1.050, 1.140, .0005),
                                        ("All", "First", 1.002, .920, .0005), ("All", "Middle", .979, .994, .0005),
                                        ("All", "Final long", 1.447, 1.434, .0005),
                                        ("All", "Final short", 1.02, 1.04, .005)):
        for r, v in (("ZL", zl), ("GC", gc)):
            add(f"F832 {sample} {group} {r} ratio", f, v, result["rows"][f"{sample}|{group}|{r}"]["ratio"], half, True)
    readme = "results/t740/README.md"
    for r, v in (("ZL", 11), ("GC", 15)):
        add(f"README excess percent {r}", readme + ":5", v,
            100 * (result["rows"][f"All|Final|{r}"]["ratio"] - 1), .5, False)
    gap = max(abs(result["exchange"][r][g]["sim_mean"] - result["rows"][f"All|{g}|{r}"]["expected"])
              for r in ("ZL", "GC") for g in blind.GROUPS)
    add("README largest exchange gap", readme + ":28", .19, gap, .005, False)
    add("decision", "results/t740/tables.md:10", "mixed", result["decision"], 0, True)
    for r in ("ZL", "GC"):
        add(f"interval wholly above 1 {r}", readme + ":5", "yes",
            "yes" if result["rows"][f"All|Final|{r}"]["low"] > 1 else "no", 0, True)
    # T735 inventory
    for number, line in enumerate((ROOT / "results/t735/tables.md").read_text().split("\n"), 1):
        c = cells(line) if line.startswith("|") else []
        if len(c) == 8 and c[0] in ("ZL", "GC"):
            for name, v in zip(["ZL-frame", "Missing", "No-gap", "Eligible", "Original-commas", "Used-commas",
                                "Used-gaps"], c[1:]):
                add(f"T735 inventory {c[0]} {name}", f"results/t735/tables.md:{number}", int(v),
                    result["inventory"][c[0]][name], 0, False)
    return out


def main(dl, outdir):
    result = run(dl, ALL)
    (outdir / "recount.json").write_text(json.dumps(result, indent=1) + "\n")
    rows = check(result)
    with open(outdir / "checks.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["name", "source", "T740", "recount", "tolerance", "deciding", "pass"])
        w.writerows(rows)
    blindrows = check(json.loads((outdir / "blind.json").read_text()))
    with open(outdir / "checks_blind.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["name", "source", "T740", "recount", "tolerance", "deciding", "pass"])
        w.writerows(blindrows)
    base = check(result)
    with open(outdir / "unstated.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["step", "code convention", "blind reading of it", "deciding failures with only this step blind",
                    "ZL final marks/gaps/ratio/low/high", "GC final marks/gaps/ratio/low/high", "gate ZL, GC"])

        def summary(res):
            out = []
            for r in ("ZL", "GC"):
                x = res["rows"][f"All|Final|{r}"]
                out.append(f"{x['marks']}/{x['gaps']}/{x['ratio']:.3f}/{x['low']:.3f}/{x['high']:.3f}")
            out.append("; ".join(f"{g['detected']}+{g['unthinned_detected']}" for g in res["gate"].values()))
            return out

        blind_reading = {"markup": "apostrophes dropped, <@..> tags left in the word", "frame": "all P loci, fRos included", "gcmap": "any v101 glyph readable", "atstart": "only <%>, <$> and page change",
                         "order": "file order", "gate": "unthinned = same placement before thinning", "slots": "actual slots"}
        for step, what in EFFECTS.items():
            res = run(dl, ALL - {step}, full=(step == "slots"))
            if step != "slots":
                res["exchange"] = result["exchange"]
            fails = sum(x[5] == "yes" and x[6] == "FAIL" for x in check(res))
            w.writerow([step, what, blind_reading[step], fails, *summary(res)])
        w.writerow(["words", "a line's word count splits at '.', ',' and drawing gaps, unreadable words included",
                    "same", "", "", "", ""])
        w.writerow(["streams", "Random(740) restarts per reading for gate and exchange, and per row for the bootstrap",
                    "same", "", "", "", ""])
        w.writerow(["percentile", "linear percentiles; all pages of the sample resampled; population SD of the exchange",
                    "same, but sample SD", "", "", "", ""])
    for label, r in (("recount", base), ("blind", blindrows)):
        d = [x for x in r if x[5] == "yes"]
        n = [x for x in r if x[5] == "no"]
        print(label, "deciding", sum(x[6] == "pass" for x in d), "/", len(d),
              "other", sum(x[6] == "pass" for x in n), "/", len(n))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]))
