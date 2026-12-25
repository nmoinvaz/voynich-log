"""T1801 check 1: the joint log-probability of a state, computed apart from gibbs_t1801 (results/t1801/plan.md)."""
import collections
import math


class Letters:
    """Trigram letter model, each order backing off to the one below."""
    def __init__(self, train):
        self.n, self.A = len(train), len(set(train))
        self.u = collections.Counter(train)
        self.b = collections.Counter(zip(train, train[1:]))
        self.t = collections.Counter(zip(train, train[1:], train[2:]))
        self.bc, self.tc = collections.Counter(), collections.Counter()
        for (x, _), c in self.b.items():
            self.bc[x] += c
        for (x, y, _), c in self.t.items():
            self.tc[x, y] += c

    def p(self, context, z):
        if not context:
            return (self.u[z] + 1) / (self.n + self.A)
        below = self.p(context[1:], z)
        if len(context) == 1:
            return (self.b[context[0], z] + 2 * below) / (self.bc[context[0]] + 2)
        return (self.t[(*context, z)] + 2 * below) / (self.tc[context] + 2)

    def sequence(self, text):
        grams = collections.Counter((tuple(text[max(0, i - 2):i]), z) for i, z in enumerate(text))
        return math.fsum(n * math.log(self.p(h, z)) for (h, z), n in grams.items())


def joint(prob, lm, choice, key):
    """prob: the dict t1801_run builds; key: a letter index per unit, -1 for none. Returns (joint, letters)."""
    al, alpha = prob["alphabet"], prob["alpha"]
    units, q = prob["units"], prob["q"]
    n_u, n_rc = collections.Counter(), collections.Counter()
    text, prior = [], []
    for t in prob["words"]:
        split = prob["types"][t][choice[t]]
        if q is not None:
            prior.append(math.log(1 - q if len(split) == 1 else q))
        for u in split:
            assert key[u] >= 0, "a used unit has no letter"
            n_u[u] += 1
            n_rc[units[u][0], key[u]] += 1
            text.append(al[key[u]])
    crp = [math.lgamma(alpha) - math.lgamma(alpha + n) for n in n_rc.values()]
    for u, n in n_u.items():
        length = units[u][1]
        base = alpha * prob["p_end"] * (1 - prob["p_end"]) ** (length - 1) / prob["glyphs"] ** length
        crp.append(math.lgamma(base + n) - math.lgamma(base))
    text = "".join(text)
    return lm.sequence(text) + math.fsum(crp) + math.fsum(prior), text
