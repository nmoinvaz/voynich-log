"""Run t798_spans.audit unchanged, writing its CSVs to results/t1231/replay."""
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import t798_spans

DEST = HERE.parent/"results/t1231/replay"


def save(name,header,rows):
    with (DEST/(name+".csv")).open("w",newline="") as stream:
        w = csv.writer(stream,lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


t798_spans.save = save
DEST.mkdir(parents=True,exist_ok=True)
t798_spans.audit(Path(sys.argv[1]),sys.argv[2] if len(sys.argv)>2 else "")
