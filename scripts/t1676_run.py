"""T1676: run the census detached and at low priority; a second start resumes the finished parts.

Usage: t1676_run.py DL OUT
"""
import os
import sys
from pathlib import Path

dl, out = sys.argv[1], Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
if os.fork():
    sys.exit()
os.setsid()
log = os.open(out / "run.log", os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
os.dup2(os.open(os.devnull, os.O_RDONLY), 0)
os.dup2(log, 1)
os.dup2(log, 2)
census = str(Path(__file__).resolve().parent / "t1676_census.py")
if os.fork():
    status = os.waitstatus_to_exitcode(os.wait()[1])
    print("exit", status, flush=True)
    sys.exit()
os.nice(10)
os.execv(sys.executable, [sys.executable, "-I", "-B", census, dl, str(out)])
