"""T1142: effect of each unstated convention, changed one at a time from T430's.

usage: t1142_toggles.py DATA_DIR OUT_CSV
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1142_recount as R  # noqa: E402

RUNS = 10
BASE = dict(R.DEFAULTS, **R.REVIEWED)
CHANGES = (("none", None), ("words", "any"), ("tilde", "gap"), ("comma", "join"), ("gap", "cross"),
           ("langs", "all"), ("pages", "any"), ("loci", "all"), ("stratum", "page"))


def main():
    R.lower_priority()
    data_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    rows = ["convention,alternative,transcription,pairs,excess,pen_S,pen_p,stolfi_S,stolfi_p"]
    for key, alternative in CHANGES:
        opt = dict(BASE)
        if alternative:
            opt[key] = alternative
        for name, filename in R.TRANSCRIPTIONS:
            data = R.Data(R.parse(data_dir / filename, opt))
            runs = [R.one_run(data, name, r, opt) for r in range(RUNS)]
            v = {(label, q): value for label, q, value, _ in R.summarize(runs)}
            rows.append(f"{key},{alternative or ''},{name},{data.n},{v['glyph', 'excess']:.5f},"
                        f"{v['pen', 'S']:.4f},{v['pen', 'p']:.4f},"
                        f"{v['stolfi', 'S']:.4f},{v['stolfi', 'p']:.4f}")
            print(rows[-1], flush=True)
    out.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
