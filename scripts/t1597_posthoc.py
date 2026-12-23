"""T1597 post hoc, not deciding: staff or page breaks inside a word. The reviewed parser ends a word at
them; here such a break is ignored and the chants are aligned again. Usage: t1597_posthoc.py CHANT_CSV OUT_DIR"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1597_recount as rc  # noqa: E402


def join_midword(vol):
    def fix(m):
        longest = max(len(m[1]), len(m[2]))
        return m[0] if longest >= 3 else "-" * longest
    return re.sub(r"(-*)7+(-*)", fix, vol)


def main():
    rc.below_normal()
    rows = rc.read_rows(sys.argv[1])
    marks = [rc.melody_marks(r[2]) for r in rows]
    fixed = [rc.melody_marks(join_midword(r[2])) for r in rows]
    split = {g: 0 for g in rc.GENRES}
    for (genre, text, _, _), old, new in zip(rows, marks, fixed):
        if genre in split:
            n = len(rc.text_words(text, "delete", "join")[0])
            split[genre] += n >= 8 and n == len(old) and len(new) != len(old)
    result = {"aligned_by_a_split_word": split}
    for name, change in (("code", {"barline": "melody"}), ("stated", {})):
        chants, across, within = rc.build(rows, fixed, {**rc.BASE, **change})
        res = {}
        for g in rc.GENRES:
            a, w = across[g], within[g]
            row = {"chants": chants[g], "pairs": len(a), "kept": None}
            if len(a) >= 200:
                row["kept"] = round(rc.kept(a, w, 1, range(5))[2], 2)
                reps = rc.replicates(a, w)
                row.update({k: round(reps[k], 2) for k in ("mean", "p025", "p975")})
            res[g] = row
        result[name] = res
    text = json.dumps(result, indent=1, sort_keys=True) + "\n"
    (Path(sys.argv[2]) / "posthoc.json").write_text(text, encoding="utf-8", newline="\n")
    print(text)


main()
