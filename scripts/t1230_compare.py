"""Rederive every number T783 states from the replayed files and print a comparison table."""
import csv
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT/"results/t783"
NEW = ROOT/"results/t1230/replay"
FILES = ("sources.csv", "alignment.csv", "gate.csv", "stars.csv", "star_notes.csv", "pairs.csv",
         "plant_notes.csv", "flags.csv", "coverage.csv", "tables.md")
ZL = ("1b", "1c", "1r", "2b", "3a", "3b")


def rows(name):
    with (NEW/name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def table():
    cells = (line.strip("| ").split(" | ") for line in (NEW/"tables.md").read_text().splitlines()
             if line.startswith(("| points", "| dot", "| scored", "| candidates")))
    return {(c[0], c[1]): dict(zip(("units", "same", "changed", "dropped", "new"), map(int, c[2:7])),
                               above=c[7]) for c in cells}


def main():
    tables, stars, pairs, notes = table(), rows("stars.csv"), rows("pairs.csv"), rows("plant_notes.csv")
    gate = {r["method"]: (int(r["records"]), int(r["missing"]), int(r["extra"])) for r in rows("gate.csv")}
    sources, flags = rows("sources.csv"), rows("flags.csv")
    scored = [r for r in pairs if r["scored"] == "1"]
    out = []

    def add(where, claim, stated, replayed):
        out.append((where, claim, stated, replayed, "yes" if str(stated) == str(replayed) else "NO"))

    def lost(kind):
        return ", ".join(str(tables[kind, c]["changed"]+tables[kind, c]["dropped"]) for c in ZL)

    def missing(kind, edition):
        return {r["locus"] for r in stars if r["field"] == kind and r[edition] != r["reference"]}

    add("README:5", "editions above the 5% rule, over points, dots and scored pairs", 0,
        sum(v["above"] == "yes" for v in tables.values()) + sum(r["unit"] == "aggregate" for r in flags))
    add("README:5-6", "matched star units that change class", 0,
        sum(v["changed"] for (kind, _), v in tables.items() if kind in ("points", "dot")))
    add("README:6-7", "scored pairs not 'same' in any edition", 0,
        sum(any(r[c] != "same" for c in ZL) for r in scored))
    for line, kind, stated in (("README:12-17", "points", "5, 4, 4, 0, 0, 0"),
                               ("README:12-17", "dot", "5, 4, 4, 0, 0, 0"),
                               ("README:12-17", "scored", "0, 0, 0, 0, 0, 0")):
        add(line, f"{kind} units lost in 1b, 1c, 1r, 2b, 3a, 3b", stated, lost(kind))
    for kind, total in (("points", 214), ("dot", 191), ("scored", 14)):
        add("README:10", f"{kind} denominator", total, tables[kind, "3b"]["units"])
    add("README:21", "editions where points and dots miss different keys", 0,
        sum(missing("points", c) != missing("dot", c) for c in ZL))
    for locus, edition in (("f107r.34", "1c"), ("f105r.11", "2b"), ("f112r.42", "2b"),
                           ("f112v.45", "2b"), ("f114v.8", "2b")):
        add("README:22-23", f"first edition matching at {locus}", edition,
            " / ".join(sorted({r["first_class"] for r in stars if r["locus"] == locus})))
    add("README:33", "scored pairs", 14, len(scored))
    add("README:33", "scored groups", 9, len({r["group"] for r in scored}))
    add("README:33", "candidate pairs", 18, len(pairs))
    add("README:34", "candidate groups", 10, len({r["group"] for r in pairs}))
    for line, page, words in ((40, "f27r", "Asarium Europeum"), (41, "f28r", "Arum or Arisarum"),
                              (42, "f42r", "Tropical Arum sagittarium")):
        add(f"README:{line}", f"editions whose {page} note has '{words}'", 6,
            sum(words in r["comment"] for r in notes if r["folio"] == page))
    arum = [r for r in pairs if r["group"] == "arum"]
    add("README:44-47", "scored arum pairs", 2, sum(r["scored"] == "1" for r in arum))
    for left, right, stated in (("f27r", "f42r", " ".join(ZL)), ("f27r", "f28r", " ".join(ZL)),
                                ("f28r", "f42r", "none")):
        add("README:44-47", f"editions without literal support, {left}-{right}", stated,
            next(r["unsupported"] for r in arum if (r["left"], r["right"]) == (left, right)))
    add("README:55-56", "end-mark reconstruction: records, missing, extra", (233, 0, 0), gate["ends"])
    other = [r for r in sources if r["id"] not in ZL]
    add("README:63", "other IVTFF files", 7, len(other))
    add("README:63-64", "of those, star, plant or keyword records", 0,
        sum(int(r[k]) for r in other for k in ("keyword_comments", "inline_hits", "star_records",
                                              "plant_notes")))
    add("README:61-62", "source files listed with a checked SHA-256", 13, len(sources))
    add("plan.md:12", "nearby pairs added to the candidates", 4, len(pairs)-len(scored))
    add("plan.md:54-55", "first gate: comment to next P locus, records", 242, gate["immediate"][0])
    add("plan.md:55", "T781 records", 233, gate["marked"][0])
    add("plan.md:55-56", "comments before a continuation (first minus second gate)", 19,
        gate["immediate"][0]-gate["discard"][0])
    add("plan.md:56", "second gate records", 223, gate["discard"][0])
    add("plan.md:57-58", "f103r.42 comment falls before a continuation in 3b", True,
        any((r["edition"], r["position"], r["reason"]) == ("3b", "f103r.42", "before continuation")
            for r in rows("alignment.csv")))
    add("plan.md:57-58", "f103r.43 carries a star record", True,
        any(r["locus"] == "f103r.43" for r in stars))
    add("F878", "points units lost per edition, of 214", "5, 4, 4, 0, 0, 0 of 214",
        f"{lost('points')} of {tables['points', '3b']['units']}")
    add("F878", "dot units lost per edition, of 191", "5, 4, 4, 0, 0, 0 of 191",
        f"{lost('dot')} of {tables['dot', '3b']['units']}")
    add("F878", "star starts reproduced in 3b", 233, gate["ends"][0]-gate["ends"][1])
    early = set().union(*(missing("points", c) for c in ("1b", "1c", "1r")))
    add("F878", "star units missing somewhere before 2b", 5, len(early))
    add("F878", "of those, matching in 2b, 3a and 3b", 5,
        len(early-set().union(*(missing("points", c) for c in ("2b", "3a", "3b")))))
    pages = {p for r in scored for p in (r["left"], r["right"])}
    add("F878", "scored-pair endpoint notes that differ from 3b in any edition", 0,
        sum(r["same_note"] != "1" for r in notes if r["folio"] in pages))
    add("F878", "scored pairs keeping assignments back to 1b", 14, sum(r["1b"] == "same" for r in scored))
    add("F878", "scored arum pairs without literal support in every edition", "f27r-f42r",
        " ".join(f"{r['left']}-{r['right']}" for r in arum
                 if r["scored"] == "1" and r["unsupported"] == " ".join(ZL)))

    print("| Stated at | Number | T783 | Replay | Same |\n|---|---|---|---|---|")
    for r in out:
        print("| "+" | ".join(map(str, r))+" |")
    print("\n| File | Bytes | Byte-identical |\n|---|---:|---|")
    same = {f: (OLD/f).read_bytes() == (NEW/f).read_bytes() for f in FILES}
    for f in FILES:
        print(f"| {f} | {(NEW/f).stat().st_size} | {'yes' if same[f] else 'NO'} |")
    listed = dict(reversed(s.split("  ")) for s in (NEW/"texts.sha256").read_text().splitlines())
    stale = [p for p, sha in listed.items() if hashlib.sha256((ROOT/p).read_bytes()).hexdigest() != sha]
    bad = sum(r[4] == "NO" for r in out)
    print(f"\n{len(out)} numbers, {bad} differ; {len(FILES)} files, {sum(not v for v in same.values())} differ; "
          f"{len(listed)} hashes listed, {len(stale)} stale.")
    sys.exit(bool(bad or stale or not all(same.values())))


if __name__ == "__main__":
    main()
