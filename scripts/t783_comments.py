"""Compare the archived star and plant assignments across cached IVTFF editions."""
import csv
from collections import Counter, defaultdict
import hashlib
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t781_stars as ref

RESULTS = Path(__file__).resolve().parents[1]/"results"
OUT = RESULTS/"t783"
ZL = ("1b", "1c", "1r", "2b", "3a", "3b")
STAR = re.compile(r"\b(?:light|dark|lightish|darkish) star\b", re.I)
PLANT = re.compile(r"^#\s*Plant ID:\s*(.*)", re.I)
P = re.compile(r"^<(f\w+\.\d+),[@+*=&~/!]?P\w?>\s*(.*)")
HEADER = re.compile(r"^<(f\w+)>\s+<!(.*)>")
FIELDS = re.compile(r"\b(?:stars?|points?|dotted|dots?|plants?|arum|scabiosa)\b", re.I)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def save(name, columns, rows):
    with (OUT/name).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(columns.split())
        w.writerows(rows)


def sources(dl):
    index = {}
    earlier = (RESULTS/"t748/sources.md").read_text()
    for code, day, file, url, sha in re.findall(
            r"^\| (\w+) \| ([\d-]+) \| \[([^]]+)\]\(([^)]+)\) \| " + chr(96) + r"([a-f0-9]+)", earlier, re.M):
        if code in ZL:
            index[code] = (dl/"t748_zl"/file, day, "2026-12-22", url, sha)
    current = (RESULTS/"t442/sources.md").read_text()
    for file, url, sha in re.findall(r"^\| (\w[^ ]+\.txt).*? \| (https://\S+) \| [\d,]+ \| ([a-f0-9]+) \|", current, re.M):
        key = "3b" if file == "ZL3b-n.txt" else file[:-4]
        path = dl/"ivtff"/file
        date = re.search(r"(?im)^# .*?version .+? of ([^\r\n]+)", path.read_text(errors="replace"))
        index[key] = (path, date[1] if date else "undated header", "2026-12-21", url, sha)
    files = set((dl/"t748_zl").glob("ZL*.txt")) | set((dl/"ivtff").glob("*.txt"))
    check(files == {v[0] for v in index.values()} and len(index) == 13, "source coverage")
    for name, (path, _, _, _, sha) in index.items():
        check(hashlib.sha256(path.read_bytes()).hexdigest() == sha, "checksum "+name)
    return {k: index[k] for k in (*ZL, *sorted(set(index)-set(ZL)))}


def parse(lines, direct):
    page, active, note = None, False, None
    stars, plants, issues = {}, {}, []
    first, pending, at_start = set(), [], True
    for i, s in enumerate(lines):
        h = HEADER.match(s)
        if h:
            if pending:
                issues.append((page, "unused at page end", pending[-1][0], pending[-1][1]))
            at_start = True
            page, tags = h[1], dict(re.findall(r"\$(\w)=(\w)", h[2]))
            active = tags.get("Q") == "T" and tags.get("I") == "S" and page not in ref.NO_MATCH
            pending = []
            continue
        if m := PLANT.match(s):
            check(page is not None and page not in plants, "duplicate plant "+str(page))
            note = m[1]
            if page in ("f15v", "f17v", "f42r") and i+1 < len(lines) and lines[i+1].startswith("#"):
                note += " "+lines[i+1][1:].strip()
            plants[page] = " ".join(note.split())
        if not active:
            continue
        if s.startswith("#") and STAR.search(s):
            if pending:
                issues.append((page, "superseded", pending[-1][0], pending[-1][1]))
            pending = [(i+1, " ".join(s[1:].lower().split()))]
        if not (m := P.match(s)):
            continue
        key = m[1]
        check(key.split(".")[0] == page, "folio "+key)
        start = "<%>" in m[2] if direct else at_start
        at_start = "<$>" in m[2]
        if not start:
            if pending:
                issues.append((key, "before continuation", pending[-1][0], pending[-1][1]))
            continue
        if page in first and pending:
            check(key not in stars, "duplicate locus "+key)
            stars[key] = pending[-1][1]
        first.add(page)
        pending = []
    if pending:
        issues.append((page, "unused at file end", pending[-1][0], pending[-1][1]))
    return stars, plants, issues


def failed_gates(lines):
    immediate, discard = set(), set()
    seen, pending, active = set(), False, False
    for line in lines:
        if h := HEADER.match(line):
            pg = h[1]
            active = "$Q=T" in line and "$I=S" in line and pg not in ref.NO_MATCH
            pending = False
        if not active:
            continue
        if line.startswith("#") and STAR.search(line):
            pending = True
        if m := P.match(line):
            if pending and pg in seen:
                immediate.add(m[1])
                if "<%>" in m[2]:
                    discard.add(m[1])
            pending = False
            seen.add(pg)
    return immediate, discard


