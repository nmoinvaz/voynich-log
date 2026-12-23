"""Sweep the unstated parse steps and compare the recount with T950's CSVs row by row."""
import argparse
import csv
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1012_recount as R

PLAN = dict(brace="every", othertag="keep", space="ends")
SWEEP = [
    ("reviewed reader", {}),
    ("plan defaults", PLAN),
    ("fRos kept", dict(page="all")),
    ("last alternative", dict(alt="last")),
    ("<-> and <~> join", dict(angle="join")),
    ("comma joins", dict(comma="join")),
    ("braces kept in text", dict(brace="raw")),
    ("apostrophe stripped", dict(apos="strip")),
    ("high codes decoded", dict(high="decode")),
    ("token counts after deleting ?", dict(tokcount="after")),
]
KIND = {None: "same", "one_letter": "one", "deletion_only": "optional"}


def read_csv(path):
    with open(path, newline="", encoding="ascii") as f:
        return list(csv.DictReader(f))


def side(toks):
    text = "".join(toks)
    status = "empty" if not text else "plain" if R.PLAIN.fullmatch(text) else "nonplain"
    return [status, str(len(toks)), str(len(text)), str(text.count("?"))]


def rows_of(it, vt):
    counts, cases = R.census(it, vt)
    kinds = {(c["page"], c["line"]): c["kind"] for c in cases}
    rows = {}
    for key in sorted(set(it) & set(vt)):
        a, b = it[key][1], vt[key][1]
        kind = KIND.get(kinds.get(key), kinds.get(key))
        only = [" ", " "]
        if kind in ("same", "moved_cuts"):
            u, v = R.cuts(a), R.cuts(b)
            only = [" ".join(map(str, sorted(u - v))), " ".join(map(str, sorted(v - u)))]
        else:
            only = ["", ""]
        rows[key] = [kind, "equal" if len(a) == len(b) else "unequal", *side(a), *side(b), *only]
    return counts, rows


FIELDS = ("kind token_counts it_status it_words it_chars it_marks "
          "vt_status vt_words vt_chars vt_marks it_only_cuts vt_only_cuts").split()


def keyed(path):
    return {(r["page"], int(r["number"])): [r[f] for f in FIELDS] for r in read_csv(path)}


def differ(mine, theirs):
    return sorted(k for k in set(mine) | set(theirs) if mine.get(k) != theirs.get(k))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("t950")
    ap.add_argument("out")
    args = ap.parse_args()
    R.below_normal()
    files = R.load(args.data)

    sweep = []
    for name, change in SWEEP:
        opt = dict(R.DEFAULTS, **change)
        it, vt = (R.parse(files[n], opt) for n in R.SHA)
        c = R.census(it, vt, opt)[0]
        failed = [k for k, want in R.EXPECTED if c[k] != want]
        sweep.append(dict(reading=name,
                          setting=" ".join("%s=%s" % kv for kv in sorted(change.items())) or "-",
                          shared=c["shared"], plain=c["plain"], coverage=c["coverage"],
                          letter_diff=c["letter_diff"], moved_cuts=c["moved_cuts"],
                          del_equal=c["del_equal"], del_unequal=c["del_unequal"],
                          unresolved=c["unresolved"], marks=c["marks"],
                          failed_checks=" ".join(failed)))
    R.write(os.path.join(args.out, "unstated.csv"), sweep, list(sweep[0]))

    it, vt = (R.parse(files[n], R.DEFAULTS) for n in R.SHA)
    counts, rows = rows_of(it, vt)
    line = {k: "IT2a-n.txt:%d VT0e-n.txt:%d" % (it[k][0], vt[k][0]) for k in rows}
    out = []

    def add(check, compared, bad):
        out.append(dict(check=check, compared=compared, differences=len(bad),
                        verdict="pass" if not bad else "fail",
                        failing_case=";".join(line.get(k, str(k)) for k in bad)))

    def path(name):
        return os.path.join(args.t950, name)

    census = keyed(path("census.csv"))
    add("census.csv rows", len(census), differ(rows, census))
    exceptions = keyed(path("exceptions.csv"))
    mine = {k: v for k, v in rows.items() if v[0] != "same"}
    add("exceptions.csv rows", len(exceptions), differ(mine, exceptions))

    tally = Counter((r[0], r[1]) for r in rows.values())
    summary = {r["kind"]: (int(r["equal_counts"]), int(r["unequal_counts"]), int(r["unmatched"]), int(r["total"]))
               for r in read_csv(path("summary.csv"))}
    bad = []
    for kind, got in summary.items():
        e, u = tally[kind, "equal"], tally[kind, "unequal"]
        if got != (e, u, 0, e + u):
            bad.append(("summary", kind))
    bad += [("summary", k) for k in {r[0] for r in rows.values()} - set(summary)]
    add("summary.csv rows", len(summary), bad)

    lengths = Counter((v[0], v[5], str(int(v[4]) - int(v[8])), v[1]) for v in mine.values())
    theirs = {(r["kind"], r["it_marks"], r["it_minus_vt_chars"], r["token_counts"]): int(r["lines"])
              for r in read_csv(path("lengths.csv"))}
    add("lengths.csv rows", len(theirs), differ(lengths, theirs))

    call = read_csv(path("call.csv"))[0]
    got = dict(shared=str(counts["shared"]), plain=str(counts["plain"]),
               coverage="%.8f" % (counts["plain"] / counts["shared"]),
               letter_differences=str(counts["letter_diff"]), verdict="supported")
    add("call.csv cells", len(call), differ(got, call))

    bent = dict(exceptions)
    key = sorted(bent)[0]
    bent[key] = bent[key][:5] + ["99"] + bent[key][6:]
    caught = differ(mine, bent) == [key]
    out.append(dict(check="control: one altered T950 cell is found", compared=len(bent),
                    differences=len(differ(mine, bent)), verdict="pass" if caught else "fail",
                    failing_case=""))
    R.write(os.path.join(args.out, "compare.csv"), out,
            ["check", "compared", "differences", "verdict", "failing_case"])
    for row in sweep:
        print(row)
    for row in out:
        print(row["check"], row["compared"], row["differences"], row["verdict"])
    return 0 if all(r["verdict"] == "pass" for r in out) else 1


if __name__ == "__main__":
    sys.exit(main())
