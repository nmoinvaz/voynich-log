"""Post hoc addition to scale_test.py: are the neighbor steps two-way (melody: up and down)
or one-way (slot order inside words)? Balance per neighbor pair = 2*min(ab, ba)/(ab+ba),
weighted by pair count: 1 = as often down as up, 0 = only one direction."""
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds, repeat_screen as rs, song_check as sc, scale_test as st  # noqa: E401,E402

def balance(words):
    c = Counter(s for w in words for s in w); n = sum(c.values())
    syms = sorted(s for s, v in c.items() if v / n >= 0.005); t = st.transitions(words, set(syms))
    order, _ = st.best_order(syms, t)
    pairs = [(order[i], order[i + 1]) for i in range(len(order) - 1)]
    tot = sum(t[a, b] + t[b, a] for a, b in pairs)
    bal = sum(2 * min(t[a, b], t[b, a]) for a, b in pairs) / tot
    worst = sorted(pairs, key=lambda p: -(t[p] + t[p[::-1]]))[:5]
    return bal, ", ".join(f"{a}>{b} {t[a, b]}/{b}>{a} {t[b, a]}" for a, b in worst)

if __name__ == "__main__":
    vy = rs.voynich_by_language(); ch = ds.chants()
    print("| Text | Two-way balance | Busiest neighbor pairs (count each way) |\n|---|---:|---|")
    for name, words in [("Chant notes", sc.melody_words(ch, "word")[:60_000]),
                        ("Voynich A", [sc.TOK.findall(w) for w in vy["A"]]),
                        ("Voynich B", [sc.TOK.findall(w) for w in vy["B"]]),
                        ("Latin letters", [list(w) for w in rs.bible_words(rs.BIBLES / "Latin.xml")[:35_000]])]:
        b, s = balance(words); print(f"| {name} | {b:.2f} | {s} |")
