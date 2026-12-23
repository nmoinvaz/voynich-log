"""Run T380's script unchanged with each J.z value logged, to see its unrounded z. Usage: t1043_raw.py RAW.json <T380 args>"""
import json, runpy, sys
from pathlib import Path

d = Path(__file__).resolve().parent; sys.path.insert(0, str(d))
out = Path(sys.argv.pop(1)); sys.argv[0] = str(d / "t380_reset_without_forms.py")
import t328_gap_junction as J  # noqa: E402

z0, log = J.z, []


def z(P, r):
    v = z0(P, r); log.append((len(P), v)); return v


J.z = z
runpy.run_path(sys.argv[0], run_name="__main__")
out.write_text(json.dumps(log))
