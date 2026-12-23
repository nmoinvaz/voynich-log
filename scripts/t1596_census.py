"""Find each T744 mark in the earlier files by exact sequence match and count the cuts there."""
import collections
import csv
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from t1596_lib import interlinear, ivtff
from t1596_sample import build, gate, load_rule

ORDER = "CPJAM"
EDITIONS = {"1b": "ZL_ivtff_1b.txt", "1c": "ZL_ivtff_1c.txt", "1r": "ZL_ivtff_1r.txt",
            "2b": "ZL_ivtff_2b.txt", "3a": "ZL3a-n.txt"}
OLD = {"16e3": "interln16e3s.evt.gz", "16e4": "text16e4.evt.gz", "16e5": "text16e5.evt.gz",
       "16e6": "text16e6.evt.gz"}


class Witness:
    """One reader of one file, searchable as strings of one character per native unit."""

    def __init__(self, records, codes, fold=False):
        self.fold = fold
        self.records = [(folio, locus, self.encode(units, codes), cuts)
                        for folio, locus, units, cuts in records]

    def encode(self, units, codes):
        text = "".join(u if len(u) == 1 else codes.setdefault(u, chr(0xE000 + len(codes))) for u in units)
        return text.lower() if self.fold else text

    def find(self, target, folio=None):
        hits = []
        for where, locus, text, cuts in self.records:
            if folio is not None and where != folio:
                continue
            start = text.find(target)
            while start >= 0:
                hits.append((locus, start, cuts))
                start = text.find(target, start + 1)
        return hits


def code_at(hits, offset):
    if len(hits) != 1:
        return "A" if hits else "M"
    _locus, start, cuts = hits[0]
    marks = cuts.get(start + offset, [])
    return "C" if "," in marks else "P" if marks else "J"


def best(codes):
    return min(codes, key=ORDER.index)


def control():
    """Stop unless planted matches, repeats, drops and altered cuts get their codes."""
    line = list("fachysykal")
    cases = {"C": {6: [","]}, "P": {6: ["."]}, "J": {}, "shifted": {5: [","]}}
    want = {"C": "C", "P": "P", "J": "J", "shifted": "J"}
    for name, cuts in cases.items():
        witness = Witness([("f", "f.1", ["o"] + line, {k + 1: v for k, v in cuts.items()})], {})
        assert code_at(witness.find("".join(line)), 6) == want[name], name
    record = ("f", "f.1", line, {6: [","]})
    assert code_at(Witness([record, record], {}).find("".join(line)), 6) == "A", "repeated line"
    assert code_at(Witness([], {}).find("".join(line)), 6) == "M", "dropped line"
    assert code_at(Witness([("f", "f.2", list("aaa"), {})], {}).find("aa"), 1) == "A", "overlap"
    assert code_at(Witness([record], {}).find("".join(line), "g"), 6) == "M", "other folio"
    assert best(["M", "A", "J", "P", "C"]) == "C" and best(["M", "A", "J"]) == "J"


def witnesses(dl, fold):
    codes = {}
    found = {}
    for name, file in EDITIONS.items():
        records = [(r[0], r[1], r[3], r[4]) for r in ivtff(dl / "t748_zl" / file)]
        found[name, "ZL"] = Witness(records, codes, fold)
    for name, file in OLD.items():
        readers = collections.defaultdict(list)
        for folio, locus, reader, units, cuts, _raw in interlinear(dl / "t748_zl" / file):
            readers[reader].append((folio, locus, units, cuts))
        for reader in sorted(readers):
            found[name, reader] = Witness(readers[reader], codes, fold)
    return found, codes


def groups(keys):
    """Name the witness sets whose best code is reported."""
    named = {name: [k for k in keys if k[0] == name] for name in [*EDITIONS, *OLD]}
    named["1998"] = [k for k in keys if k[0] in OLD]
    for reader in sorted({k[1] for k in keys if k[0] in OLD}):
        named[f"reader_{reader}"] = [k for k in keys if k[0] in OLD and k[1] == reader]
    return named


def search(lines, dl, scope="file", fold=False):
    """Return the sites and each witness's hits and code at every site."""
    found, codes = witnesses(dl, fold)
    sites, per_witness = [], {key: [] for key in found}
    for line in lines:
        hits = {}
        for key, witness in found.items():
            target = witness.encode(line["units"], codes)
            hits[key] = witness.find(target, line["folio"] if scope == "folio" else None)
        for offset in sorted(line["zl_commas"]):
            sites.append((line["locus"], offset, int(offset in line["shared"])))
            for key in found:
                per_witness[key].append((code_at(hits[key], offset), hits[key]))
    return sites, per_witness


def tally(sites, per_witness):
    named = groups(list(per_witness))
    table = {name: [best(per_witness[k][i][0] for k in keys) for i in range(len(sites))]
             for name, keys in named.items()}
    counts = []
    for name, column in table.items():
        row = {"witness": name}
        for label, keep in (("shared", [c for c, s in zip(column, sites) if s[2]]), ("all", column)):
            seen = collections.Counter(keep)
            row |= {f"{label}_{c}": seen[c] for c in ORDER}
            row |= {f"{label}_known": sum(seen[c] for c in "CPJ"), f"{label}_sites": len(keep)}
        counts.append(row)
    return table, counts


def write(path, header, rows):
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    root, dl = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    out = pathlib.Path(sys.argv[3])
    control()
    lines = build(root, dl, load_rule(root))
    write(out / "gate.csv", ["name", "t744", "rebuilt", "pass"],
          [(n, w, g, "yes" if str(w) == str(g) else "no") for n, w, g in gate(lines)])
    sites, per_witness = search(lines, dl)
    table, counts = tally(sites, per_witness)
    names = list(table)
    write(out / "census.csv", ["locus", "offset", "shared", *names],
          [(*site, *(table[n][i] for n in names)) for i, site in enumerate(sites)])
    write(out / "counts.csv", list(counts[0]), [list(row.values()) for row in counts])
    where = []
    for (name, reader), column in per_witness.items():
        for site, (code, hits) in zip(sites, column):
            if code == "A" or (code == "C" and name in OLD):
                at = " ".join(f"{locus}@{start}" for locus, start, _cuts in hits)
                where.append((name, reader, *site, code, at))
    write(out / "loci.csv", ["file", "reader", "locus", "offset", "shared", "code", "source"], where)
    missing = [(n, *site, table[n][i]) for n in names if not n.startswith("reader_")
               for i, site in enumerate(sites) if table[n][i] in "AM"]
    write(out / "exceptions.csv", ["witness", "locus", "offset", "shared", "code"], missing)
    variants = []
    for variant, options in (("folio", {"scope": "folio"}), ("casefold", {"fold": True})):
        for row in tally(*search(lines, dl, **options))[1]:
            base = next(r for r in counts if r["witness"] == row["witness"])
            variants.append((variant, row["witness"], row["shared_C"], row["shared_known"],
                             row["all_C"], row["all_known"], "yes" if row == base else "no"))
    write(out / "variants.csv", ["variant", "witness", "shared_C", "shared_known", "all_C",
                                 "all_known", "same_as_primary"], variants)
    ambiguous = sum(code == "A" for column in per_witness.values() for code, _h in column)
    print(f"lines {len(lines)} sites {len(sites)} shared {sum(s[2] for s in sites)}")
    print(f"witnesses {len(per_witness)} ambiguous witness-sites {ambiguous}")


if __name__ == "__main__":
    main()
