"""T1508: blind recount of T740 from its reports.  Usage: t1508_count.py DL OUTDIR"""
import json, pathlib, random, re, statistics, sys

DRAWS, BOOT, COPIES = 10000, 2000, 20
FILES = {"ZL": "ZL3b-n.txt", "GC": "GC2a-n.txt"}
GROUPS = ["Final", "First", "Middle", "Final short", "Final long"]


def read(path):
    meta, lines = {}, []
    for raw in path.read_text(encoding="utf-8", errors="replace").split("\n"):
        h = re.match(r"<(f[^.,>]+)>\s*(<!.*>)?\s*$", raw)
        if h:
            meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2] or ""))
            continue
        m = re.match(r"<(f[^.>]+)\.([^,>]+),.(\w)\w[^>]*>\s*(.*?)\s*$", raw)
        if m and m[3] == "P":
            lines.append((m[1], m[2], m[4]))
    return meta, lines


def clean(text):
    text = text.replace("<%>", "").replace("<$>", "")
    text = re.sub(r"<!.*?>", "", text).replace("<~>", "<->")
    text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
    return text.replace("{", "").replace("}", "").replace("'", "")


def readable(pieces, reading):
    s = "".join(pieces)
    if not s or "?" in s or "*" in s or re.search(r"@\d+;", s):
        return False
    return reading != "ZL" or re.fullmatch(r"[a-z]+", s) is not None


def parse_line(text, reading):
    """Return the marks of each usable gap, in order, and the word count."""
    gaps, words = [], 0
    for segment in clean(text).split("<->"):
        previous = False
        for group in segment.split("."):
            pieces = [p for p in group.split(",") if p]
            words += len(pieces)
            ok = readable(pieces, reading)
            if ok:
                if previous:
                    gaps.append(0)
                gaps += [1] * (len(pieces) - 1)
            previous = ok
    return gaps, words


def roles(lines):
    starts = [i == 0 or lines[i - 1][0] != p or "<%>" in t or "<$>" in lines[i - 1][2]
              for i, (p, _, t) in enumerate(lines)]
    out = {}
    for i, (page, num, text) in enumerate(lines):
        first = starts[i]
        final = i + 1 == len(lines) or starts[i + 1] or "<$>" in text
        out[page, num] = (first, final)
    return out


def load(dl):
    meta, frame = read(dl / "ivtff" / FILES["ZL"])
    keys = [(p, n) for p, n, _ in frame]
    data, inventory = {}, {}
    for reading, name in FILES.items():
        _, lines = read(dl / "ivtff" / name)
        role = roles(lines)
        text = {(p, n): t for p, n, t in lines}
        pages, inv = {}, dict.fromkeys(
            ["ZL-frame", "Missing", "No-gap", "Eligible", "Original-commas", "Used-commas", "Used-gaps"], 0)
        for key in keys:
            inv["ZL-frame"] += 1
            if key not in text:
                inv["Missing"] += 1
                continue
            gaps, words = parse_line(text[key], reading)
            inv["Original-commas"] += clean(text[key]).count(",")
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
        data[reading] = pages
        inventory[reading] = inv
    return meta, data, inventory


def member(line, group):
    if group in ("First", "Middle", "Final"):
        return line["role"] == group
    return line["role"] == "Final" and line["long"] == (group == "Final long")


def page_table(lines, group):
    """N gaps, M marks, gaps in group, observed marks in group."""
    n = sum(len(l["gaps"]) for l in lines)
    m = sum(sum(l["gaps"]) for l in lines)
    nf = sum(len(l["gaps"]) for l in lines if member(l, group))
    obs = sum(sum(l["gaps"]) for l in lines if member(l, group))
    return n, m, nf, obs


def quantile(sorted_, p):
    at = p * (len(sorted_) - 1)
    lo = int(at)
    hi = min(lo + 1, len(sorted_) - 1)
    return sorted_[lo] + (sorted_[hi] - sorted_[lo]) * (at - lo)


