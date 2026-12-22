"""Freeze the inputs and test the disputed word division census."""
import argparse
import csv
from hashlib import sha256
from io import StringIO
from itertools import accumulate
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t442_load
import t442a_survey as survey
from t950_gate import FIELDS, plain, require, unique

V = survey.V
OUT = HERE.parent / "results/t954"
REF = OUT.parent / "t442"
EXPECTED = {
    "ZL3b-n.txt": (226, 5225, 4119, 206, 35036, (114, 11337), (82, 23149), (10, 550),
                    752, 616, 740, 736, 2460, 130, 124),
    "GC2a-n.txt": (225, 5219, 4119, 206, 36663, (114, 11575), (82, 24537), (10, 551),
                    0, 0, 780, 771, 2242, 46, 276),
    "RF1b-er.txt": (226, 5225, 4119, 206, 34620, (114, 11081), (82, 23001), (10, 538),
                     752, 616, 260, 0, 591, 70, 0),
}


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


def pooled():
    block = (REF / "t442b_map.md").read_text().split("### GC (GC2a-n.txt)", 1)[1].split("\n\nFSG", 1)[0]
    published = {}
    for unit, tail in re.findall(r"^\| \x60([^\x60]+)\x60 \| (.*)$", block, re.M):
        _, value, _, use, *_ = tail.split(" | ")
        require(unit not in published and use in ("yes", "no"), "pooled columns")
        published[unit] = value if use == "yes" else "?"
    table = t442_load.tables()["GC"]
    require(table == published and sum(v != "?" for v in table.values()) == 54, "pooled table")
    return table


def cuts(row, words):
    offsets = accumulate(map(len, words[:-1]))
    seps = row["seps"][1:]
    require(len(seps) == len(words) - 1 and all(s in (".", ",") for s in seps), "separator")
    return dict(zip(offsets, seps))


def compare(zl, gc, rf, table, invert=False):
    rows = (zl, gc, rf)
    if None in rows:
        return "missing", [], []
    if any(re.search(r"<[-~]>", V.clean_text(r["raw"])) for r in rows):
        return "drawing", [], []
    words = [[V.eva_word(t, table) if i == 1 else "".join(t) for t in r["toks"]]
             for i, r in enumerate(rows)]
    if not all(seq and all(map(plain, seq)) for seq in words):
        return "nonplain", [], []
    if len({"".join(seq).lower() for seq in words}) != 1:
        return "different", [], []
    z, g, f = (cuts(r, seq) for r, seq in zip(rows, words))
    widths = [len(table[u]) for t in gc["toks"] for u in t]
    valid = set(accumulate(widths[:-1]))
    disputed = z.keys() ^ g.keys()
    sites = []
    for offset in sorted(valid & disputed):
        source, sep = ("ZL", z[offset]) if offset in z else ("GC", g[offset])
        joined = (offset not in f) != invert
        sites.append((offset, source, sep, f.get(offset, ""), int(joined)))
    return "eligible", sites, sorted(disputed - valid)


def verdict(z, g):
    if min(z[1], g[1]) < 50:
        return "untestable"
    return ("refuted", "undecided", "supported")[sum(3 * j >= 2 * n for j, n in (z, g))]


def toy(raw):
    toks, seps, *_ = V.tokens(raw)
    return dict(page="f1r", num=1, ltype="P0", raw=raw, toks=toks, seps=seps)


def fixtures(table, invert=False):
    def run(z, g, f, flip=False):
        return compare(toy(z), toy(g), toy(f), table, flip)

    require(run("a.oa", "ao,a", "aoa", invert) ==
            ("eligible", [(1, "ZL", ".", "", 1), (2, "GC", ",", "", 1)], []), "all join")
    require(run("A,oa", "ao.a", "a,oa") ==
            ("eligible", [(1, "ZL", ",", ",", 0), (2, "GC", ".", "", 1)], []), "follow ZL")
    require(run("c.h.a", "1a", "ch.a") ==
            ("eligible", [(2, "ZL", ".", ".", 0)], [1]), "expanded unit")
    require(run("a.o", "a,o", "ao") == ("eligible", [], []), "shared cut")
    require(run("ao", "ao", "a.o") == ("eligible", [], []), "RF-only cut")
    for z, g, f, reason in [
        ("a<->o", "ao", "ao", "drawing"), ("ao", "a<~>o", "ao", "drawing"),
        ("ao", "ao", "ao<->", "drawing"), ("a@123;o", "ao", "ao", "nonplain"),
        ("ao", "a@123;o", "ao", "nonplain"), ("ao", "ao", "?", "nonplain"),
        ("ao", "ao", "", "nonplain"), ("ao", "ao", "aa", "different"),
    ]:
        require(run(z, g, f) == (reason, [], []), (z, g, f))
    require(compare(None, toy("ao"), toy("ao"), table) == ("missing", [], []), "missing")
    try:
        unique([toy("aa"), toy("ao")])
    except ValueError as err:
        require(str(err) == "duplicate P key", "duplicate control")
    else:
        raise ValueError("duplicate accepted")
    for z, g, call in [((49, 49), (50, 50), "untestable"), ((50, 50), (49, 49), "untestable"),
                       ((34, 50), (34, 51), "supported"), ((33, 50), (33, 51), "refuted"),
                       ((34, 51), (33, 51), "undecided"), ((0, 50), (50, 50), "undecided")]:
        require(verdict(z, g) == call, ("threshold", z, g))


def gate(dl, verify=True):
    table = pooled()
    fixtures(table)
    try:
        fixtures(table, True)
    except ValueError as err:
        require(str(err) == "all join", "wrong inversion failure")
    else:
        raise ValueError("missed inversion")
    manifest = (REF / "sources.md").read_text().splitlines()
    indexes, inventory = [], []
    for name, expected in EXPECTED.items():
        path = dl / "ivtff" / name
        digest = sha256(path.read_bytes()).hexdigest()
        require([s.split("|")[-2].strip() for s in manifest if s.startswith("| " + name + " ")]
                == [digest], "source " + name)
        meta, rows = V.read(path)
        c = survey.coverage(meta, rows)
        actual = tuple(c[k] for k in FIELDS)
        require(actual == expected, "inventory " + name)
        indexes.append(unique(rows))
        inventory.append((name, digest, *actual))
    r = survey.against(indexes[0], indexes[2], True)
    baseline = (r["common"], format(r["ntok"], ".3f"), r["wordn"], format(r["word"], ".3f"))
    require(baseline == (4119, "0.732", 24507, "0.933"), "T442a reproduction")
    save("inventory", "file sha256 " + " ".join(FIELDS), inventory, verify)
    save("gate", "common equal_counts words word_identity gc_entries gc_used fixtures inversion",
         [(*baseline, len(table), sum(v != "?" for v in table.values()), "pass", "caught")], verify)
    return indexes, table


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dl", type=Path)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--mutate", choices=["invert"])
    args = parser.parse_args()
    if args.mutate:
        fixtures(pooled(), True)
    gate(args.dl, args.verify)
    print("Gate passed")
