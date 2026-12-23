"""Split share: one-off types that cut into two types each counted >= 5 times."""
from collections import Counter


def stats(words):
    c = Counter(words)
    common = {w for w, n in c.items() if n >= 5}
    one = [w for w, n in c.items() if n == 1]
    split = 0
    for w in one:
        for i in range(1, len(w)):
            if w[:i] in common and w[i:] in common:
                split += 1
                break
    return len(common), len(one), split, (split / len(one) if one else 0.0)
