"""T738 check run after scoring: recount the segment rows with a second reader, and set each interval's
half-width beside the planted shift. Usage: t738_after.py REPO BIBLES SCRIPTS DL"""
import json
from math import isclose
from pathlib import Path
import re
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t667_length as prior
from t636_roles import row, table

glyphs = prior.old.lines.glyphs
OUT = Path(__file__).resolve().parents[1] / "results/t738"


def recount(path):
    found, lang = {}, {}
    for raw in open(path, encoding="utf-8"):
        head = re.match(r"<(f\w+)>.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
        line = re.match(r"<(f\w+)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not line or line[1] not in lang:
            continue
        text = re.sub(r"\[([^:\]]*)[^\]]*\]", r"\1", line[2])
        pieces = []
        for piece in text.split("<->"):
            piece = re.sub(r"<[^>]*>|[{}]", "", piece)
            tokens = [x for x in re.split(r"[.,]", piece.strip()) if x]
            if tokens:
                pieces.append([len(glyphs(x)) if re.fullmatch("[a-z]+", x) else 0 for x in tokens])
        for i, piece in enumerate(pieces):
            if sum(n > 0 for n in piece) < 3:
                continue
            for target, k, beyond in (("First", 0, pieces[:i]), ("Last", -1, pieces[i+1:])):
                if piece[k] and any(n for p in beyond for n in p):
                    at = k % len(piece)
                    others = [n for j, n in enumerate(piece) if n and j != at]
                    found.setdefault((lang[line[1]], target), []).append((piece[k], fmean(others)))
    return found


def main(argv):
    dl = Path(argv[4])
    saved = json.loads((OUT / "observed.json").read_text())
    print("# T738 · Checks after scoring")
    table("Second reader, segment rows", "Cell Target Targets Target-length Other-length D")
    for name in ("ZL3b", "IT2a"):
        found = recount(dl / "ivtff" / f"{name}-n.txt")
        for section in "AB":
            for target in ("First", "Last"):
                key, pairs = f"{name}-{section}", found[section, target]
                a, b = (fmean(x) for x in zip(*pairs))
                d = (a-b) / saved["traits"][key]["sd"]
                mine = saved["observed"][f"{key} {target} segment"]
                if len(pairs) != mine["targets"] or not all(
                        isclose(x, y, abs_tol=1e-9) for x, y in
                        ((a, mine["target_length"]), (b, mine["other_length"]), (d, mine["point"]))):
                    raise ValueError(f"recount differs: {key} {target} {len(pairs)} {a} {b}")
                row(key, target, len(pairs), f"{a:.3f}", f"{b:.3f}", f"{d:+.4f}")
    table("Interval half-width beside the planted shift", "Cell Target Scope Half-width Planted Found")
    for key in saved["traits"]:
        for target in ("First", "Last"):
            for scope in ("segment", "interior", "line"):
                o = saved["observed"][f"{key} {target} {scope}"]
                g = saved["gate"][f"{key} {target} {scope}"]
                row(key, target, scope, f"{(o['hi']-o['lo'])/2:.3f}", f"{abs(g['shift']):.3f}", g["found"])


if __name__ == "__main__":
    main(sys.argv)
