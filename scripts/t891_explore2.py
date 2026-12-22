"""T891 exploratory: placebo pair rules; counts and S on the real order (post hoc)."""
import sys, itertools
sys.argv = ['x', None, None, '0', 'g3']
sys.path.insert(0, '/home/sprite/w494/scripts')
import t891_recount as R
from collections import Counter
TARGET = {'ZL': (1401, 3900, -0.03291455841826269), 'IT': (1281, 3627, -0.016464483937093197)}


def placebo(pages, S, idx, need_orig_right, lines_mode, colmode, half):
    plac = []
    for pi, (page, lang, lines) in enumerate(pages):
        if lines_mode == 'all': L = len(lines); order = list(range(L))
        else:  # only lines with >=1 interior slots
            order = [j for j, ws in enumerate(lines) if len(ws) >= 3]; L = len(order)
        pos = {j: i for i, j in enumerate(order)}
        for j in order:
            ws = lines[j]
            n_int = len(ws) - 2
            for c in range(n_int - 1):
                a, b = idx[(pi, j, c)], idx[(pi, j, c + 1)]
                if S[a]['unread']: continue
                if need_orig_right and S[b]['unread']: continue
                j2 = order[(pos[j] + L // 2) % L] if half == 'floor' else order[(pos[j] + (L + 1) // 2) % L]
                cc = c + 1 if colmode == 'interior' else c + 2 - 1  # same index
                b2 = idx.get((pi, j2, cc))
                if colmode == 'sameslot_left':  # right word from column c (not c+1)
                    b2 = idx.get((pi, j2, c))
                if b2 is not None and not S[b2]['unread']:
                    plac.append((a, b2))
    return plac


def S_of(S, pairs):
    from t891_explore import J_pairs  # noqa
