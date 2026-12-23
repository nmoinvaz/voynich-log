"""Stolfi's and Landini's coverage of the shared sites, and modules T748 imports that were read before.

Usage: python3.14 -I -B scripts/t1596_extra.py . DL
"""
import csv
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import t1596_census as census
import t1596_replay as replay

root, dl = map(pathlib.Path, sys.argv[1:3])
lines = replay.build(root, dl, {})
sites, per_witness = census.search(lines, dl)
for reader in ("U", "N"):
    hits = per_witness[("16e6", reader)]
    print(reader, "compared shared sites", sum(s[2] for s, (code, _) in zip(sites, hits) if code in "CPJ"),
          "commas", sum(s[2] for s, (code, _) in zip(sites, hits) if code == "C"))

read = set("t156_161 vx t162_169 t130_133 t184_192 t193_200 t252_joins scorecard mx t117_122".split())
audited = {r["task"] for r in csv.DictReader((root / "results/t793/flagged.csv").open())
           if r["finding"] not in ("F811", "F814", "F864", "F870")}
audited |= {"T325", "T830", "T378", "T419", "T717", "T693", "T667", "T113", "T496", "T042", "T119", "T236"}
listed = subprocess.run([sys.executable, "-I", "-B", root / "scripts/t1596_imports.py"],
                        capture_output=True, text=True, check=True).stdout.split()[1:]
print("read before:", " ".join(sorted(n for n in listed
      if n in read or n.split("_")[0].rstrip("abcd").upper() in audited)))
