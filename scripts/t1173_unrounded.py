"""Print T728's report with every interval at full precision, to check quoted roundings."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t728_thirds as new
from t714_glyphs import boot

interval = new.gap.interval


def full(pages):
    bounds, empty = interval(pages)
    print("contrast", *(repr(float(x)) for x in bounds), file=sys.stderr)
    return bounds, empty


new.fmt = lambda values: [repr(float(x)) for x in boot.interval(values)]
new.gap.interval = full
new.main(Path(sys.argv[4]), argparse.Namespace(control=False, mutate=None))
