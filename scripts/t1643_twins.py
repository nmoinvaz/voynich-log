"""T1643: list the twins from type counts alone. No page of any token is kept.

A frame is a word with the vowel after one ch or sh left open. A twin group is a frame with two or more
vowel forms of at least MIN_TYPE tokens each.

Usage: t1643_twins.py DL OUT
"""
import hashlib, json, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1632_lib as L  # noqa: E402

MIN_TYPE = 20


def words(dl, name):
    """Paragraph tokens in file order as (page, word), read and rendered as T1632 did."""
    path = Path(dl) / "ivtff" / f"{name}-n.txt"
    if hashlib.sha256(path.read_bytes()).hexdigest() != L.FILES[name]:
        raise SystemExit(f"{name}: unexpected SHA-256")
    table = json.loads((L.ROOT / "results/t442/t442b_tables.json").read_text())["GC"] if name == "GC2a" else None
    meta, loci = L.V.read(path)
    out = [(locus["page"], L.V.eva_word(t, table) if table else "".join(t))
           for locus in loci if locus["ltype"][0] == "P" for t in locus["toks"]]
    return meta, out


def groups(types):
    """Twin groups as (frame, {vowel: tokens}), most tokens first, and the frames set aside for sharing a type."""
    frames = {}
    for word, n in types.items():
        if n < MIN_TYPE or "?" in word: continue
        for m in L.MATCH.finditer(word):
            frame = word[:m.start(1)] + "_" + word[m.end(1):]
            frames.setdefault(frame, {})[m[1]] = n
    taken, kept, aside = set(), [], []
    for frame, forms in sorted(frames.items(), key=lambda f: (-sum(f[1].values()), f[0])):
        if len(forms) < 2: continue
        members = {frame.replace("_", v) for v in forms}
        row = dict(frame=frame, forms={v: forms[v] for v in L.VOWELS if v in forms})
        if members & taken: aside.append(row)
        else:
            taken |= members
            kept.append(row)
    return kept, aside


def main(dl, out):
    report = {}
    for name in ("GC2a", "ZL3b"):
        kept, aside = groups(Counter(w for _, w in words(dl, name)[1]))
        report[name] = dict(min_type_tokens=MIN_TYPE, groups=kept, set_aside=aside)
        print(name, len(kept), "groups,", sum(sum(g["forms"].values()) for g in kept), "tokens,", len(aside), "set aside")
        for g in kept: print("  ", g["frame"], g["forms"])
        for g in aside: print("   aside", g["frame"], g["forms"])
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
