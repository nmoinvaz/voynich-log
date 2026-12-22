import csv, sys
base, alt, out = sys.argv[1:4]
key = lambda r: (r["page"], r["file_line_i"], r["file_line_j"], r["feature"], r["s_i"], r["s_j"])
with open(out, "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["reading", "page", "file_line_i", "file_line_j", "feature", "s_i", "s_j"])
    for name in ("ZL3b", "IT2a"):
        keep = {key(r) for r in csv.DictReader(open(f"{base}/pairs_{name}.csv"))}
        for r in csv.DictReader(open(f"{alt}/pairs_{name}.csv")):
            if key(r) not in keep:
                w.writerow([name, r["page"], r["file_line_i"], r["file_line_j"], r["feature"], r["s_i"], r["s_j"]])
