"""Why GC2a's forecast failed. Sizes and permutations of sizes only, no page score.

Usage: t1686_gc2a_why.py DL
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1686  # noqa: E402


def main():
    out = {}
    for name in ("IT2a", "GC2a"):
        design = t1686.load(sys.argv[1], name)
        sizes, pages = t1686.committed_sizes(sys.argv[1], name, design, ROOT / "results" / "t1686")
        frame = t1686.Frame(pages, sizes)
        out[name] = {lang: {"pages": len(f["pages"]),
                            "words_per_line": [round(sizes[p]["words_per_line"], 2) for p in f["pages"]]
                            if len(f["pages"]) < 10 else None}
                     for lang, f in frame.langs.items()}
        for lang, f in frame.langs.items():
            if len(f["pages"]) >= 10:
                continue
            # rho is exactly 1 or -1 when the score ranks agree or reverse the size ranks
            same = sum(x == f["x"] for x in f["perms"])
            out[name][lang]["perms_equal_to_observed_order"] = same / len(f["perms"])
    t1663.dump(ROOT / "results" / "t1686", "gc2a_forecast_why.json", out)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
