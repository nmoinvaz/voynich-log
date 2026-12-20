"""Voynich as German organ tablature, exploratory, rule fixed before running (2026-12-17).
Tablature writes a pitch as a letter (note within the octave) plus marks (octave). Reading: base
glyph = pitch letter, a following run of i or e = octave marks. Test: steps between pitch letters
inside words must go both ways, as in melody. Two-way balance as in scale_direction.py.
Control: chant notes reduced to letters a-g (octave dropped) must stay two-way (>= 0.7).
Rule: the tablature reading survives only if Voynich balance >= 0.5."""
import re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds, repeat_screen as rs, song_check as sc, scale_direction as sd  # noqa: E401,E402

def letters(word, marks):
    toks = sc.TOK.findall(word)
    return [t for t in toks if t not in marks]

vy = rs.voynich_by_language()
NAME = dict(zip("9abcdefghjklmnopqrs", "GABCDEFGABCDEFGABCD"))
chant = [[NAME[n] for n in w] for w in sc.melody_words(ds.chants(), "word")[:60_000]]
print("| Text | Marks dropped | Two-way balance | Busiest neighbor pairs |\n|---|---|---:|---|")
b, s = sd.balance(chant); print(f"| Chant, pitch letters A-G (control) | octave | {b:.2f} | {s} |")
for L in "AB":
    for marks in ({"i", "e"}, {"i", "e", "o", "a", "y"}):
        b, s = sd.balance([letters(w, marks) for w in vy[L]])
        print(f"| Voynich {L} | {' '.join(sorted(marks))} | {b:.2f} | {s} |")
