"""T1022: compare the recount with T1007's tables, after the fact. Usage: t1022_compare.py DATA_IVTFF T1007_DIR OUT_DIR"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1022_recount as r


def read(path):
    with open(path, encoding="utf-8") as f:
        head = f.readline()
        f.seek(0)
        return list(csv.DictReader(f, delimiter="\t" if "\t" in head else "," if "," in head else " "))


def mismatches(data, theirs, **change):
    cells = read(os.path.join(theirs, "cells.csv"))
    score = {row["file"]: row for row in read(os.path.join(theirs, "score.csv"))}
    out = []
    for name, fname in r.FILES.items():
        lines, res = r.run(os.path.join(data, fname), **change)
        outer = r.Counter((ln[0], ln[3], ln[4]) for ln in lines if ln[5] and ln[2] != "middle")
        mine = {k: (*v, outer[k], int(k in res["info_keys"])) for k, v in res["cells"].items()}
        ref = {(c["page"], int(c["band_index"]), int(c["end"])):
               tuple(int(c[q]) for q in ("outer", "middle", "flags", "outer_flags", "informative"))
               for c in cells if c["file"] == name}
        for key in sorted(mine.keys() | ref.keys()):
            if mine.get(key) != ref.get(key):
                out.append((name, "cell " + "/".join(map(str, key)), ref.get(key), mine.get(key)))
        info = res["info"]
        for field, got in (("cells", info["cells"]), ("flags", info["marked"]), ("X", info["X"]),
                           ("expected", f"{float(info['E']):.6f}"), ("cutoff", info["cutoff"]),
                           ("upper_p", f"{float(info['p']):.10g}")):
            if str(got) != score[name][field]:
                out.append((name, field, score[name][field], got))
    return out, len(cells)


def main(data, theirs, out):
    r.lower_priority()
    real, count = mismatches(data, theirs)
    rows = [("reviewed", len(real), "pass" if not real else "fail")]
    for label, change in (("control: marks dropped", dict(drop_marks=True)),
                          ("control: quarter widened", dict(quarter_extra=1))):
        found = len(mismatches(data, theirs, **change)[0])
        rows.append((label, found, "pass" if found else "fail"))
    r.write(os.path.join(out, "compare.csv"), ["run", "mismatches", "result"], rows)
    r.write(os.path.join(out, "differences.csv"), ["reading", "item", "t1007", "t1022"], real)
    print(count, "T1007 cell rows")
    for row in rows:
        print(*row, sep=",")
    return int(any(row[-1] == "fail" for row in rows))


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
