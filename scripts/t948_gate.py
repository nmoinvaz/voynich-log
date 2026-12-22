"""Freeze ZL positions and exercise the historical reader on constructed records."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OPTIONS = tuple(sys.argv[5:])
import t748_marks as old
from t824_gate import require, table

DL = Path(sys.argv[4])
OUT = HERE.parent / "results/t948"
PAGES = {"f49v": 26, "f76r": 9}
EDITIONS = ("E3", "E4", "E5", "E6")


def save(name, header, rows, verify=False):
    path = OUT / (name + ".csv")
    data = table(header, rows)
    if verify or "--verify" in OPTIONS:
        require(data == path.read_bytes(), "replay " + name)
    else:
        path.write_bytes(data)


def modern(rows):
    positions, seen = {}, Counter()
    previous = None
    for r in rows:
        page = r["page"]
        if r["ltype"].startswith("P"):
            seen[page] += 1
        if (page in PAGES and previous and previous["page"] == page and
                previous["ltype"] == "L0" and r["loc"] == "=" and r["ltype"] == "P0"):
            key = page, seen[page]
            sign = old.native(u for word in previous["toks"] for u in word)
            require(key not in positions, "duplicate modern position")
            positions[key] = (previous["num"], r["num"], sign)
        previous = r
    return positions


def index(stream):
    by_key = defaultdict(list)
    for tag, seq, _ in stream:
        if tag.startswith(("f49v.L.", "f76r.L.")):
            match = re.fullmatch(r"(f49v|f76r)\.L\.(\d+)", tag)
            require(match, "unknown column locator")
            by_key[match[1], int(match[2])].append(seq)
    return by_key


def kind(values):
    if not values:
        return "missing"
    if len(values) != 1:
        return "ambiguous"
    v = values[0]
    if not v or any(c in "?%*#" for c in v):
        return "unreadable"
    if len(v) != 1:
        return "multi"
    if 0xe000 <= ord(v) <= 0xe000+999:
        return "high"
    return "plain" if "a" <= v <= "z" else "other"


def compare(sign, values):
    a, b = kind([sign]), kind(values)
    comparable = a == b == "plain"
    literal = a in ("plain", "high", "other") and b in ("plain", "high", "other")
    same = values == [sign]
    return a, b, int(comparable), int(comparable and same), int(literal), int(literal and same)


def decision(counts):
    if any(not n or 5*m < 4*n for n, m, _ in counts):
        return "undecided"
    return "supported" if 10*sum(x for _, _, x in counts) >= 9*sum(m for _, m, _ in counts) else "refuted"


def rendered(seq):
    return "".join(f"@{ord(c)-0xe000:03d};" if 0xe000 <= ord(c) <= 0xe000+999 else c for c in seq)


def roundtrip(sample, shift=False):
    fake = [old.interlinear(f"<{page}.L.{i};F> !!{rendered(s)}!-")[1]
            for (page, i), (_, _, s) in sample.items()]
    records = index(fake)
    for (page, i), (_, _, s) in sample.items():
        require(records.get((page, i+int(shift))) == [s], "ordinal identity")


def fixture(shift):
    labels = [("L0", "@", "[a:b]"), ("P0", "=", "x"), ("P1", "+", "x"),
              ("L0", "*", "@140;"), ("P0", "=", "x"), ("L0", "*", "{b}"),
              ("P0", "=", "x"), ("L0", "*", "c"), ("P0", "=", "x"),
              ("L0", "*", "d"), ("P0", "=", "x")]
    sample = modern(dict(page="f49v", num=i, ltype=t, loc=loc, toks=old.iv.tokens(s)[0])
                    for i, (t, loc, s) in enumerate(labels, 1))
    require(list(sample) == [("f49v", i) for i in (1, 3, 4, 5, 6)], "P ordinal")
    roundtrip(sample, shift)
    fake = [(1, "!a{note}!="), (3, "@140;"), (4, "z"), (5, "c"), (5, "c"), (8, "A")]
    records = index([old.interlinear(f"<f49v.L.{i};F> {v}")[1] for i, v in fake])
    results = [compare(s, records.get(k, [])) for k, (_, _, s) in sample.items()]
    require(results == [("plain", "plain", 1, 1, 1, 1), ("high", "high", 0, 0, 1, 1),
                        ("plain", "plain", 1, 0, 1, 0), ("plain", "ambiguous", 0, 0, 0, 0),
                        ("plain", "missing", 0, 0, 0, 0)], "inventory classes")
    require(records.keys()-sample.keys() == {("f49v", 8)} and kind(records["f49v", 8]) == "other",
            "case and extras")
    require(kind(["ab"]) == "multi" and kind(["%"]) == kind(["?"]) == "unreadable", "unscored")
    require(decision([(5, 4, 3), (6, 6, 6)]) == "supported" and
            decision([(5, 4, 2), (6, 6, 6)]) == "refuted" and
            decision([(5, 3, 3), (6, 6, 6)]) == "undecided", "cutoffs")


def gate(verify=False):
    fixture("--mutate=shift" in OPTIONS)
    try:
        fixture(True)
    except ValueError as exc:
        require(str(exc) == "ordinal identity", "wrong rejection")
    else:
        raise ValueError("shift survived")
    files = old.manifest(DL)
    path = DL / "ivtff/ZL3b-n.txt"
    hashes = [(code, p.name, sha256(p.read_bytes()).hexdigest(),
               "compare" if code in EDITIONS else "manifest") for code, p in files.items()]
    hashes.append(("ZL3b", path.name, sha256(path.read_bytes()).hexdigest(), "anchor"))
    rows = old.iv.read(path)[1]
    sample = modern(rows)
    require(Counter(p for p, _ in sample) == PAGES, "ZL inventory")
    require(len({(p, v[0]) for (p, _), v in sample.items()}) == len(sample), "unique labels")
    roundtrip(sample)
    inventory = [(p, i, l, r, kind([s])) for (p, i), (l, r, s) in sorted(sample.items())]
    save("hashes", "source filename sha256 use", hashes, verify)
    save("inventory", "page ordinal label_locus P_locus category", inventory, verify)
    print("Gate passed", Counter((p, c) for p, _, _, _, c in inventory))
    return sample, files


if __name__ == "__main__":
    gate()
