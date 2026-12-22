"""T541 exploratory: share of adjacent word pairs whose joined form is slot-regular, Voynich and f 0 cipher.
Usage: t541_voynich_pairs.py REPO BIBLES WORK DL OUTDIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import scorecard as SC  # noqa: E402
import t463_slots as S  # noqa: E402

mx.setup(Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve())
RES = Path(__file__).resolve().parent.parent / "results"


def regular(w):
    s = S.eva_to_slot("".join(w))
    return bool(s) and S.classify_word(s)[0] == "R"


def shares(lines):
    pairs = [(a, b) for ln in lines for a, b in zip(ln, ln[1:])]
    both = [(a, b) for a, b in pairs if regular(a) and regular(b)]
    return [sum(regular(tuple(a) + tuple(b)) for a, b in p) / len(p) for p in (pairs, both)]


print("| Text | Section | All adjacent pairs that join regular | Pairs of two regular words that do |\n|---|---|---:|---:|")
for L in "AB":
    voy = [ln for pg in SC.structure(L) for para in pg for ln in para]
    cip = [json.loads(x) for x in (RES / f"t539/{L}_seed630.lines.jsonl").read_text().splitlines()]
    for name, lines in (("Voynich", voy), ("Cipher, f 0 (T539 seed 630)", cip)):
        a, b = shares(lines)
        print(f"| {name} | {L} | {a:.1%} | {b:.1%} |")
