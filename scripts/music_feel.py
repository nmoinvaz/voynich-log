"""Exploratory: why does version B on the Voynich sound more like a song than on Macer?
Measured on the rendered note sequences: rhythm steadiness (spread of notes per word), a word's tune
coming back within the next 20 words, and 4-note motifs recurring within the last 32 notes.
Usage: music_feel.py ZL_FILE FOLIO OUT_DIR DL"""
import random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import b_control as bc, datatypes_screen as ds, group_songs as gr, guido_songs as gs, neume_test as nt, variants as va  # noqa
from sonify import TOK, lines_of  # noqa: E402

def feel(tunes):
    """tunes: list of per-word note lists (scale degrees), in order."""
    lens = [len(t) for t in tunes if t]
    m = sum(lens) / len(lens); cv = (sum((x - m) ** 2 for x in lens) / len(lens)) ** .5 / m
    back = sum(tuple(t) in {tuple(u) for u in tunes[max(0, i - 20):i]} for i, t in enumerate(tunes) if t) / len(lens)
    flat = [x for t in tunes for x in t]; seen, hit = {}, 0
    grams = [tuple(flat[i:i + 4]) for i in range(len(flat) - 3)]
    for i, g in enumerate(grams):
        hit += i - seen.get(g, -10 ** 9) <= 32; seen[g] = i
    return m, cv, back, hit / len(grams)

def tunes_of(lines, neumes):
    played = gr.neume_play(lines, bc.table_for(lines, neumes), True)
    inv = {gr.midi(d): d for d in range(-14, 21)}
    return [[inv[m] for m, _ in notes] for line in played for _, notes in line]

if __name__ == "__main__":
    zl, folio = sys.argv[1], sys.argv[2]
    va.rs.REPO = Path(zl).resolve().parents[2]; ds.DL = Path(sys.argv[4])
    rows = ds.chants()
    neumes = [s for s, _ in Counter(t for w in nt.neume_words(rows, "shape+entry") for t in w).most_common()]
    page = lines_of(zl, folio, 999)
    n = sum(len(l) for l in page)
    macer, k = [], 0
    for l in gs.macer_lines(10 ** 6):
        macer.append(l); k += len(l)
        if k >= n: break
    words = [w for l in page for w in l]; random.Random(0).shuffle(words); it = iter(words)
    shuffled = [[next(it) for _ in l] for l in page]
    real = [[nt.PITCH.index(c) for nm in w for c in nm] for w in nt.neume_words(rows, "pitch")[:n * 20]]
    print("| Melody | Notes per word | Rhythm spread (lower = steadier) | Word tune back within 20 words | 4-note motif back within 32 notes |\n|---|---:|---:|---:|---:|")
    for name, tunes in ((f"Voynich {folio} (B)", tunes_of(page, neumes)), ("Same page, words shuffled (B)", tunes_of(shuffled, neumes)),
                        ("Macer, Latin (B)", tunes_of(macer, neumes)), ("Real chant (sung words)", real)):
        m, cv, back, motif = feel(tunes)
        print(f"| {name} | {m:.1f} | {cv:.2f} | {back:.0%} | {motif:.0%} |")
