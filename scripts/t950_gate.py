"""Check the two release inventories and exercise the comparison on fixtures."""
import argparse
import csv
from hashlib import sha256
from io import StringIO
from itertools import accumulate
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t442a_survey as survey

OUT = HERE.parent / "results/t950"
FILES = ("IT2a-n.txt", "VT0e-n.txt")
FIELDS = "pages loci P ppages ptok A B other gaps gaplines pst pend comma q hi".split()
EXPECTED = (
    (225, 5215, 4118, 206, 34491, (114, 11133), (82, 22823), (10, 535), 779, 636, 774, 772, 0, 129, 0),
    (225, 5207, 4118, 206, 34486, (114, 11129), (82, 22822), (10, 535), 0, 0, 260, 0, 0, 0, 0),
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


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


def unique(rows):
    p = survey.ploci(rows)
    require(len(p) == sum(r["ltype"].startswith("P") for r in rows), "duplicate P key")
    return p


def stream(row):
    words = ["".join(t) for t in row["toks"]]
    return "".join(words), set(accumulate(map(len, words[:-1])))


def plain(text):
    return bool(re.fullmatch("[a-zA-Z]+", text))


def unknowns(a, b):
    # Keep every reachable prefix length. A question mark may consume zero or one.
    if len(a) == len(b) and all(x == "?" or x == y for x, y in zip(a, b)):
        return "one"
    ends = {0}
    for x in a:
        if x == "?":
            ends |= {i + 1 for i in ends if i < len(b)}
        else:
            ends = {i + 1 for i in ends if i < len(b) and b[i] == x}
    return "optional" if len(b) in ends else "unresolved"


def compare(left, right):
    if left is None or right is None:
        return ("missing_it" if left is None else "missing_vt"), (), ()
    a, u = stream(left)
    b, v = stream(right)
    if not a or not b:
        return "empty", (), ()
    if plain(a) and plain(b):
        if a.lower() != b.lower():
            return "letters", (), ()
        return ("cuts" if u != v else "same"), tuple(sorted(u - v)), tuple(sorted(v - u))
    if plain(b) and "?" in a and re.fullmatch("[a-zA-Z?]+", a):
        return unknowns(a.lower(), b.lower()), (), ()
    return "other", (), ()


def verdict(n, differing, total):
    if differing:
        return "refuted"
    return "supported" if 100 * n >= 95 * total else "undecided"


def fixtures(drop):
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "toy.txt"
        path.write_text("<f1r.1,@P0> <%>A[b:x]<->c{d}<~>e<!xx><$>\n"
                        "<f1r.2,+Pt> ab,cD.e\n<f1r.3,@L0> xyz\n")
        rows = survey.V.read(path)[1]
    p = unique(rows)
    require(set(p) == {("f1r", 1), ("f1r", 2)}, "toy locators")
    x, y = p.values()
    require(stream(x) == ("Abcde", {2, 4}), "native stream")
    require(stream(y) == ("abcDe", {2, 4}), "dot and comma")
    if drop:
        y["toks"][1] = y["toks"][1][:-1]
    require(compare(x, y) == ("same", (), ()), "case and gap identity")
    try:
        unique(rows + [x])
    except ValueError as err:
        require(str(err) == "duplicate P key", "duplicate control")
    else:
        raise ValueError("accepted duplicate")
    require(compare(x, None)[0] == "missing_vt" and compare(None, y)[0] == "missing_it", "missing")

    def toy(s):
        return {"toks": survey.V.tokens(s)[0]}

    require(compare(toy("a.bc"), toy("ab.c")) == ("cuts", (1,), (2,)), "equal count shift")
    require(compare(toy("ab.c"), toy("abc")) == ("cuts", (2,), ()), "unequal count shift")
    for a, b, result in [
        ("ab.c", "ac", "letters"), ("ab", "ac", "letters"), ("", "a", "empty"),
        ("a@123;b", "ab", "other"), ("x", "?", "other"), ("é", "e", "other"),
        ("a??B", "AXyb", "one"), ("a??B", "aXb", "optional"), ("a??B", "ab", "optional"),
        ("?ab?c", "abxc", "optional"), ("a?b", "axyb", "unresolved"),
        ("a?b", "zab", "unresolved"), ("a?b", "abc", "unresolved"),
    ]:
        require(compare(toy(a), toy(b))[0] == result, (a, b, result))
    require(verdict(95, 0, 100) == "supported" and verdict(94, 0, 100) == "undecided"
            and verdict(1, 1, 100) == verdict(100, 1, 100) == "refuted", "decision")


def gate(dl, verify=True):
    fixtures(False)
    try:
        fixtures(True)
    except ValueError as err:
        require(str(err) == "case and gap identity", "wrong mutation failure")
    else:
        raise ValueError("missed dropped letter")
    manifest = (OUT.parent / "t442/sources.md").read_text().splitlines()
    inventory, indexed = [], []
    for name, expected in zip(FILES, EXPECTED):
        path = dl / "ivtff" / name
        digest = sha256(path.read_bytes()).hexdigest()
        require([s.split("|")[-2].strip() for s in manifest if s.startswith("| " + name + " ")]
                == [digest], "source " + name)
        meta, rows = survey.V.read(path)
        c = survey.coverage(meta, rows)
        require(tuple(c[k] for k in FIELDS) == expected, "inventory " + name)
        p = unique(rows)
        for r in p.values():
            a, cuts = stream(r)
            require(a == "".join(u for t in r["toks"] for u in t), "self letters")
            require(len(cuts) == max(0, len(r["toks"]) - 1), "self cuts")
            if plain(a):
                require(compare(r, r) == ("same", (), ()), "plain self identity")
        own = survey.against(p, p, True)
        require(own["word"] == own["ntok"] == 1 and own["wordn"] == c["ptok"], "self words")
        inventory.append([name, digest, *expected])
        indexed.append(p)
    r = survey.against(*indexed, True)
    baseline = (r["common"], format(r["ntok"], ".3f"), r["wordn"], format(r["word"], ".3f"))
    require(baseline == (4118, "0.999", 34423, "0.998"), "T442a replication")
    save("inventory", "file sha256 " + " ".join(FIELDS), inventory, verify)
    save("gate", "keys equal_counts words word_identity fixtures dropped_letter self",
         [(*baseline, "pass", "caught", "pass")], verify)
    return indexed


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dl", type=Path)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--mutate", choices=["drop"])
    args = parser.parse_args()
    if args.mutate:
        fixtures(True)
    gate(args.dl, args.verify)
    print("Gate passed")
