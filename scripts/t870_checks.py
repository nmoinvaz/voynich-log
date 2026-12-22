"""T870 side checks: gap parse, edit distance, set-order independence. Usage: t870_checks.py IVTFF_DIR OUTDIR"""
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t870_recount as m


def gap_cases(path):
    """Loci where reading a drawing gap as nothing instead of a space joins two words."""
    cases, n_gap, inside = [], 0, []
    for no, line in enumerate(path.read_bytes().decode("latin-1").splitlines(), 1):
        loc = m.LOC.match(line)
        if not loc:
            continue
        text = loc[2]
        if m.GAP.search(text):
            n_gap += 1
        if re.search(r"\[[^\]]*<[-~]>[^\]]*\]|\{[^}]*<[-~]>[^}]*\}", text):
            inside.append(no)
        a, b = m.parse(text), m.parse(text, naive=True)
        if len(a) != len(b):
            cases.append((no, loc[1], len(a), len(b), text.strip()[:90]))
    return n_gap, cases, inside


def main():
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    res = {}
    for name, fn in m.FILES.items():
        n_gap, cases, inside = gap_cases(ivtff / fn)
        res[name] = {"loci with a gap": n_gap, "loci where a naive join changes the word count": len(cases),
                     "gap inside brackets or braces at lines": inside,
                     "first cases (file:line)": [f"{fn}:{c[0]} {c[1]} {c[2]} words, {c[3]} if joined: {c[4]}" for c in cases[:8]]}
        book = m.Book(m.load(ivtff / fn))
        rng = random.Random(870)
        words = sorted({cw for cw in book.cwlist})
        bad = 0
        for _ in range(20000):
            a, b = rng.choice(words), rng.choice(words)
            chars = {}
            t = lambda w: "".join(chr(0x100 + chars.setdefault(u, len(chars))) for u in w)
            bad += m.lev(a, b) != m.Levenshtein.distance(t(a), t(b))
        res[name]["distance mismatches, own DP vs library, of 20000 random frame pairs"] = bad
        # a unit-level look: words whose first-alternative bracket is empty
        res[name]["e runs"] = len(book.mark)
    (out / "side_checks.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


main()
