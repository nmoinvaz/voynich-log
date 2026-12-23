"""T1679: how many run-length twin tokens T1663 also scored, counts only. Usage: t1679_overlap.py DL"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1663  # noqa: E402
import t1679  # noqa: E402


def main():
    dl = sys.argv[1]
    theirs = t1663.twin_index()
    out = {}
    for name in ("IT2a", "GC2a"):
        mine = t1679.twin_index(t1679.twin_lists(name))
        words = [w for _, _, lines in t1663.read_pages(dl, name) for _, _, ws in lines for w in ws[1:-1] if w in mine]
        out[name] = {"run_length_tokens": len(words), "also_in_a_t1663_twin": sum(w in theirs for w in words)}
        print(name, out[name])
    t1663.dump(t1679.ROOT / "results" / "t1679", "overlap.json", out)


if __name__ == "__main__":
    main()
