"""If a melody were dressed as words (fixed first/last glyphs as a frame), the inside of each word
should still step both ways. Rule fixed before running:
- frame glyph = sits at one word edge in >= 85% of its uses; variant 2 drops every word's ends.
- positive control: chant words with a fake frame (Q on 40% of words, N/M/Y on 90%) must recover
  ~0.90 after stripping; the 85% rule must find Q N M Y.
- verdict on the Voynich core: >= 0.80 melody-like; 0.5-0.8 text-like (undecided); < 0.5 one-way.
"""
import random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds, repeat_screen as rs, song_check as sc  # noqa: E401,E402
from scale_direction import balance  # noqa: E402

def frame_glyphs(words):
    tot, st, en = Counter(), Counter(), Counter()
    for w in words:
        for i, g in enumerate(w):
            tot[g] += 1; st[g] += i == 0; en[g] += i == len(w) - 1
    return {g for g in tot if tot[g] >= 50 and
            (st[g] / tot[g] >= 0.85 or en[g] / tot[g] >= 0.85)}

def strip_frame(words, frame):
    out = []
    for w in words:
        w = list(w)
        while w and w[0] in frame: w.pop(0)
        while w and w[-1] in frame: w.pop()
        if len(w) >= 2: out.append(w)
    return out

def strip_ends(words):
    return [list(w[1:-1]) for w in words if len(w) >= 4]

def dress(words, seed=0):
    r = random.Random(seed); out = []
    for w in words:
        w = list(w)
        if r.random() < 0.4: w = ["Q"] + w
        if r.random() < 0.9: w = w + [r.choice("NNMY")]
        out.append(w)
    return out

if __name__ == "__main__":
    vy = rs.voynich_by_language()
    chant = sc.melody_words(ds.chants(), "word")[:60_000]
    texts = [("Chant, plain (reference)", chant), ("Chant in a fake frame (control)", dress(chant)),
             ("Latin letters (reference)", [list(w) for w in rs.bible_words(rs.BIBLES / "Latin.xml")[:35_000]]),
             ("Voynich A", [sc.TOK.findall(w) for w in vy["A"]]), ("Voynich B", [sc.TOK.findall(w) for w in vy["B"]])]
    print("| Text | Frame glyphs found | Whole words | Frame stripped | Ends stripped |\n|---|---|---:|---:|---:|")
    for name, words in texts:
        fr = frame_glyphs(words)
        b0, b1, b2 = (balance(x)[0] for x in (words, strip_frame(words, fr), strip_ends(words)))
        print(f"| {name} | {' '.join(sorted(fr)) or 'none'} | {b0:.2f} | {b1:.2f} | {b2:.2f} |", flush=True)
