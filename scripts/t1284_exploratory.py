"""T1284 exploratory, beyond the rule: the non-herbal Currier A pages tested once each, no copies.
Usage: t1284_exploratory.py DL OUT"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1284_lib as L  # noqa: E402
from t1284_run import HEAD, READINGS, fmt, sets, write  # noqa: E402

dl, out = Path(sys.argv[1]), Path(sys.argv[2])
for reading in READINGS:
    _, other = sets(dl, reading)
    rows = L.test(other, f"1282:{reading}:other:perm")
    write(out / f"exploratory_other_{reading}.csv", ["units"] + HEAD, [[len(other)] + fmt(r) for r in rows])
    print(reading, "pages", len(other), "types", len(rows), "templates", len(L.templates(rows)))
