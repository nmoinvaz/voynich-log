"""Pooled as-read and joined z with one unstated convention changed at a time (200 draws)."""
import argparse
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1347_convention as C  # noqa: E402

CASES = ("reviewed", "letters as glyphs", "no place class in the null", "unreadable words kept",
         "GC2a in its own alphabet")


def pooled(text, how, case):
    native = case == "GC2a in its own alphabet"
    C.UNIT = re.compile("[a-z]" if case == "letters as glyphs" else
                        r"@\d{3};|." if native else r"cth|ckh|cph|cfh|ch|sh|[a-z]")
    if case == "unreadable words kept":
        C.UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d{3};|.")
        readable = ".+"
    else:
        readable = "[^?]+" if native else "[a-z]+"
    paras, _ = C.parse(text, how, readable=readable)
    z = [C.cell(C.Table(paras[l], {}, case != "no place class in the null"),
                random.Random(C.SEEDS[l]), False) for l in C.LANGS]
    return [round((z[0][h] + z[1][h]) / 2, 3) for h in (0, 1)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--table", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    table = json.loads(args.table.read_text())["GC"]
    zl = (args.data / "ZL3b-n.txt").read_text(encoding="utf-8").splitlines()
    gc = (args.data / "GC2a-n.txt").read_text(encoding="utf-8").splitlines()
    eva = [C.render(raw, table) for raw in gc]
    result = {}
    for case in CASES:
        for reading, text in (("ZL", zl), ("GC2a", gc if case == CASES[-1] else eva)):
            if case == CASES[-1] and reading == "ZL":
                continue
            result[f"{case}|{reading}"] = {how: pooled(text, how, case) for how in C.HOW}
            print(case, reading, result[f"{case}|{reading}"], flush=True)
    args.out.write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main()
