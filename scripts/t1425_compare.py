"""Writes checks.csv from reviewed.csv. Usage: t1425_compare.py RESULTS_DIR"""
import csv, sys
from pathlib import Path

out = Path(sys.argv[1])
got = {(r["variant"], r["lang"]): r for r in csv.DictReader(open(out / "reviewed.csv"))}


def val(variant, lang, key):
    r = got[variant, lang]
    return r["lines"] if key == "lines" else f"{float(r['share_pct']):.2f}"


rows = []
for source in ("report", "F121"):
    for lang in "AB":
        for key in ("lines", "share") if source == "report" else ("share",):
            target = {"lines": {"A": "1557", "B": "2467"}, "share": {"A": "0.08", "B": "0.14"}}[key][lang]
            stated = val("middle_only", lang, key)
            rows.append([f"{source} {key} {lang}", target, stated, "exact", "yes",
                         "pass" if stated == target else "FAIL", val("logged", lang, key),
                         val("committed_loader", lang, key)])
quarter = 1.33 / 4
calls = ["unlike" if all(float(got[v, x]["share_pct"]) < quarter for x in "AB") else "not unlike"
         for v in ("middle_only", "logged", "committed_loader")]
rows.append(["call", "unlike", calls[0], "exact", "yes", "pass" if calls[0] == "unlike" else "FAIL",
             calls[1], calls[2]])
for name, value in [("Macer verse share", "1.33"), ("Dante verse share", "4.28"),
                    ("Macer 8-word cuts share", "0.02"), ("Latin 8-word cuts share", "0.01"),
                    ("Macer lines", "2269"), ("Dante lines", "14260"),
                    ("Macer cuts lines", "1746"), ("Latin cuts lines", "3750")]:
    rows.append([name, value, "", "as printed", "no", "not checked", "", ""])
with open(out / "checks.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "T124", "recount", "tolerance", "deciding", "pass",
                "recount_first_words_in_middle", "committed_loader_first_words_in_middle"])
    w.writerows(rows)
