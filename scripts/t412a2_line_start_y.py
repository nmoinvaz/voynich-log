"""T412a2: T412a rerun with a plant that can reach its strength. In T412a the Latin A plant (d -> s) ran out of line-initial d
words (rate capped at 1.00), so s was not tripled and the positive control failed. Here the Latin plant rewrites e-words (et, est:
the commonest initial letter) as m-words; German keeps d -> m. A plant whose rate would exceed 1 now fails as a control.
Everything else (units, candidates, reps, decision rule) is T412a's, fixed there before running.
Post hoc: the Voynich numbers were seen as exploratory in T412a before this rerun, so its Voynich reading is labeled post hoc.
Usage: t412a2_line_start_y.py REPO BIBLES WORK DL OUT.md"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t412a_line_start_y as t  # noqa: E402

if __name__ == "__main__":
    t.main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]), {"Latin": ("e", "m"), "German": ("d", "m")},
           head="## T412a2: is line-initial y another glyph's line-start form? (plant fixed, post hoc)\n", need_rate=True)
