"""Exploratory, decides nothing: B's word types at equal word counts."""
import t1565_recount as R

text, names = R.load()
half = {h: [w for pg, (_, q) in zip(text["B"], names["B"]) if (1 if q % 2 else 2) == h
            for para in pg for l in para for w in l] for h in (1, 2)}
n = min(map(len, half.values()))
a, b = (len(set(half[h][:n])) for h in (1, 2))
print(f"first {n} words of each B half: {a} and {b} types; difference {b - a}, 25% of half 1 = {a / 4:.0f}")
