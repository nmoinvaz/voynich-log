"""Recount of T294: page and quire endings against the next openings."""
import csv, os, random, re, statistics, sys

SRC = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")
NEXT_DRAWS, REPLICATES, SEED = 20, 2000, 1311


BLIND = dict(join=False, plain_only=False, textless=True, fros=True, glyphs=False,
             filter_first=False, labels=True, redraw=False, comma_join=False,
             titles=True, seed=SEED)
# join: drawing markers are deleted; plain_only: words holding anything but a-z are dropped;
# textless: keep pages with no words; fros: keep fRos
REVIEWED = dict(BLIND, join=True, plain_only=True, textless=False, fros=False, seed=1)
COUNTS = ("next pairs", "next exact", "next one-edit", "quire pairs", "quire exact",
          "quire one-edit", "random pairs", "random exact", "random one-edit")


def clean(text, opt):
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    if not opt["join"]:
        text = text.replace("<->", " ").replace("<~>", " ")
    text = re.sub(r"<[^>]*>", "", text)
    if not opt["plain_only"]:
        text = re.sub(r"@\d+;", "*", text).replace("'", "")
    if opt["comma_join"]:
        text = text.replace(",", "")
    return re.sub(r"[{}]", "", text)


def load(opt):
    pages = []
    for number, line in enumerate(open(SRC, encoding="utf-8"), 1):
        head = re.match(r"<(f\w+)>\s+<!(.*)>", line)
        if head:
            quire = re.search(r"\$Q=(\w)", head.group(2)).group(1)
            pages.append(dict(name=head.group(1), quire=quire, line=number, para=[], labels=[],
                              words=0))
            continue
        locus = re.match(r"<(f\w+)\.\w+,.(\w)(\w)>\s+(.*)", line.rstrip("\n"))
        if locus:
            assert locus.group(1) == pages[-1]["name"]
            words = [w for w in re.split(r"[.,\s]+", clean(locus.group(4), opt)) if w]
            if opt["plain_only"]:
                words = [w for w in words if re.fullmatch("[a-z]+", w)]
            if not words:
                continue
            pages[-1]["words"] += len(words)
            if locus.group(2) == "P" and (opt["titles"] or locus.group(3) != "t"):
                pages[-1]["para"].append(words)
            elif locus.group(2) == "L":
                pages[-1]["labels"].extend(words)
    return [p for p in pages
            if (opt["textless"] or p["words"]) and (opt["fros"] or p["name"] != "fRos")]


def long_enough(word, opt):
    if opt["glyphs"]:
        word = re.sub("c[tkpf]h|ch|sh", "*", word)
    return len(word) >= 4


def cut(words, opt, tail):
    if opt["filter_first"]:
        words = [w for w in words if long_enough(w, opt)]
    return words[-3:] if tail else words[:3]


def foot(page, opt):
    para = cut(page["para"][-1], opt, True) if page["para"] else []
    return para + (page["labels"] if opt["labels"] else [])


def opening(page, opt):
    return cut([w for words in page["para"] for w in words], opt, False)


def usable(words, opt):
    return [w for w in words if long_enough(w, opt)]


def one_edit(a, b):
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i + (len(a) == len(b)):] == b[i + 1:]


def match(a, b, opt):
    left = usable(foot(a, opt), opt)
    right = usable(opening(b, opt), opt)
    exact = any(x == y for x in left for y in right)
    return exact, exact or any(one_edit(x, y) for x in left for y in right)


def draw(seed, count, redraw=False):
    rng = random.Random(seed)
    for i in range(count - 1):
        kept = tries = 0
        while (kept if redraw else tries) < NEXT_DRAWS:
            tries += 1
            j = rng.choice(range(count))
            if j not in (i, i + 1):
                kept += 1
                yield i, j


def totals(pairs, table):
    n = e = o = 0
    for i, j in pairs:
        n += 1
        e += table[i][j][0]
        o += table[i][j][1]
    return n, e, o


