"""T809. Count links without running a score. See results/t809/README.md."""
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t809_slots import Text, REASONS, compare, fixtures, require, units

FIELDS = ("native emitted false lost lost_excluded lost_retained false_unreadable false_numeric "
          "false_mixed false_other lost_unreadable lost_numeric lost_mixed lost_other "
          "new_selection multiple apostrophe blocked_unknown unknown_kept unknown_false all_kept").split()
SHORT = "emitted native false lost lost_retained blocked_unknown".split()
INDEPENDENT = {"space": "space", "gap": "gap", "break": "break-para", "T806": "touch",
               "T790-pairs": "pair", "T790-triples": "triple"}


def write(path, fields, records):
    with path.open("w", newline="", encoding="utf8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(records)


def percent(x, y):
    return f"{100*x/y:.4f}" if y else ""


def rates(c):
    n = c["emitted"]
    flag = "+".join(kind for kind in ("false", "lost") if n and 20*c[kind] > n)
    return [percent(c["false"], n), percent(c["lost"], n), percent(c["lost"], c["native"]),
            flag if n else "unscored"]


def frame(rows, scope):
    if scope in ("AB", "all-P"):
        return rows
    if scope == "A-1":
        return [r for r in rows if r.language == "A" and r.hand and r.hand != "1"]
    if scope.startswith("hand"):
        return [r for r in rows if r.hand == scope[-1]]
    if len(scope) == 2:
        return [r for r in rows if r.language == scope[0] and r.hand == scope[1]]
    return [r for r in rows if r.language == scope]


def sample(text, scope, selection):
    rows = frame(text.rows, scope)
    if selection == "phrase":
        lengths = Counter()
        for r, ids, _ in text.lines(rows, False):
            lengths[r.page] += len(ids)
        rows = [r for r in rows if r.quire != "T" and lengths[r.page] >= 40]
    elif selection.endswith("-pages"):
        kind = selection[:-6]
        keep = set()
        for row, ids, gaps in text.lines(rows, False):
            if kind == "gap" and gaps:
                keep.add(row.page)
        if kind != "gap":
            pages = {i: row.page for row in rows for i in row.slots}
            keep = {pages[a] for a, b in units(text, rows, False, kind)}
        rows = [row for row in rows if row.page in keep]
    elif selection == "later":
        rows = [r for i, r in enumerate(rows) if i and rows[i-1].page == r.page and not r.start]
    return rows


def sets():
    standard = ["A", "B", "AB"]
    for mode in ["plain", "braceless", "fused-gap", "join", "rare", "written", "long"]:
        for scope in standard:
            kinds = ["pair", "break-page", "break-start", "break-para"]
            if mode != "fused-gap":
                kinds += ["space", "gap"]
            if mode in ("plain", "braceless"):
                kinds += ["triple", "four"]
            if mode == "plain":
                kinds += ["stroke", "touch", "no-open", "space-long", "long-right", "far1",
                          "junction-mid", "junction-last", "junction-plast", "plume",
                          "triple-space", "common", "top30", "break-four", "break-unmarked", "gap-unmarked"]
            elif mode == "braceless":
                kinds += ["break-trim", "break-longpage", "far2", "literal-clear", "literal-doubtful"]
                kinds += ["pos-" + g for g in ("first", "2", "3", "4", "5", "6", "last")]
            elif mode == "written":
                kinds += ["marked-first", "marked-later"]
            yield mode, scope, "all", kinds
    for scope in standard + ["hand1", "hand2", "hand3", "hand4", "hand5", "A-1"]:
        yield "plain", scope, "gap-pages", ["space", "break-para"]
        yield "plain", scope, "break-para-pages", ["space"]
    for kind in ("gap-unmarked", "break-unmarked"):
        yield "plain", "AB", kind+"-pages", ["space-unmarked"]
    for scope in ["A", "B", "all-P"]:
        yield "layout", scope, "all", ["break-clean", "break-clean2", "clean-mid", "pair", "break-page", "break-para"]
    yield "plain", "AB", "matched", ["plume-all", "plume-lang", "plume-q", "plume-page"]
    for scope in standard:
        yield "plain", scope, "phrase", ["pair", "triple"]
    for scope in ["A1", "A-1", "B2", "B3", "B5", "A3", "A5"]:
        yield "plain", scope, "all", ["pair"]
    for scope in ["hand1", "hand2", "hand3", "hand4", "hand5", "A-1"]:
        yield "plain", scope, "all", ["space", "gap", "break-para", "gap-unmarked", "break-unmarked"]
    yield "plain", "B", "later", ["triple", "one-off", "rare-word"]
    yield "plain", "B", "all", ["one-off", "rare-word"]


def verify(counts, records):
    def anchor(key, expected):
        got = counts[key]["emitted"]
        require(got == expected, f"Frozen count {key} {got} vs {expected}")

    for row in records:
        reading, lang, name = row["reading"], row["language"], row["unit"]
        selection = "phrase" if name.startswith("T790") else "all"
        key = (reading, "plain", lang, selection, INDEPENDENT[name])
        observed = [counts[key][f] for f in SHORT]
        expected = list(map(int, list(row.values())[3:]))
        require(observed == expected, f"Independent counts {key} {observed} vs {expected}")
    require(len({tuple(r.values())[:3] for r in records}) == 24, "incomplete independent table")
    for reading, slots, hapax in (("ZL3b", (8087, 9425, 17512), 1261), ("IT2a", (7974, 9373, 17347), 1290)):
        for lang, count in zip(("A", "B", "AB"), slots):
            anchor((reading, "plain", lang, "phrase", "triple"), count)
        anchor((reading, "plain", "B", "later", "one-off"), hapax)
    for reading, space, brk in (("ZL3b", 9476, 1348), ("IT2a", 9521, 1279)):
        anchor((reading, "plain", "AB", "gap-pages", "space"), space)
        anchor((reading, "plain", "AB", "gap-pages", "break-para"), brk)
    for reading, total, false in [("ZL3b", 29055, 964), ("IT2a", 29288, 442)]:
        key = reading, "long", "AB", "all", "pair"
        anchor(key, total)
        require(counts[key]["false"] == false, "single glyph filter shifted")
    for lang, n in [("A", 793), ("B", 1614)]:
        anchor(("ZL3b", "braceless", lang, "all", "literal-doubtful"), n)
    for lang, positions in [("A", (1550, 1425, 1271, 1087, 897, 1931, 1514)),
                            ("B", (2452, 2405, 2325, 2206, 2061, 6684, 2439))]:
        for label, n in zip("first 2 3 4 5 6 last".split(), positions):
            anchor(("ZL3b", "braceless", lang, "all", "pos-"+label), n)
    anchor(("ZL3b", "braceless", "B", "all", "break-trim"), 1681)
    for reading, layout, stroke, plume, marked in [
            ("ZL3b", (2273, 2266, 17336), 29183, (9691, 9056, 5623, 1218), (5745, 22908)),
            ("IT2a", (2487, 2481, 17732), 28868, (9661, 8970, 5668, 1295), (5881, 22785))]:
        for kind, n in zip(("break-clean", "break-clean2", "clean-mid"), layout):
            anchor((reading, "layout", "all-P", "all", kind), n)
        anchor((reading, "plain", "AB", "all", "stroke"), stroke)
        for label, n in zip(("all", "lang", "q", "page"), plume):
            anchor((reading, "plain", "AB", "matched", "plume-"+label), n)
        for label, n in zip(("first", "later"), marked):
            anchor((reading, "written", "AB", "all", "marked-"+label), n)
    for lang, pair, page, cell in (("A", 9675, 1443, 9637), ("B", 20572, 2385, 20530)):
        anchor(("ZL3b", "braceless", lang, "all", "pair"), pair)
        anchor(("ZL3b", "braceless", lang, "all", "break-page"), page)
        anchor(("ZL3b", "plain", lang, "all", "pair"), cell)


def run(repo, out, independent):
    counts = {}
    examples, denominators, digests = {}, {}, []
    for name in ("ZL3b", "IT2a"):
        file = repo/"voynich_20261028/data"/(name+"-n.txt")
        digests.append([name, sha256(file.read_bytes()).hexdigest()])
        raw = file.read_text(encoding="utf8").splitlines()
        cache = {}
        for mode, scope, selection, kinds in sets():
            if mode not in cache:
                cache[mode] = Text(raw, mode)
            text = cache[mode]
            rows = sample(text, scope, selection)
            n = Counter(text.excluded.get(w, "kept") for r in rows for w in r.slots)
            denominators[name, mode, scope, selection] = [
                name, mode, scope, selection, len({r.page for r in rows}),
                len(rows), n.total(), n["kept"], *[n[s] for s in REASONS]]
            for kind in kinds:
                key = name, mode, scope, selection, kind
                counts[key], examples[key] = compare(text, rows, kind)
        print(name, "unit counts ready", flush=True)
    with independent.open() as f:
        verify(counts, list(csv.DictReader(f)))
    write(out/"sources.csv", ["reading", "sha256"], digests)
    head = "reading parser scope selection".split()
    write(out/"slots.csv", head + ["pages", "lines", "native", "retained", *REASONS], denominators.values())
    head += ["unit", "boundary"]
    rates_header = "false_pct lost_pct loss_native_pct above5".split()
    rows = []
    for key, c in sorted(counts.items()):
        boundary = "across" if key[-1].startswith("break-") else "within"
        rows.append([*key, boundary, *[c[f] for f in FIELDS], *rates(c), examples[key]])
    write(out/"units.csv", head + FIELDS + rates_header + ["examples"], rows)
    print("Independent controls and frozen counts passed")


if __name__ == "__main__":
    fixtures("--mutate=barrier" in sys.argv)
    require(rates(Counter(emitted=20, false=1, lost=2))[-1] == "lost", "strict threshold")
    run(*map(Path, sys.argv[1:4]))
