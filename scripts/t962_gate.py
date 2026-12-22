"""Test IVTFF address handling and freeze the published page index."""
import argparse
from collections import defaultdict
import csv
from dataclasses import dataclass, field
from hashlib import sha256
from io import StringIO
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t442_ivtff as V
from t950_gate import require

OUT = HERE.parent / "results/t962"
EXPECTED = {"ZL3b": (226, 5225, 4119), "IT2a": (225, 5215, 4118),
            "GC2a": (225, 5219, 4119), "FG2a": (202, 4060, 3962), "CD2a": (131, 2196, 2175)}
UNCERTAIN = {"ambiguous_annex", "absent_annex"}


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


def annex(text):
    title = "Annex 1: List of pages in the MS"
    require(text.count(title) == 1, "Annex heading")
    body = text.split(title)[1]
    pattern = r"^\s*(\d+)\s+(f(?:Ros|\d+[rv]\d*))\s+([A-Z])\s+([A-Z])\s+(Y|NO)\b"
    first = [(page, q + p, use) for _, page, q, p, use in re.findall(pattern, body, re.M)]
    second = []
    for line in body.splitlines():
        cols = line.split()
        if len(cols) > 1 and cols[0].isdecimal():
            require(len(cols) >= 5, "short Annex row")
            second.append((cols[1], "".join(cols[2:4]), cols[4]))
    require(first == second, "Annex parses disagree")
    for page, code in (("f1r", "AA"), ("fRos", "ND"), ("f116v", "TX")):
        require((page, code, "Y") in first, "Annex anchor " + page)
    return first


@dataclass
class Locus:
    file: str
    line: int
    page: str
    number: int
    suffix: str
    code: str
    active: str
    short: str = ""
    destination: str = ""
    issues: set = field(default_factory=set)

    @property
    def address(self):
        return self.page, self.number, self.suffix

    @property
    def key(self):
        return self.short, self.suffix


def read(name, lines):
    active = code = ""
    for line, raw in enumerate(lines, 1):
        if not raw.startswith("<"):
            continue
        tag, end, body = raw[1:].partition(">")
        require(end, ("unclosed identifier", name, line))
        if re.fullmatch(r"f[A-Za-z0-9]+", tag):
            active = tag
            variables = body.partition("<!")[2].partition(">")[0]
            parts = [re.findall(r"\$" + var + r"=([^\s]+)", variables) for var in "QP"]
            code = "".join(v[0] for v in parts) if all(
                len(v) == 1 and re.fullmatch("[A-Z]", v[0]) for v in parts) else ""
            continue
        m = re.fullmatch(r"(f[^.,]+)\.([0-9]+),[^;>]+(?:;(.))?", tag)
        require(m is not None, ("unrecognized identifier", name, line, tag))
        r = Locus(name, line, m[1], int(m[2]), m[3] or "", code, active)
        if active != r.page:
            r.issues.add("wrong_header" if active else "missing_header")
        if not code:
            r.issues.add("missing_code")
        if not 1 <= r.number <= 999:
            r.issues.add("number_range")
        elif code:
            r.short = f"{code}{r.number:03d}"
        yield r


def decode(short, suffix, allowed):
    m = re.fullmatch(r"([A-Z]{2})([0-9]{3})", short)
    if not m or len(suffix) > 1:
        return set()
    return {(p, int(m[2]), suffix) for p in allowed.get(m[1], ())}


def audit(records, index):
    allowed, forbidden, by_page = defaultdict(set), set(), defaultdict(set)
    for page, code, use in index:
        if use == "Y":
            allowed[code].add(page)
            by_page[page].add(code)
        else:
            forbidden.add(code)
    keys, addresses = defaultdict(list), defaultdict(list)
    for r in records:
        addresses[r.file, r.address].append(r)
        if not r.short:
            continue
        keys[r.key].append(r)
        found = decode(r.short, r.suffix, allowed)
        r.destination = " ".join(sorted(a[0] for a in found))
        if not found:
            if r.code in forbidden:
                r.issues.add("placeholder")
            elif r.page in by_page:
                r.issues.add("wrong_destination")
            else:
                r.issues.add("absent_annex")
        else:
            if len(found) > 1:
                r.issues.add("ambiguous_annex")
            if r.address not in found:
                r.issues.add("wrong_destination")
    for group in addresses.values():
        if len(group) > 1:
            for r in group:
                r.issues.add("repeated_address")
    for group in keys.values():
        per_file = defaultdict(list)
        for r in group:
            per_file[r.file].append(r)
        if len(per_file) > 1 and len({r.address for r in group}) > 1:
            for r in group:
                r.issues.add("across_files")
        for local in per_file.values():
            if len(local) > 1:
                for r in local:
                    r.issues.add("within_file")
    if any(r.issues - UNCERTAIN for r in records):
        return "refuted"
    return "undecided" if any(r.issues for r in records) else "supported"


