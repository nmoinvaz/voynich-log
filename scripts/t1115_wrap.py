"""T1115. Run a T829 script with one pool worker. Usage: t1115_wrap.py SCRIPT IVTFF_DIR OUTDIR [MODE]
The gate and the after-score plant are cut to the declared subset: ZL, arms match and junction.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t829_junction as j

if __name__ == "__main__":
    script = sys.argv.pop(1)
    j.WORKERS = 1
    mode = sys.argv[3] if len(sys.argv) > 3 else None
    if script == "after" or mode == "gate":
        j.t.FILES = {"ZL": j.t.FILES["ZL"]}
        j.ARMS = ("match", "junction")
    if script == "after":
        import t829_after
        t829_after.main()
    else:
        j.main()
