"""T1571, post hoc and not deciding: how much of T117 rests on word alignment.
Usage: t1571_align.py CHANT_CSV OUT"""
import re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1571_recount import (BASE, MARK, below_normal, load, mean_sd, one_run, pair_sets, rows,  # noqa: E402
                           text_words)


def melody_ignore(vol):
    """Split words at 3+ hyphens only; a break inside a word is ignored."""
    vol = re.sub(r"[iIwxyzWXYZ0128]", "", re.sub(r"^1", "", vol))
    out, notes, marks, pending = [], [], set(), set()
    for tok in re.findall(r"77|[34567]|-+|[9a-sA-S]+", vol):
        if tok in MARK:
            pending.add(MARK[tok])
        elif tok[0] == "-":
            if len(tok) >= 3 and notes:
                out.append((marks, "".join(notes).lower()))
                notes, marks = [], set()
        else:
            if not notes:
                marks |= pending
            pending = set()
            notes.append(tok)
    if notes:
        out.append((marks, "".join(notes).lower()))
    return out


def report(name, chants, readings, lines):
    for reading in readings:
        sets = pair_sets(chants, BASE, reading)
        for layer, label in enumerate(("lyrics", "melody")):
            if reading == "stated" and layer:
                continue
            for kind in ("bar", "staff"):
                if reading == "stated" and kind == "staff":
                    continue
                shares = [one_run(sets, kind, layer, s, range(5 * s, 5 * s + 5)) for s in range(200)]
                mean, sd = mean_sd(shares)
                lines.append(f"{name}, {reading}, {label} {kind}: {len(chants)} chants, {len(sets[kind])} pairs, "
                             f"kept mean {mean:.2f} sd {sd:.2f} seed1 "
                             f"{one_run(sets, kind, layer, 1, range(5)):.2f}")
                print(lines[-1], flush=True)


def main(path, out):
    below_normal()
    base = load(path, BASE)
    code = {(p[2], p[3]) for p in pair_sets(base, BASE, "code")["bar"]}
    stated = {(p[2], p[3]) for p in pair_sets(base, BASE, "stated")["bar"]}
    only, other = code - stated, stated - code
    shifted = sum((line, i - 1) in other or (line, i + 1) in other for line, i in only)
    whole, ignore = {}, []
    for line, text, vol in rows(path):
        tw, bars = text_words(text, BASE)
        mw = melody_ignore(vol)
        if len(tw) >= 8 and len(tw) == len(mw):
            ignore.append((line, tw, bars, mw))
        whole[line] = [n for _, n in mw]
    clean = [c for c in base if [n for _, n in c[3]] == whole[c[0]]]
    broken = {c[0] for c in base} - {c[0] for c in clean}
    lines = [f"Volpiano-only barline pairs: {len(only)}, of them in chants with a word split at a break: "
             f"{sum(line in broken for line, _ in only)}, with a `|`-only pair one word away: {shifted}",
             f"aligned chants with a word split at a break: {len(broken)} of {len(base)}"]
    print("\n".join(lines))
    report("no split word", clean, ("code", "stated"), lines)
    report("mid-word break ignored", ignore, ("code", "stated"), lines)
    Path(out).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


main(*sys.argv[1:3])
