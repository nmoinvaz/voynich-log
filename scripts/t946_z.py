"""T946: distance of T936's 20-draw null mean from the exact null, in sd of a 20-draw mean."""
import csv, sys
README = {"IT2a-B": (.526, -.134), "ZL3b-B": (.534, -.137), "IT2a-A": (.507, -.063), "ZL3b-A": (.505, -.068)}
rows = [["cell", "exact_null", "t936_null", "diff", "sd_of_20_mean", "z", "D_exact", "D_t936", "dD", "D_exact_2dp", "D_t936_2dp"]]
for r in csv.DictReader(open(sys.argv[1] + "/recount.csv")):
    if r["parse"] != "adopted": continue
    n0, d0 = README[r["cell"]]; sd = float(r["mc1000_sd_of_R"]) / 20 ** .5; ne = float(r["null_exact"]); D = float(r["D"])
    rows.append([r["cell"], f"{ne:.4f}", n0, f"{n0-ne:+.4f}", f"{sd:.4f}", f"{(n0-ne)/sd:+.2f}", f"{D:.4f}", d0, f"{D-d0:+.4f}", f"{D:.2f}", f"{d0:.2f}"])
csv.writer(open(sys.argv[1] + "/null_z.csv", "w", newline="")).writerows(rows)
for r in rows: print(*r)
