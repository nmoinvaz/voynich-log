"""Deciding pass of the T563 recount, under the reviewed conventions, standard library only.
Usage: t1295_recount.py DL OUTDIR"""
import csv, json, math, random, re, statistics, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")
DOSES = (("000", 0.0, "0.0"), ("005", .05, "0.05"), ("010", .1, "0.1"), ("020", .2, "0.2"))
SEEDS = range(780, 785)
KEYS = ("edge", "R", "split")
M = 2000
REPORT, TABLE = "results/t563/t563.md", "results/t563/t563.json"


def generated(stem):
    lines = [[tuple(w) for w in json.loads(x)] for x in Path(f"{stem}.lines.jsonl").read_text().splitlines()]
    layout = json.loads(Path(f"{stem}.layout.json").read_text())
    it = iter(lines)
    pages = []
    for page in layout:
        flat = []
        for paragraph in page:
            for length in paragraph:
                line = next(it)
                assert len(line) == length
                flat.append(line)
        pages.append(flat)
    assert next(it, None) is None
    return pages


def voynich(path, language):
    """Pages of lines, as t130_133.zl_lines and scorecard.structure read them."""
    lang, pages, last = {}, [], None
    for raw in path.read_text(encoding="utf-8").splitlines(keepends=True):
        header = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if header:
            lang[header[1]] = header[2]
            continue
        locus = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not locus:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", locus[4]).replace("<->", ".")
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text)).replace(",", ".")
        words = [tuple(GLYPH.findall(w)) for w in text.split(".") if re.fullmatch(r"[a-z]+", w)]
        if not words or lang.get(locus[1]) != language:
            continue
        if locus[1] != last:
            pages.append([])
            last = locus[1]
        pages[-1].append(words)
    return pages


def mi(pairs):
    n = len(pairs)
    a, b = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in Counter(pairs).items())


def line_pairs(pages):
    return [(a[-1], b[0]) for page in pages for line in page for a, b in zip(line, line[1:])]


def page_pairs(words):
    return [(a[-1], b[0]) for page in words for a, b in zip(page, page[1:])]


def split_count(pages):
    counts = Counter(w for page in pages for line in page for w in line)
    once = [w for w, c in counts.items() if c == 1]
    common = {w for w, c in counts.items() if c >= 5}
    return sum(any(w[:i] in common and w[i:] in common for i in range(1, len(w))) for w in once), len(once)


def measure(pages, draws=True):
    pairs = line_pairs(pages)
    xs, ys = [a for a, _ in pairs], [b for _, b in pairs]
    observed = mi(pairs)

    # replay of the reviewed shuffle streams
    rnd = random.Random(0)
    null = sum(mi(list(zip(xs, rnd.sample(ys, len(ys))))) for _ in range(20)) / 20
    words = [[w for line in page for w in line] for page in pages]
    observed_page = mi(page_pairs(words))
    page_null = 0
    for seed in range(5):
        rnd = random.Random(seed)
        page_null += mi(page_pairs([rnd.sample(p, len(p)) for p in words]))
    within = mi([(x, y) for page in words for w in page for x, y in zip(w, w[1:])])

    split, once = split_count(pages)
    replay = {"edge": observed - null, "R": (observed_page - page_null / 5) / within, "split": split / once}
    if not draws:
        return replay

    # own draws
    rnd = random.Random(1295)
    own = [mi(list(zip(xs, rnd.sample(ys, len(ys))))) for _ in range(M)]
    rnd = random.Random(12950)
    own_page = [mi(page_pairs([rnd.sample(p, len(p)) for p in words])) for _ in range(M)]
    blocks = [(observed_page - statistics.fmean(own_page[i:i + 5])) / within for i in range(0, M, 5)]

    return {"pages": len(pages), "words": sum(map(len, words)), "line_pairs": len(pairs),
            **replay, "split_words": split, "once": once,
            "edge_own": observed - statistics.fmean(own), "edge_se": statistics.stdev(own) * math.sqrt(1 / 20 + 1 / M),
            "R_own": (observed_page - statistics.fmean(own_page)) / within,
            "R_se": statistics.stdev(blocks) * math.sqrt(1 + 5 / M)}


def ranks(xs):
    order = sorted(xs)
    return [order.index(v) + (order.count(v) + 1) / 2 for v in xs]


def spearman(a, b):
    return statistics.correlation(ranks(a), ranks(b))


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def number(text):
    """Printed figure as (value, half a unit of its last digit), percent turned into a share."""
    percent = text.endswith("%")
    body = text.rstrip("%")
    places = len(body.split(".")[1]) if "." in body else 0
    scale = 100 if percent else 1
    return float(body) / scale, .5 * 10 ** -places / scale


