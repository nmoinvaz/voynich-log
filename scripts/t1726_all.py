"""T1726 stage B driver. Usage: t1726_all.py REPO DL OUTDIR  (REPO = research archive, DL = data folder)
Runs every producer under both readings, both ranks, hash seeds 0 to 4, two at a time at nice 10.
Writes OUTDIR/raw/<reading>_<ranks>_<producer>_seed0.txt and OUTDIR/runs.csv."""
import sys, os, subprocess, hashlib, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
repo, dl, out = sys.argv[1:4]
S = Path(__file__).parent
out = Path(out); (out / "raw").mkdir(parents=True, exist_ok=True)
PRODS = ["t063_two_processes", "t066_stream", "t075_s_d", "t076_m_n", "t077_surplus",
         "t086_087_line_shape", "t091_page_tradeoff", "t095_100_battery", "t101_104"]
jobs = [(rd, rk, p, s) for p in PRODS for rd in ("logged", "committed") for rk in ("original", "average") for s in range(5)]
def run(j):
    rd, rk, p, s = j
    env = dict(os.environ, PYTHONHASHSEED=str(s))
    t = time.time()
    r = subprocess.run(["nice", "-n", "10", "python3.14", "-B", "-s", str(S / "t1726_run.py"), rd, rk, p, repo, dl],
                       capture_output=True, text=True, env=env, cwd=repo)
    return j, r.returncode, r.stdout, r.stderr[-300:], time.time() - t
rows = ["reading,ranks,producer,seed,exit,sha256,seconds"]
res = {}
with ThreadPoolExecutor(2) as ex:
    for j, rc, so, se, dt in ex.map(run, jobs):
        rd, rk, p, s = j
        h = hashlib.sha256(so.encode()).hexdigest()[:16]
        rows.append(f"{rd},{rk},{p},{s},{rc},{h},{dt:.1f}")
        if s == 0:
            (out / "raw" / f"{rd}_{rk}_{p}_seed0.txt").write_text(so)
            if rc: (out / "raw" / f"{rd}_{rk}_{p}_seed0.err").write_text(se)
        print(rows[-1], flush=True)
(out / "runs.csv").write_text("\n".join(rows) + "\n")