def design(notes):
    n, dotted = Counter(), Counter()
    result = {"points": {}, "dot": {}}
    for key, note in notes.items():
        pg = key.split(".")[0]
        n[pg] += 1
        if "dotted" in note and "dark" not in note:
            dotted[pg] += 1
        if m := re.search(r"(?:^|\s)([78]) points?\b", note):
            result["points"][key] = m[1]
    for key, note in notes.items():
        pg = key.split(".")[0]
        if 5*dotted[pg] >= 2*n[pg] and "dark" not in note:
            result["dot"][key] = "dotted" if "dotted" in note else "undotted"
    return result


def pairs():
    table = (RESULTS/"t782/tables.md").read_text()
    rows = []
    for heading, scored in (("pairs", True), ("post hoc, pairs under 4 pages apart", False)):
        block = table.split("## ZL3b: "+heading, 1)[1].split("\n##", 1)[0]
        items = re.findall(r"^\| ([a-z ]+) \| (f\w+) (f\w+) \|", block, re.M)
        rows.extend((g, a, b, scored) for g, a, b in items)
    check(len(set(rows)) == len(rows) == 18 and sum(r[3] for r in rows) == 14, "pair inventory")
    return rows


def supports(group, page, note, literal=False):
    term = "primulaceon" if group == "primula" else group
    if page == "f27r" and group == "arum" and not literal:
        term = "asarium"
    words = " ".join(note.lower().replace("[", "").replace("]", "").split())
    return bool(re.search(r"\b"+term+r"\b", words))


def pair_state(row, plants, literal=False):
    group, a, b, _ = row
    if not plants.get(a) or not plants.get(b):
        return "drop"
    return "same" if all(supports(group, pg, plants[pg], literal) for pg in (a, b)) else "changed"


def above(changes, total):
    return 20*changes > total


def fixture(fault):
    lines = ["<f1r> <! $Q=T $I=S>", "# Light star, 8 points", "<f1r.1,@P0> <%>a<$>",
             "# Light star, dotted, 7/8 points", "<f1r.2,+P0> <%>a<$>",
             "# Light star, 7 points", "<f1r.3,+P0> <%>b"]
    notes = parse(lines, True)[0]
    check(notes == parse(lines, False)[0] and len(notes) == 2, "fixture alignment")
    if fault == "ambiguous":
        notes["f1r.2"] = "light star, dotted, 8 points"
    check(design(notes) == {"points": {"f1r.3": "7"}, "dot": {"f1r.2": "dotted", "f1r.3": "undotted"}},
          "ambiguous points")
    row = ("arum", "f27r", "f42r", True)
    names = {"f27r": "Asarium Europeum", "f42r": "Arum"}
    check(pair_state(row, names) == "same" and pair_state(row, names, fault != "literal") == "changed",
          "literal support")
    check(pair_state(row, {}) == "drop" and not above(1, 19 if fault == "threshold" else 20)
          and above(1, 19), "strict threshold")


def first(predicate):
    return next((k for k in ZL if predicate(k)), "absent")


