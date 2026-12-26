"""T1820: the window's run phase on two dry-run problems, compared with dry.csv. No manuscript text.

Usage (python3.14 -B -s, after the dry run): t1820_runcheck.py DL SCRATCH GIBBS1 GIBBS2, writes results/t1820/runcheck.json"""
import csv, json, shutil, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results/t1820"
JOBS = ("manuscript-one", "control-two")

dl, scratch, gibbs1, gibbs2 = (Path(x).resolve() for x in sys.argv[1:5])
data, results = dl / "t1820_window/dry", scratch / "runcheck"
with open(RESULTS / "dry.csv", encoding="utf-8", newline="") as f:
    dry = {f"{r['kind']}-{r['key']}": r for r in csv.DictReader(f)}
results.mkdir(parents=True, exist_ok=True)
with open(results / "jobs.csv", "w", encoding="utf-8", newline="") as f:
    out = csv.DictWriter(f, ["run_id", "model", "key", "problem", "restarts", "shard"], lineterminator="\n")
    out.writeheader()
    for name in JOBS:
        r = dry[name]
        out.writerow(dict(run_id=f"runcheck-{name}", model="latin", key=r["key"], problem=r["problem"], restarts=r["restarts"], shard=1))
for name in JOBS:  # a finished job is skipped, so clear the last check's
    done = data / "runs" / f"runcheck-{name}.json"
    if done.exists():
        shutil.move(done, results / f"old-{name}.json")

subprocess.run([sys.executable, "-B", "-s", str(HERE / "t1820_window.py"), "run", "--shard", "1", "--dl", str(dl), "--data", str(data),
                "--results", str(results), "--gibbs1", str(gibbs1), "--gibbs2", str(gibbs2)], check=True)

rows = {}
for name in JOBS:
    got = json.loads((data / "runs" / f"runcheck-{name}.json").read_text())
    rows[name] = dict(joint=got["joint"], share=got["share"], restarts=len(got["joints"]))
# key two's second stage runs at the window's full settings, so only key one repeats the dry run
same = all(rows["manuscript-one"][k] == float(dry["manuscript-one"][k]) for k in ("joint", "share"))
out = dict(jobs=rows, key_one_matches_dry=same)
(RESULTS / "runcheck.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
sys.exit(0 if same else 3)
