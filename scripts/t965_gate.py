"""Check the file inventories and test relative locators on synthetic records."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
import re
import sys
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t962_gate as ids
from t950_gate import require

OUT = HERE.parent / "results/t965"
RELATIVE = "+*=~&/"
LOCUS = re.compile(r"^<(f\w+)\.([0-9]+),([+*=~&/@!]?)([A-Z]\w?)(?:;.)?>")


def save(stem, header, rows, verify):
    path = OUT / (stem + ".csv")
    buf = StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    data = buf.getvalue().encode()
    if verify:
        require(data == path.read_bytes(), "replay " + stem)
    else:
        path.write_bytes(data)


class Entry(NamedTuple):
    line: int
    page: str
    n: int
    mark: str
    kind: str


def parse(lines):
    return [Entry(i, m[1], int(m[2]), m[3], m[4])
            for i, line in enumerate(lines, 1) if (m := LOCUS.match(line))]


def independent(lines):
    result = []
    for i, line in enumerate(lines, 1):
        if not line.startswith("<"):
            continue
        tag = line[1:].split(">", 1)[0]
        if "." not in tag:
            continue
        key, body = tag.split(",", 1)
        page, n = key.split(".")
        code = body.split(";", 1)[0]
        if code[0].isalpha():
            mark, kind = "", code
        else:
            mark, kind = code[0], code[1:]
        result.append((i, page, int(n), mark, kind))
    return result


def index(rows):
    result = {(r.page, r.n): r for r in rows}
    require(len(result) == len(rows), "duplicate printed address")
    return result


def links(rows, renumber=False):
    if renumber:
        seq = Counter()
        changed = []
        for r in rows:
            seq[r.page] += 1
            changed.append(r._replace(n=seq[r.page]))
        rows = changed
    lookup = index(rows)
    previous = {}
    for r in rows:
        before = previous.get(r.page)
        previous[r.page] = r
        if r.mark and r.mark in RELATIVE:
            target = lookup.get((r.page, r.n - 1))
            status = "no_link" if before is None else "match" if before == target else "wrong"
            yield r, before, target, status


def verdict(fg, cd):
    if not fg[1] or not cd[1]:
        return "undecided"
    return "refuted" if any(100 * misses > n for misses, n in (fg, cd)) else "supported"


def fixtures(renumber=False):
    skip = parse(["<f1r.1,@P0>", "<f1r.3,+P0>"])
    planted = list(links(skip, renumber))
    require(len(planted) == 1 and planted[0][2:] == (None, "wrong"), "skipped target")
    lines = ["<f1r> <! $Q=A $P=A>", "<f1r.1,@P0> a", "# <f1r.2,+P0>", "<f1r.2,+L0>",
             "/ continuation", "<f1r.3,*P0> b", "<f1r.4,=Pt>", "<f1r.5,~L0>",
             "<f1r.6,&Cc>", "<f1r.7,/L0>", "<f1r.8,!Lf>", "<f1r.9,+P0>",
             "<f1r.10,@P0>", "<f1r.11,+P0>", "<fRos.12,+P0>", "<f2r.1,=P0>"]
    rows = parse(lines)
    require(rows == independent(lines) and len(rows) == 13, "fixture locators")
    out = list(links(rows))
    require("".join(r.mark for r, *_ in out) == RELATIVE + "+++=", "relative marks")
    require([t[3] for t in out] == ["match"] * 8 + ["no_link"] * 2, "page reset")
    require(out[1][1].kind == "L0" and out[1][1].line == 4, "intervening label")
    require(out[6][2].mark == "!" and out[7][2].mark == "@", "eligible predecessors")
    require(all(t[1:3] == (None, None) for t in out[-2:]), "absent predecessor")
    reorder = list(links(parse(["<f1v.3,+P0>", "<f1v.1,@L0>", "<f1v.2,+P0>", "<f1v.4,~P0>"])))
    require([(r.n, b.n if b else None, p.n, s) for r, b, p, s in reorder] ==
            [(3, None, 2, "no_link"), (2, 1, 1, "match"), (4, 2, 3, "wrong")], "ordered target")
    require(verdict((1, 100), (2, 200)) == "supported", "inclusive cutoff")
    require(verdict((1, 99), (0, 1)) == verdict((0, 1), (2, 199)) == "refuted", "above cutoff")
    require(verdict((0, 0), (1, 1)) == verdict((1, 1), (0, 0)) == "undecided", "empty")


def gate(dl, verify=True):
    fixtures()
    try:
        fixtures(True)
    except ValueError as err:
        require(str(err) == "skipped target", "wrong mutant failure")
    else:
        raise ValueError("renumbering went undetected")
    manifest = (OUT.parent / "t442/sources.md").read_text().splitlines()
    pages = list(csv.DictReader((ids.OUT / "pages.csv").read_text().splitlines()))
    totals = {r["file"]: int(r["printed"]) for r in
              csv.DictReader((ids.OUT / "summary.csv").read_text().splitlines()) if r["scope"] == "all"}
    data, inventory = {}, []
    for name in ids.EXPECTED:
        path = dl / "ivtff" / (name + "-n.txt")
        digest = sha256(path.read_bytes()).hexdigest()
        require([s.split("|")[-2].strip() for s in manifest if s.startswith("| " + path.name + " ")]
                == [digest], "source " + name)
        lines = path.read_text().splitlines()
        rows = parse(lines)
        require(rows == independent(lines), "locator parser " + name)
        require(len(rows) == totals[name], "file inventory " + name)
        actual = Counter(r.page for r in rows)
        expected = {r["page"]: int(r["printed"]) for r in pages if r["file"] == name}
        require(actual == expected, "page inventory " + name)
        keys = index(rows)
        inventory.append((name, digest, len(actual), len(rows), len(keys), "match"))
        data[name] = rows
    save("gate", "file sha256 pages printed unique_keys parsers", inventory, verify)
    save("controls", "fixtures renumber", [("pass", "caught")], verify)
    return data


def arguments(mutate=False):
    parser = argparse.ArgumentParser()
    parser.add_argument("dl", type=Path)
    parser.add_argument("--verify", action="store_true")
    if mutate:
        parser.add_argument("--mutate", choices=["renumber"])
    return parser.parse_args()


if __name__ == "__main__":
    args = arguments(True)
    if args.mutate:
        fixtures(True)
    gate(args.dl, args.verify)
    print("Gate passed")