def interval(cells, rng):
    """cells: (observed, expected) for each page."""
    values, empty = [], 0
    index = range(len(cells))
    for _ in range(BOOT):
        picked = rng.choices(index, k=len(cells))
        obs = sum(cells[i][0] for i in picked)
        exp = sum(cells[i][1] for i in picked)
        if exp:
            values.append(obs / exp)
        elif obs:
            values.append(float("inf"))
        else:
            empty += 1
    values.sort()
    out = {"low": quantile(values, .025), "high": quantile(values, .975), "empty": empty}
    for name, p in (("low", .025), ("high", .975)):
        s = (p * (1 - p) / BOOT) ** .5
        out["se_" + name] = (quantile(values, p + s) - quantile(values, p - s)) / 2
    return out


def row(pages, group):
    cells, gaps, marks = [], 0, 0
    for lines in pages:
        n, m, nf, obs = page_table(lines, group)
        cells.append((obs, m * nf / n))
        gaps += nf
        marks += obs
    expected = sum(c[1] for c in cells)
    return {"pages": len(cells), "gaps": gaps, "marks": marks, "expected": expected,
            "ratio": marks / expected, **interval(cells, random.Random(740))}


def exchange(pages):
    rng = random.Random(740)
    totals = {g: [0] * DRAWS for g in GROUPS}
    for lines in pages:
        slots = [tuple(member(l, g) for g in GROUPS) for l in lines for _ in l["gaps"]]
        n, m = len(slots), sum(sum(l["gaps"]) for l in lines)
        flags = [[s[j] for s in slots] for j in range(len(GROUPS))]
        for d in range(DRAWS):
            picked = rng.sample(range(n), m)
            for j, g in enumerate(GROUPS):
                totals[g][d] += sum(map(flags[j].__getitem__, picked))
    out = {}
    for g in GROUPS:
        observed = sum(page_table(l, g)[3] for l in pages)
        v = totals[g]
        out[g] = {"sim_mean": statistics.fmean(v), "sim_sd": statistics.stdev(v),
                  "p_low": (sum(x <= observed for x in v) + 1) / (DRAWS + 1)}
    return out


def gate(pages):
    rng = random.Random(740)
    detected = plain = 0
    for _ in range(COPIES):
        thin, full = [], []
        for lines in pages:
            flags = [l["role"] == "Final" for l in lines for _ in l["gaps"]]
            n, m, nf = len(flags), sum(sum(l["gaps"]) for l in lines), sum(flags)
            placed = [flags[i] for i in rng.sample(range(n), m)]
            finals = sum(placed)
            kept = sum(rng.random() < .8 for _ in range(finals))
            full.append((finals, m * nf / n))
            thin.append((kept, (m - finals + kept) * nf / n))
        detected += interval(thin, random.Random(740))["high"] < 1
        plain += interval(full, random.Random(740))["high"] < 1
    return {"detected": detected, "unthinned_detected": plain, "testable": detected >= 16}


def main(dl, out):
    meta, data, inventory = load(dl)
    result = {"inventory": inventory, "gate": {}, "rows": {}, "exchange": {}}
    for reading, pages in data.items():
        result["gate"][reading] = gate(list(pages.values()))
    for reading, pages in data.items():
        for sample in ("All", "A", "B"):
            chosen = [v for p, v in pages.items() if sample == "All" or meta[p].get("L") == sample]
            for group in GROUPS:
                result["rows"][f"{sample}|{group}|{reading}"] = row(chosen, group)
        result["exchange"][reading] = exchange(list(pages.values()))
    low = [result["rows"][f"All|Final|{r}"] for r in FILES]
    result["decision"] = "room effect" if all(x["high"] < 1 for x in low) else \
        "gap count only" if all(x["low"] <= 1 <= x["high"] for x in low) else "mixed"
    out.write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({"inventory": inventory, "gate": result["gate"], "decision": result["decision"]}))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]))