def run(opt):
    pages = load(opt)
    count = len(pages)
    table = [[match(a, b, opt) for b in pages] for a in pages]
    nxt = [(i, i + 1) for i in range(count - 1)]
    quire = [(i, j) for i, j in nxt if pages[i]["quire"] != pages[j]["quire"]]
    values = {}
    for name, pairs in (("next", nxt), ("quire", quire),
                        ("random", draw(opt["seed"], count, opt["redraw"]))):
        n, e, o = totals(pairs, table)
        values.update({f"{name} pairs": n, f"{name} exact": e, f"{name} one-edit": o,
                       f"{name} exact rate": 100 * e / n, f"{name} one-edit rate": 100 * o / n})
    return pages, table, nxt, quire, values


def report(opt):
    pages, table, nxt, quire, values = run(opt)
    count = len(pages)
    print("pages", count)
    for name, value in values.items():
        print(name, round(value, 4))
    for name, pairs in (("next", nxt), ("quire", quire)):
        for i, j in pairs:
            if table[i][j][1]:
                print(f"  {name} hit {pages[i]['name']}->{pages[j]['name']} "
                      f"exact={table[i][j][0]:d} line {pages[i]['line']}")
    sets = [totals(draw(s, count, opt["redraw"]), table) for s in range(REPLICATES)]
    series = {"random pairs": [s[0] for s in sets], "random exact": [s[1] for s in sets],
              "random one-edit": [s[2] for s in sets],
              "random exact rate": [100 * s[1] / s[0] for s in sets],
              "random one-edit rate": [100 * s[2] / s[0] for s in sets]}
    spread = {k: (statistics.mean(v), statistics.stdev(v)) for k, v in series.items()}
    for name, (mean, sd) in spread.items():
        print(f"{name} mean {mean:.4f} sd {sd:.4f}")
    other = [(i, j) for i in range(count - 1) for j in range(count) if j not in (i, i + 1)]
    n, e, o = totals(other, table)
    print(f"all other pairs {n} exact {100 * e / n:.4f}% one-edit {100 * o / n:.4f}%")
    empty = [f"{pages[i]['name']}->{pages[j]['name']}" for i, j in quire
             if not usable(foot(pages[i], opt), opt) or not usable(opening(pages[j], opt), opt)]
    print("quire pairs with nothing to match on one side", len(empty), *empty)
    for i, j in quire:
        print(f"quire {pages[i]['name']}->{pages[j]['name']} | {' '.join(foot(pages[i], opt))}"
              f" | {' '.join(opening(pages[j], opt))}")
    return pages, quire, values, spread


