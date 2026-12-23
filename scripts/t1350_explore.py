"""Exploratory: the blind plant reading (one set of shuffles, planted p replaced) on the final lines."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1350_core import Table, classes, code, gate_common
from t1350_load import manuscripts
from t1350_recount import middle_sorted

for key, raw in manuscripts(Path(sys.argv[1])).items():
    hidden = middle_sorted(code(raw, classes(raw)))
    table = Table(hidden)
    print(key, sum(v >= 16 for v in gate_common(table, hidden).values()), flush=True)
