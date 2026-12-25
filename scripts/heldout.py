"""Held-out score: how well a generator's text predicts manuscript pages it never saw.

A glyph 4-gram model (interpolated Kneser-Ney) is trained on text and scored, in bits per symbol, on the
even-numbered pages of a section. A generator reads only the odd pages: their layout, their commonest words and
their junction counts. The reference is the same model trained on the odd pages themselves.
Usage: python3.14 -B -s scripts/heldout.py selftest"""
import collections, math, statistics, sys
from itertools import islice
from pathlib import Path
ARGS = sys.argv[1:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import copyjunction as C  # noqa: E402
import vx  # noqa: E402

ORDER, BOS, EOS, SP = 4, "^", "$", "_"


def symbols(lines):
    """Lines of EVA words, one symbol list per line: glyphs, '_' between words, '$' at the end."""
    out = []
    for line in lines:
        s = []
        for w in (w for w in line if w):
            if s: s.append(SP)
            s += vx.glyphs(w)
        if s: out.append(s + [EOS])
    return out


class KN:
    """Interpolated Kneser-Ney over symbol sequences, one discount per order."""

    def __init__(self, seqs, order=ORDER):
        self.n = order
        top = collections.Counter()
        for s in seqs:
            top.update(self._grams(s))
        self.counts = {order: top}
        for k in range(order - 1, 0, -1):
            self.counts[k] = collections.Counter(g[1:] for g in self.counts[k + 1])
        self.tot, self.typ, self.d = {}, {}, {}
        for k, c in self.counts.items():
            tot, typ = collections.Counter(), collections.Counter()
            for g, v in c.items():
                tot[g[:-1]] += v; typ[g[:-1]] += 1
            n1 = sum(v == 1 for v in c.values()); n2 = sum(v == 2 for v in c.values())
            self.tot[k], self.typ[k], self.d[k] = tot, typ, min(max(n1 / (n1 + 2 * n2), .1), .9) if n1 + n2 else .75
        self.vocab = {g[-1] for g in self.counts[1]}

    def _grams(self, s):
        p = [BOS] * (self.n - 1) + s
        return zip(*(islice(p, i, None) for i in range(self.n)))

    def prob(self, w, h, V):
        p = 1 / V
        for k in range(1, self.n + 1):
            ctx = tuple(h[len(h) - k + 1:]) if k > 1 else ()
            t = self.tot[k].get(ctx)
            if not t: continue
            d = self.d[k]
            p = max(self.counts[k].get(ctx + (w,), 0) - d, 0) / t + d * self.typ[k][ctx] / t * p
        return p

    def bits(self, seqs):
        V = len(self.vocab | {x for s in seqs for x in s}) + 1
        total, n = 0.0, 0
        # V is fixed for this call. Subtract in input order to preserve rounding.
        logs = {}
        for s in seqs:
            for gram in self._grams(s):
                if gram not in logs:
                    logs[gram] = math.log2(self.prob(gram[-1], gram[:-1], V))
                total -= logs[gram]
                n += 1
        return total / n


def halves(pages, swap=False):
    """Odd-numbered pages to fit on and even-numbered pages to score; with swap, the reverse, less the first page,
    which has no page before it."""
    return (pages[1::2], pages[2::2]) if swap else (pages[0::2], pages[1::2])


def lines_of(pages):
    return [[w for w in l if w] for p in pages for l in p if any(l)]


class Scribe:
    """The copying scribe of scripts/copyjunction.py, fed from the given pages only."""

    def __init__(self, mods, pages):
        self.F1, self.pages = mods[0], pages
        mep = [[len([w for w in l if w]) for l in p] for p in pages]
        self.mep = [p for p in ([n for n in p if n] for p in mep) if len(p) >= 2]
        self.res = collections.Counter(w for p in pages for l in p for w in l if w).most_common(C.T287["reserve"])
        self.J = C.Junction(C.glyph_pages(pages))

    def write(self, beta, c, seed, mep=None):
        R = dict(C.T287)
        for k in C.COPY_KEYS: R[k] = C.T287[k] * c
        return C.fabriquer(self.F1, mep or self.mep, self.res, R, seed, C.PREV, C.NEAR, self.J, beta)

    def fit(self, beta, c, seeds=(1, 2), iters=6, damp=.7):
        """Reweight the reserve until the scribe's word frequencies match its pages' (a fixed point of fitting).
        Returns the total variation between the two over the reserve words, before and after."""
        target = collections.Counter(w for p in self.pages for l in p for w in l if w)
        N, words = sum(target.values()), [w for w, _ in self.res]
        tv = []
        for i in range(iters + 1):
            out = collections.Counter(w for s in seeds for p in self.write(beta, c, s) for l in p for w in l if w)
            M = sum(out.values())
            tv.append(sum(abs(target[w] / N - out[w] / M) for w in words) / 2)
            if i == iters: break
            self.res = [(w, x * ((target[w] / N) / max(out[w] / M, .5 / M)) ** damp) for w, x in self.res]
        return tv[0], tv[-1]


def _from_memory():
    """copyjunction.fabriquer with one change: the previous page's words start as prev0, not empty."""
    import inspect
    src = inspect.getsource(C.fabriquer)
    a = "def fabriquer(F1, mise_en_page, reserve, R, graine, v, L=None, J=None, beta=0):"
    b = "pages = []; prev = []"
    assert src.count(a) == 1 and src.count(b) == 1
    src = src.replace(a, a.replace("fabriquer(", "fabriquer_from(").replace("beta=0)", "beta=0, prev0=())"))
    ns = dict(vars(C))
    exec(src.replace(b, "pages = []; prev = list(prev0)"), ns)
    return ns["fabriquer_from"]


FROM = _from_memory()


def continued(S, beta, c, seed, pages, swap=False):
    """Each scored page written by the scribe with the real page before it as its memory and layout."""
    R = dict(C.T287)
    for k in C.COPY_KEYS: R[k] = C.T287[k] * c
    out = []
    for i in range(2 if swap else 1, len(pages), 2):
        before = pages[i - 1]
        mep = [[n for n in (len([w for w in l if w]) for l in before) if n]]
        words = [w for l in before for w in l if w]
        out += FROM(S.F1, mep, S.res, R, seed * 1000 + i, C.PREV, C.NEAR, S.J, beta, prev0=words)
    return out


def cgap(mods, pages, beta, c, seeds, swap=False):
    """Continuation gap: bits per symbol on the even pages of a model trained on the scribe's continued pages,
    less a model trained on the odd pages. The scribe reads only the odd pages."""
    fit, test = halves(pages, swap)
    S, ref = Scribe(mods, fit), score(fit, test)
    vals = [score(continued(S, beta, c, s, pages, swap), test) - ref for s in seeds]
    return statistics.mean(vals), max(vals) - min(vals), ref


def score(train_pages, test_pages):
    return KN(symbols(lines_of(train_pages))).bits(symbols(lines_of(test_pages)))


def gap(mods, fit, test, beta, c, seeds, refit=True):
    """Mean bits per symbol on the test pages of a model trained on the scribe's text, less the fit pages' own.
    With refit, the scribe's reserve is first fitted so its word frequencies match the fit pages'."""
    S, ref = Scribe(mods, fit), score(fit, test)
    if refit: S.fit(beta, c)
    vals = [score(S.write(beta, c, s), test) - ref for s in seeds]
    return statistics.mean(vals), max(vals) - min(vals), ref


def manuscript(mods, sec):
    return mods[2].B.voynich("ZL", sec)


def selftest():
    toy = [["qokeedy", "chedy"], ["daiin", "shol"]]
    assert symbols(toy)[0][:4] == vx.glyphs("qokeedy")[:4] and symbols(toy)[0][-1] == EOS
    m = KN(symbols(toy * 50))
    V = len(m.vocab) + 1
    h = [BOS] * 3
    total = sum(m.prob(w, h, V) for w in m.vocab | {"#"})
    assert abs(total - 1) < 1e-9, total
    print("KN sums to 1 over the vocabulary:", round(total, 12))
    mods = C.setup()
    S = Scribe(mods, manuscript(mods, "B")[:12])
    R = dict(C.T287)
    for b in (0, 2):
        assert FROM(S.F1, S.mep, S.res, R, 5, C.PREV, C.NEAR, S.J, b) == S.write(b, 1, 5)
    print("the memory variant with no memory writes what copyjunction.fabriquer writes, beta 0 and 2")


if __name__ == "__main__":
    {"selftest": selftest}[ARGS[0]]()
