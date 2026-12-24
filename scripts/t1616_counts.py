"""Token counts per manuscript, with no use of which word holds which mark."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1616_load as load
import t1616_marks as marks

OUT = Path(__file__).resolve().parents[1] / "results/t1616"


def main(dl):
    info = load.info(dl)
    print("# Token counts per manuscript\n")
    print("Words, abbreviated words and mid-line words are counted in lines with at least 4 words.\n")
    print("| ID | Language | Date | Form | Physical lines | Lines used | Words | Abbreviated | Share | Mid-line words |")
    print("|---|---|---|---|---:|---:|---:|---:|---:|---:|")
    for key, raw in load.corpus(dl).items():
        lines = [w for w in map(marks.words, raw) if len(w) >= 4]
        total = sum(map(len, lines))
        short = sum(map(marks.abbreviated, (w for line in lines for w in line)))
        print(f"| {key} | {' | '.join(info[key])} | {len(raw)} | {len(lines)} | {total} | {short} | "
              f"{short / total:.3f} | {total - 2 * len(lines)} |")
    (OUT / "SHA256SUMS").write_text(load.inputs(dl))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
