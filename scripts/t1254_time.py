"""T1254: time one small step of T494 (init and one grid cell of 20 draws). Prints times only, no scores."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
repo, bib, dl = (Path(a).expanduser().resolve() for a in sys.argv[1:4])
# imported modules read REPO BIBLES WORK DL from the command line, as in T494's run.sh
sys.argv[1:] = [str(repo), str(bib), str(Path(__file__).parent), str(dl)]
import t494_split_tolerance as M
M.T.ARGS = (repo, bib, dl)
t0 = time.process_time(); M.init(M.T.ARGS); t1 = time.process_time()
M.grid_job(("count", 2, "line", "A", 2, 1.0)); t2 = time.process_time()
print(f"init {t1 - t0:.2f} s, one grid job (20 draws) {t2 - t1:.2f} s")