def audit(dl, fault):
    fixture(fault)
    src = sources(dl)
    records, marks, classes, issues, inventory = {}, {}, {}, [], []
    for code, (path, date, fetched, url, sha) in src.items():
        raw = path.read_text(errors="replace")
        lines = raw.splitlines()
        entries, plants, errors = parse(lines, code != "1b")
        records[code], marks[code], classes[code] = entries, plants, design(entries)
        issues.extend((code, *e) for e in errors)
        other = sum(bool(FIELDS.search(s)) for s in lines if s.startswith("#"))
        inline = sum(bool(FIELDS.search(s)) for s in re.findall(r"<!([^>]*)>", raw))
        check(code in ZL or not (inline or other), "inspect other comments "+code)
        inventory.append((code, path.name, date, fetched, url, sha, other, inline, len(entries), len(plants)))
    original = ref.paragraphs(src["3b"][0])
    expected = {p["loci"][0]: p["star"] for p in original}
    original_lines = src["3b"][0].read_text().splitlines()
    fallback = parse(original_lines, False)[0]
    immediate, discard = failed_gates(original_lines)
    check((len(immediate), len(discard)) == (242, 223), "failed alignment gates")
    if fallback != expected:
        print("offsets", sorted(set(fallback)^set(expected))[:20])
    if fault == "alignment":
        fallback.pop(next(iter(fallback)))
    check(fallback == expected == records["3b"] and len(expected) == len(original), "3b alignment")
    for kind, labels in (("points", ("8", "7")), ("dot", ("undotted", "dotted"))):
        direct = {p["loci"][0]: labels[v] for p, v in ref.design(original, kind)}
        check(direct == classes["3b"][kind] and len(direct) == ref.UNITS[kind]["paragraphs"], kind)
    pairlist = pairs()
    check(all(pair_state(row, marks["3b"]) == "same" for row in pairlist), "reference notes")
    save("sources.csv", "id file version_date acquired url sha256 keyword_comments inline_hits star_records plant_notes", inventory)
    save("alignment.csv", "edition position reason source_line comment", issues)
    save("gate.csv", "method records missing extra", [(method, len(x), len(set(expected)-set(x)),
         len(set(x)-set(expected))) for method, x in (("immediate", immediate), ("discard", discard),
                                                    ("ends", fallback), ("marked", records["3b"]))])
    rows, notes, comparisons = [], [], []
    for kind in ("points", "dot"):
        base = classes["3b"][kind]
        for key, value in base.items():
            vals = [classes[c][kind].get(key, "drop") for c in ZL]
            rows.append((kind, key, value, first(lambda c: key in records[c]),
                         first(lambda c: classes[c][kind].get(key) == value), *vals,
                         " ".join(c for c, v in zip(ZL, vals) if v != value) or "none"))
        for c in ZL:
            current = classes[c][kind]
            for key in base:
                note = records[c].get(key, "")
                why = ("missing start or comment" if not note else "ineligible" if key not in current
                       else "same" if current[key] == base[key] else "changed")
                notes.append((kind, key, c, current.get(key, "drop"), why, int(note == expected[key]), note))
            n = sum(k in current and current[k] != v for k, v in base.items())
            comparisons.append((kind, c, len(base), n, len(set(base)-set(current)), len(set(current)-set(base))))
    save("stars.csv", "field locus reference first_record first_class "+" ".join(ZL)+" differ", rows)
    save("star_notes.csv", "field locus edition value status same_note comment", notes)
    rows, details = [], []
    for r in pairlist:
        group, a, b, scored = r
        states = [pair_state(r, marks[c]) for c in ZL]
        literal = [pair_state(r, marks[c], True) for c in ZL]
        rows.append((group, a, b, int(scored), first(lambda c: a in marks[c] and b in marks[c]),
                     first(lambda c: pair_state(r, marks[c]) == "same"), *states,
                     " ".join(c for c, s in zip(ZL, states) if s != "same") or "none",
                     " ".join(c for c, s in zip(ZL, literal) if s != "same") or "none"))
    for pg in sorted({p for row in pairlist for p in row[1:3]}):
        for c in ZL:
            val = marks[c].get(pg, "")
            details.append((pg, c, first(lambda k: pg in marks[k]), int(val == marks["3b"][pg]), val))
    save("pairs.csv", "group left right scored first_records first_class "+" ".join(ZL)+" differ unsupported", rows)
    save("plant_notes.csv", "folio edition first_record same_note comment", details)
    for kind, subset in (("scored", [r for r in pairlist if r[3]]), ("candidates", pairlist)):
        for c in ZL:
            cnt = Counter(pair_state(r, marks[c]) for r in subset)
            comparisons.append((kind, c, len(subset), cnt["changed"], cnt["drop"], 0))
    save("flags.csv", "edition test unit reason", [
        (c, "scored" if r[3] else "nearby", f"{r[1]} {r[2]}", "literal "+r[0]+" unsupported")
        for c in ZL for r in pairlist if pair_state(r, marks[c], True) != "same"
    ] + [(c, kind, "aggregate", "above 5% changed or missing") for kind, c, total, n, drop, _ in comparisons
         if kind != "candidates" and above(n+drop, total)])
    save("coverage.csv", "file points_lost dots_lost scored_lost candidates_lost status",
         [(c, len(classes["3b"]["points"]), len(classes["3b"]["dot"]), sum(r[3] for r in pairlist),
           len(pairlist), "no record type") for c in src if c not in ZL])
    lines = ["# Comment stability by edition", "", "| Test | Edition | Units | Same | Changed | Dropped | New | Above 5% |",
             "|---|---|---:|---:|---:|---:|---:|---|"]
    for kind, c, total, n, drop, added in comparisons:
        status = "beside" if kind == "candidates" else "yes" if above(n+drop, total) else "no"
        lines.append(f"| {kind} | {c} | {total} | {total-n-drop} | {n} | {drop} | {added} | {status} |")
    lines += ["", "New star units fall outside the frozen denominator. Plant pairs are fixed.",
              "The seven other files contain neither field. With no source values, each would lose all units.",
              "They are excluded from the comparison. See [source coverage](sources.csv)."]
    (OUT/"tables.md").write_text("\n".join(lines)+"\n")
    print("\n".join(lines))
    print("Alignment log rows", len(issues))


if __name__ == "__main__":
    audit(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "")
