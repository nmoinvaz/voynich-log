"""T1578: word counts of the published gibberish samples. usage: python3 -I -B t1578_gib.py DL OUT"""
import sys, os, glob, json
DL, OUT = sys.argv[1], sys.argv[2]
rows = sorted(((len(open(f, encoding="utf-8", errors="replace").read().split()), os.path.basename(f)[:-4])
               for f in glob.glob(os.path.join(DL, "gaskell", "gib", "*.txt"))), reverse=True)
json.dump({"n_samples": len(rows), "longest": rows[:3], "n_ge_200": sum(1 for n, _ in rows if n >= 200),
           "n_ge_1000": sum(1 for n, _ in rows if n >= 1000)}, open(os.path.join(OUT, "stage1_gib_lengths.json"), "w"), indent=1)