def main():
    dl, out = Path(sys.argv[1]).expanduser(), Path(sys.argv[2])
    table = json.loads((ROOT / TABLE).read_text())
    report = (ROOT / REPORT).read_text().splitlines()
    finding = next(r for r in csv.reader((ROOT / "findings.csv").open()) if r and r[0] == "F641")
    finding_line = next(i for i, x in enumerate((ROOT / "findings.csv").read_text().splitlines(), 1) if x.startswith("F641,"))
    where_f = f"findings.csv:{finding_line}"

    mine = {}
    for dose, _, label in DOSES:
        for s in "BA":
            mine[s, label] = measure(generated(ROOT / f"results/t563/h{dose}_{s}_seed780"))
    voy = {s: measure(voynich(dl / "ivtff/ZL3b-n.txt", s)) for s in "BA"}

    rows = []

    def add(name, theirs, value, tolerance, deciding, ok, source):
        rows.append([name, theirs, value, tolerance, "yes" if deciding else "no", "pass" if ok else "FAIL", source])

    def pair(name, theirs, printed_half, value, own, se, source):
        """A draw-based value: the own-draw row and the replay row, both deciding."""
        add(f"{name}, own draws", theirs, own, f"3 SE + half unit = {3 * se + printed_half:.6g}", True,
            abs(own - theirs) <= 3 * se + printed_half, source)
        add(f"{name}, replay", theirs, value, f"{printed_half:g}" if printed_half else "1e-9", True,
            abs(value - theirs) <= (printed_half or 1e-9) + 1e-12, source)

    def exact(name, theirs, value, tolerance, source, deciding=True):
        add(name, theirs, value, f"{tolerance:g}", deciding, abs(value - theirs) <= tolerance + 1e-12, source)

    def stored(s, label, seed, key):
        x = table["runs"][f"{s}|{label}|{seed}"]
        return {"edge": x["gates"]["edge"], "R": x["t448"]["R"], "split": x["split"]}[key]

    for (s, label), x in mine.items():
        source = f'{TABLE} runs["{s}|{label}|780"]'
        for key in ("edge", "R"):
            pair(f"{s} p_h {label} seed 780 {key}", stored(s, label, 780, key), 0, x[key], x[f"{key}_own"], x[f"{key}_se"], source)
        exact(f"{s} p_h {label} seed 780 split share", stored(s, label, 780, "split"), x["split"], 1e-9, source)

    theirs = float(re.search(r"(0\.\d{6,}|\.\d{6,})", " ".join(finding)).group(1))
    x = mine["B", "0.2"]
    pair("F641 B p_h .2 seed 780 edge excess", theirs, 0, x["edge"], x["edge_own"], x["edge_se"], where_f)

    seen = Counter()
    section = None
    medians = {}
    for n, line in enumerate(report, 1):
        source = f"{REPORT}:{n}"
        if line.startswith("### Section "):
            section = line.split()[2][0]
        if not line.startswith("|"):
            continue
        c = cells(line)
        if c[0].startswith("Voynich"):
            s = c[0].split()[1]
            x = voy[s]
            for key, text in zip(("edge", "R"), c[2:4]):
                value, half = number(text)
                pair(f"Voynich {s} {key}", value, half, x[key], x[f"{key}_own"], x[f"{key}_se"], source)
            value, half = number(c[4])
            exact(f"Voynich {s} split share", value, x["split"], half, source)
        elif c[0] == "median":
            label = c[1]
            medians[section, label] = {}
            for key, text in zip(KEYS, c[2:5]):
                value, half = number(text)
                got = statistics.median([mine[section, label][key]] + [stored(section, label, k, key) for k in SEEDS[1:]])
                medians[section, label][key] = got
                exact(f"median {section} p_h {label} {key}", value, got, half, source)
            value, half = number(c[5])
            got = min(table["runs"][f"{section}|{label}|{k}"]["recovered"] for k in SEEDS)
            exact(f"reader minimum {section} p_h {label} (stored table)", value, got, half, source, False)
        elif c[0] in ("A", "B") and len(c) == 6:
            s, seed = c[0], int(c[1])
            series = {key: [mine[s, label][key] if seed == 780 else stored(s, label, seed, key) for _, _, label in DOSES]
                      for key in KEYS}
            for key, text in zip(KEYS, c[2:5]):
                value, half = number(text)
                got = series[key][-1] - series[key][0]
                name = f"{s} seed {seed} change in {key}"
                if seed != 780:
                    exact(f"{name} (stored table)", value, got, half, source, False)
                    continue
                exact(f"{name}, replay" if key != "split" else name, value, got, half, source)
                if key != "split":
                    first, last = mine[s, "0.0"], mine[s, "0.2"]
                    own = last[f"{key}_own"] - first[f"{key}_own"]
                    tol = 3 * math.hypot(first[f"{key}_se"], last[f"{key}_se"]) + half
                    add(f"{name}, own draws", value, own, f"3 SE + half unit = {tol:.6g}", True, abs(own - value) <= tol, source)
            rises = all(a < b for key in KEYS for a, b in zip(series[key], series[key][1:]))
            add(f"{s} seed {seed} rises at every dose", c[5], "yes" if rises else "no", "exact", True,
                rises == (c[5] == "yes"), source)
            seen[s] += 1
        elif c[0] in ("A", "B") and len(c) == 5:
            for key, text in zip((*KEYS, "edge_t448"), c[1:]):
                value, half = number(text)
                points = [(ph, table["runs"][f"{c[0]}|{label}|{k}"]["t448"]["edge"] if key == "edge_t448" else
                           mine[c[0], label][key] if k == 780 else stored(c[0], label, k, key))
                          for _, ph, label in DOSES for k in SEEDS]
                got = spearman(*zip(*points))
                exact(f"rho {c[0]} {key}", value, got, half, source, key != "edge_t448")
    assert seen == {"A": 5, "B": 5} and len(medians) == 8

    text = finding[6] if "B medians" in finding[6] else next(f for f in finding if "B medians" in f)
    order = ("0.0", "0.05", "0.1", "0.2")
    for s, pattern in (("B", r"B medians p_h 0/\.05/\.1/\.2: (.*?);\s*A "), ("A", r";\s*A (edge .*?);")):
        body = re.search(pattern, text).group(1)
        for key, word in (("edge", "edge"), ("R", "R"), ("split", "split")):
            found = re.search(rf"\b{word} ([+.\d/]+%?)", body)
            if not found:
                continue
            parts = found[1].split("/")
            suffix = "%" if parts[-1].endswith("%") else ""
            for label, part in zip(order, parts):
                value, half = number(part.rstrip("%") + suffix)
                exact(f"F641 median {s} p_h {label} {key}", value, medians[s, label][key], half, where_f)
    value = float(re.search(r"reader (\d+\.\d+)%", text)[1]) / 100
    exact("F641 lowest reader (stored table)", value, min(r["recovered"] for r in table["runs"].values()), .00005, where_f, False)
    exact("F641 Spearman for all three", .969, min(spearman([ph for _, ph, _ in DOSES for _ in SEEDS],
          [mine[s, label][key] if k == 780 else stored(s, label, k, key) for _, _, label in DOSES for k in SEEDS])
          for s in "AB" for key in KEYS), .0005, where_f)

    rising = all(stored(s, a, k, key) < stored(s, b, k, key) if k != 780 else mine[s, a][key] < mine[s, b][key]
                 for s in "AB" for k in SEEDS for key in KEYS for a, b in zip(order, order[1:]))
    add("F641 every seed rising at every step", "yes", "yes" if rising else "no", "exact", True, rising, where_f)
    nearest = {key: min(order, key=lambda d: abs(medians["B", d][key] - voy["B"][key])) for key in KEYS}
    add("F641 B edge nearest Voynich B at p_h 0 to .05", "0.0 or 0.05", nearest["edge"], "exact", True,
        nearest["edge"] in ("0.0", "0.05"), where_f)
    add("F641 B split share nearest Voynich B only at .2", "0.2", nearest["split"], "exact", True, nearest["split"] == "0.2", where_f)
    exact("F641 B edge at p_h .2", .409, medians["B", "0.2"]["edge"], .0005, where_f)
    exact("F641 Voynich B edge", .250, voy["B"]["edge"], .0005, where_f)

    for s in "AB":
        kept = table["voynich"][s]
        exact(f"Voynich {s} edge unrounded", kept["gates"]["edge"], voy[s]["edge"], 1e-9, f'{TABLE} voynich["{s}"]')
        exact(f"Voynich {s} R unrounded", kept["t448"]["R"], voy[s]["R"], 1e-9, f'{TABLE} voynich["{s}"]')
        exact(f"Voynich {s} split unrounded", kept["split"], voy[s]["split"], 1e-9, f'{TABLE} voynich["{s}"]')

    with (out / "checks.csv").open("w", newline="") as handle:
        w = csv.writer(handle, lineterminator="\n")
        w.writerow(["name", "T563", "recount", "tolerance", "deciding", "pass", "source"])
        w.writerows(rows)
    values = {f"{s} {label}": x for (s, label), x in mine.items()} | {f"Voynich {s}": x for s, x in voy.items()}
    (out / "recount.json").write_text(json.dumps(values, indent=1) + "\n")
    deciding = [r for r in rows if r[4] == "yes"]
    failed = [r for r in deciding if r[5] != "pass"]
    print(f"rows {len(rows)}, deciding {len(deciding)}, deciding failures {len(failed)}, "
          f"other failures {sum(r[5] != 'pass' for r in rows) - len(failed)}")
    for r in rows:
        if r[5] != "pass":
            print("FAIL", r)


if __name__ == "__main__":
    main()
