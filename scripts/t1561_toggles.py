"""T1561: undo one unstated step of T520's code at a time, on own seeds. Args: outdir."""
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1561_code as C
import t1561_load as L
import t1561_recount as R

VARIANTS = {"code": {}, "no-backoff": {}, "keep-unreadable-words": {"drop": False},
            "tilde-splits": {"tilde_joins": False},
            "start-from-%-only": {"marker_starts": False}}


def main():
    outdir = Path(sys.argv[1])
    null = R.Null()
    full = C.OA_LEVELS, C.MIN_BASE
    out = {}
    for name, options in VARIANTS.items():
        C.OA_LEVELS, C.MIN_BASE = ((C.FULL, C.NONE), 1) if name == "no-backoff" else full
        pages = C.load(**options)
        classes = R.final_classes(pages)
        anchors = L.anchors(pages)
        row = {"glyphs": anchors["glyphs"], "o_mean": anchors["o_mean"],
               "a_lopo_sd": statistics.stdev(C.oa_columns(pages)["a"]),
               "first_lines": sum(ln["first"] for p in pages for ln in p["lines"])}
        for f in (0.0, 0.05, 0.09, 0.10):
            cells = C.draws(pages, null, classes, "oa", f, "own")
            row[f"{f:.2f}"] = {n: c["p01"] for n, c in cells.items()}
        out[name] = row
        print(name, json.dumps(row, sort_keys=True))
    (outdir / "toggles.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")


main()
