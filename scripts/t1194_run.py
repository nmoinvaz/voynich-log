"""T1194: run T835's own scripts with one pool worker.

Usage: t1194_run.py clumps IVTFF_DIR OUTDIR fixture|gate|placebo|score
       t1194_run.py chance IVTFF_DIR OUTDIR
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t835_clumps as c

c.WORKERS = 1  # with the parent, two processes

if __name__ == "__main__":
    if sys.argv.pop(1) == "chance":
        import t835_chance
        t835_chance.main()
    else:
        c.main()
