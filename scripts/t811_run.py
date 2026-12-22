"""T811: T646's jobs with FG2a or CD2a served in ZL's place, as T646 served GC2a. Plan: results/t811/plan.md.

Usage: t811_run.py REPO BIBLES WORK DL OUTDIR FG|CD JOB [JOB ...]

The jobs are told the reading is "GC", so T646's handling of a non-ZL reading applies and its logs say GC.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import t442_load as G  # noqa: E402
import t646_run as R  # noqa: E402

GC_FILE, NATIVE, TABLES = R.gc_file, dict(G.NATIVE), G.tables


def serve(key):
    """A replacement for T646's gc_file that renders the key's transcription, with the same gap flags."""
    def write(dl, out, inside=False):
        text = (Path(dl) / "ivtff" / NATIVE[key]).read_text(encoding="utf-8")
        table = dict(TABLES()[key])
        for i, pair in enumerate(G.DIGRAPHS.get(key, ())):  # one unit per digraph, as T742 reads them
            code = f"@{200 + i:03d};"
            if code in text:
                raise ValueError(f"{code} already used in {NATIVE[key]}")
            text, table[code] = text.replace(pair, code), table.get(pair, "?")
        source = Path(out).with_suffix(".native")
        source.write_text(text, encoding="utf-8")
        G.NATIVE["GC"], G.tables = str(source.resolve()), lambda: {"GC": table}
        try:
            return GC_FILE(dl, out, inside)
        finally:
            G.NATIVE["GC"], G.tables = NATIVE["GC"], TABLES
    return write


def main():
    key = sys.argv[6]
    R.gc_file, sys.argv[6] = serve(key), "GC"
    R.main()


if __name__ == "__main__":
    main()