def checks(pages, quire, values, spread):
    printed = open("results/t294.md", encoding="utf-8").read().splitlines()
    rows = []

    def add(name, theirs, ours, tolerance, deciding, ok, where):
        rows.append([name, theirs, ours, tolerance, "yes" if deciding else "no",
                     "yes" if ok else "no", where])

    def drawn(name, key, theirs, where, half=0):
        mean, sd = spread[key]
        ours = f"{values[key]:.1f}" if "rate" in key else values[key]
        add(name, theirs, f"{ours} (mean {mean:.2f})", f"mean +/- {3 * sd + half:.2f}", True,
            abs(float(theirs) - mean) <= 3 * sd + half, where)

    def equal(name, theirs, ours, deciding, where):
        add(name, theirs, ours, "equal", deciding, str(theirs) == str(ours), where)

    for line, name in ((5, "next"), (6, "quire"), (7, "random")):
        cells = [c.strip().rstrip("%") for c in printed[line - 1].strip("|").split("|")][1:]
        for key, theirs in zip(("pairs", "exact", "exact rate", "one-edit", "one-edit rate"), cells):
            label = f"{name} {key}"
            where = f"results/t294.md:{line}"
            if name == "random":
                drawn(label, label, theirs, where, 0.05 if "rate" in key else 0)
            else:
                ours = f"{values[label]:.1f}" if "rate" in key else values[label]
                equal(label, theirs, ours, True, where)
    for key, theirs in (("pairs", 4457), ("exact", 45), ("one-edit", 286)):
        equal(f"random {key} at seed 1", theirs, values[f"random {key}"], False, "results/t294.md:7")
    for line, (i, j) in enumerate(quire, 11):
        a, qa, b, qb, their_foot, their_first = re.match(
            r"- (\S+) \(quire (\w)\) -> (\S+) \(quire (\w)\): foot (.*?) ?\| first ?(.*)",
            printed[line - 1]).groups()
        ours = f"{pages[i]['name']} {pages[i]['quire']} {pages[j]['name']} {pages[j]['quire']}"
        where = f"results/t294.md:{line}"
        equal(f"quire {qa}->{qb} pages", f"{a} {qa} {b} {qb}", ours, False, where)
        equal(f"quire {qa}->{qb} foot (first 8 words)", their_foot,
              " ".join(foot(pages[i], REVIEWED)[:8]), False, where)
        equal(f"quire {qa}->{qb} opening", their_first,
              " ".join(opening(pages[j], REVIEWED)), False, where)
    for key, theirs in (("quire pairs", 17), ("quire exact", 0), ("quire one-edit", 0),
                        ("next pairs", 225), ("next exact", 5), ("next one-edit", 25)):
        equal("F296 " + key, theirs, values[key], True, "findings.csv:297")
    for key, theirs in (("random pairs", 4457), ("random exact", 45), ("random one-edit", 286),
                        ("random exact rate", 1.0), ("random one-edit rate", 6.4)):
        drawn("F296 " + key, key, theirs, "findings.csv:297", 0.05 if "rate" in key else 0)
    for key, theirs in (("next exact rate", "2.2"), ("next one-edit rate", "11.1")):
        equal("F296 " + key, theirs, f"{values[key]:.1f}", True, "findings.csv:297")
    split = run(dict(REVIEWED, join=False))[4]
    note = "F296 note (T866) drawing markers split: "
    for key, theirs in (("random exact", 50), ("random one-edit", 298), ("next exact", 5),
                        ("next one-edit", 25), ("quire exact", 0), ("quire one-edit", 0)):
        equal(note + key, theirs, split[key], False, "findings.csv:297")
    with open("results/t1311/checks.csv", "w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["name", "T294", "recount", "tolerance", "deciding", "pass", "where"])
        writer.writerows(rows)
    failed = [r for r in rows if r[5] == "no"]
    print("checks", len(rows), "deciding", sum(r[4] == "yes" for r in rows), "failed", len(failed))
    for row in failed:
        print("  failed", *row, sep=" | ")


def unstated():
    base = run(REVIEWED)[4]
    steps = [
        ("Which headers count as pages", "fRos is left out (the pattern wants a folio number)",
         "keep fRos", dict(fros=True)),
        ("Pages with no usable words", "left out", "keep them", dict(textless=True)),
        ("Drawing markers <-> and <~>", "deleted, joining the two words", "split there",
         dict(join=False)),
        ("Words with ?, apostrophe or @NNN;", "dropped before the 3-word cut",
         "keep, rare glyph as one letter", dict(plain_only=False)),
        ("Length of 4", "EVA characters", "count ch, sh and benched gallows as one glyph",
         dict(glyphs=True)),
        ("Order of the 3-word cut and the length filter", "cut first", "filter first",
         dict(filter_first=True)),
        ("Foot pool (stated in the report, not in the task row)", "last P line plus all labels",
         "last P line only", dict(labels=False)),
        ("Random draws that hit the page or its successor", "dropped", "drawn again",
         dict(redraw=True)),
        ("Comma (uncertain space)", "a space", "no space", dict(comma_join=True)),
        ("Title lines (Pt) as paragraph text", "included", "left out", dict(titles=False)),
        ("Random seed", "1", str(SEED), dict(seed=SEED)),
    ]
    with open("results/t1311/unstated.csv", "w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["step", "T294 code", "other reading"] + ["code: " + k for k in COUNTS]
                        + ["other: " + k for k in COUNTS])
        for step, theirs, other, change in steps:
            got = run(dict(REVIEWED, **change))[4]
            writer.writerow([step, theirs, other] + [base[k] for k in COUNTS]
                            + [got[k] for k in COUNTS])


def main():
    if sys.argv[1:] == ["blind"]:
        report(BLIND)
        return
    checks(*report(REVIEWED))
    unstated()


if __name__ == "__main__":
    main()