def fixtures(shift=False):
    book = [("f1r", "AA", "Y"), ("f1v", "AB", "Y"), ("f2r", "AC", "NO"),
            ("f2r1", "AD", "Y"), ("fRos", "ND", "Y")]
    h = "<f1r> <! $Q=A $P=A>"
    pair = ["<f1r.1,@P0>", "<f1r.9,+L0;Z>"]
    source = [h.replace("$P=A", "$P=B") if shift else h, *pair, "<f1r.9,+P0;T>",
              "<f2r1> <! $P=D $Q=A>", "<f2r1.10,/L0>", "<fRos> <! $Q=N $P=D>", "<fRos.160,!Lf>"]
    rows = list(read("a", source))
    require(audit(rows, book) == "supported", "short ID identity")
    require([r.key for r in rows] == [("AA001", ""), ("AA009", "Z"), ("AA009", "T"),
                                     ("AD010", ""), ("ND160", "")], "skips and suffix")
    require(decode("AA009", "Z", {"AA": ["f1r"]}) == {("f1r", 9, "Z")}, "suffix")
    require(not decode("AA09", "", {"AA": ["f1r"]}), "dropped leading zero")
    for lines, flag in [
        (pair, "missing_header"), ([h, "<f1v.1,+P0>"], "wrong_header"),
        ([h, "<f1v> <! $Q=A>", "<f1v.1,@P0>"], "missing_code"),
        (["<f2r1> <! $Q=A $P=C>", "<f2r1.3,+P0>"], "placeholder"),
        ([h, pair[0], pair[0]], "within_file"), ([h, "<f1r.1000,+P0>"], "number_range"),
    ]:
        bad = list(read("x", lines))
        require(audit(bad, book) == "refuted" and all(flag in r.issues for r in bad), flag)
    copies = list(read("a", [h, *pair])) + list(read("b", [h, *pair]))
    require(audit(copies, book) == "supported", "same addresses across files")
    conflict = list(read("a", [h, pair[0]])) + list(read("b", [h.replace("1r", "1v"), "<f1v.1,+P0>"]))
    require(audit(conflict, book) == "refuted" and all("across_files" in r.issues for r in conflict),
            "cross-file collision")
    for index in (book + [("f3v", "AA", "Y")], book[1:]):
        require(audit(list(read("a", [h, *pair])), index) == "undecided", "uncertain Annex")


def gate(repo, dl, verify=True):
    fixtures()
    try:
        fixtures(True)
    except ValueError as err:
        require(str(err) == "short ID identity", "wrong mutation failure")
    else:
        raise ValueError("missed shifted page")
    path = repo / "voynich_20261028/data/IVTFF_format.txt"
    index = annex(path.read_text())
    spec = sha256(path.read_bytes()).hexdigest()
    manifest = (OUT.parent / "t442/sources.md").read_text().splitlines()
    inventory, files = [], {}
    for name, expected in EXPECTED.items():
        path = dl / "ivtff" / (name + "-n.txt")
        digest = sha256(path.read_bytes()).hexdigest()
        require([s.split("|")[-2].strip() for s in manifest if s.startswith("| " + path.name + " ")]
                == [digest], "source " + name)
        _, rows = V.read(path)
        actual = len({r["page"] for r in rows}), len(rows), sum(r["ltype"].startswith("P") for r in rows)
        require(actual == expected, "numeric inventory " + name)
        inventory.append((path.name, digest, *actual))
        files[name] = path
    save("inventory", "file sha256 numeric_pages numeric_loci numeric_P", inventory, verify)
    save("annex", "page code use", index, verify)
    save("gate", "spec_sha256 rows allowed parses anchors fixtures shift",
         [(spec, len(index), sum(t[2] == "Y" for t in index), "match", "pass", "pass", "caught")], verify)
    return files, index


def arguments(mutation=False):
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("dl", type=Path)
    parser.add_argument("--verify", action="store_true")
    if mutation:
        parser.add_argument("--mutate", choices=["shift"])
    return parser.parse_args()


if __name__ == "__main__":
    args = arguments(True)
    if args.mutate:
        fixtures(True)
    gate(args.repo, args.dl, args.verify)
    print("Gate passed")
