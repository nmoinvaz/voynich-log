"""T213: model 3, code-word stems with a junction-chosen first glyph, scored on the T209 scorecard.
Usage: t213_model3.py REPO BIBLES WORK DL"""
import random, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from anomaly_map import one_off  # noqa: E402
from scorecard import CORE, structure, skeleton, words, traits, table, match  # noqa: E402
from codebook_models import plaintext, chain_words, edge_ratio, misses, dist  # noqa: E402

class Junction:
    def __init__(self, V, L, seed=1):
        rnd = random.Random(seed); toks = words(V); vc = Counter(toks); self.sk = skeleton(V)
        self.n = sum(m for s in self.sk for m, _ in s); self.pt = plaintext(L, self.n)
        stems, self.pre = Counter(), defaultdict(Counter)
        for w, c in vc.items(): stems[w[1:]] += c; self.pre[w[1:]][w[0]] += c
        self.start = defaultdict(Counter)
        for w in toks: self.start[w[1] if len(w) > 1 else "$"][w[0]] += 1
        lat = [w for w, _ in Counter(self.pt).most_common()]; ranked = [s for s, _ in stems.most_common()]; extra, seen = [], set(stems)
        while len(ranked) + len(extra) < len(lat):
            for w in chain_words(list(vc), len(lat) - len(ranked) - len(extra), set(vc), rnd):
                if w[1:] not in seen: seen.add(w[1:]); extra.append(w[1:])
        self.code = dict(zip(lat, ranked + extra)); self.ratio = edge_ratio(V); self.n_stems = len(stems); self.n_lat = len(lat)

    def choose(self, s, cur, beta, gamma, rnd):
        c = self.pre.get(s) or self.start.get(s[0] if s else "$") or self.start["$"]
        prev = cur[-1] if cur else None; recent = cur[-3:]; gs, ws = [], []
        for g, b in c.items():
            w = b; word = (g,) + s
            if prev is not None and beta: w *= self.ratio(prev[-1], g) ** beta
            if gamma and any(word == r or one_off(word, r) for r in recent): w *= 1 + gamma
            gs.append(word); ws.append(w)
        return rnd.choices(gs, ws)[0]

    def generate(self, beta, gamma, seq=None, seed=7):
        rnd = random.Random(seed); seq = seq or self.pt; T, i = [], 0
        for sk in self.sk:
            pg = []
            for n, w in sk:
                lines, cur, cl = [], [], 0
                for x in seq[i:i + n]:
                    s = self.code[x]; y = self.choose(s, cur, beta, gamma, rnd)
                    if cur and cl + len(y) > w:
                        lines.append(cur); cur, cl = [], 0; y = self.choose(s, cur, beta, gamma, rnd)
                    cur.append(y); cl += len(y)
                lines.append(cur); pg.append(lines); i += n
            T.append(pg)
        return T

    def iid(self, seed=11):
        c = Counter(self.pt); r = random.Random(seed); ks = list(c); return r.choices(ks, [c[k] for k in ks], k=self.n)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4])
    V = {L: structure(L) for L in "AB"}; tv = {L: traits(V[L]) for L in "AB"}; J = {L: Junction(V[L], L) for L in "AB"}
    for L in "AB": print(f"Stems {L}: {J[L].n_stems:,} Voynich stems for {J[L].n_lat:,} Latin word types\n")
    print("## T213: model 3 tuning on A\n\n| beta | gamma | Core misses | Edge | Word MI | Near repeats | Types | Missed traits |\n|---:|---:|---:|---:|---:|---:|---:|---|")
    grid = []
    for beta in (1, 2, 3):
        for gamma in (0, 3, 9):
            r = traits(J["A"].generate(beta, gamma), layout=False); m = misses(r, tv["A"]); grid.append((m, dist(r, tv["A"]), beta, gamma))
            print(f"| {beta} | {gamma} | {m} | {r['edge']:+.3f} | {r['wordmi']:+.3f} | {r['near']:+.1%} | {r['types']:,.0f} | {', '.join(k for k in CORE if not match(k, r[k], tv['A'][k]))} |")
    m, d, beta, gamma = min(grid, key=lambda x: (x[0], x[1]))
    print(f"\nChosen on A: beta {beta}, gamma {gamma} ({m} core misses).\n")
    for L in "AB":
        m3 = traits(J[L].generate(beta, gamma)); tw = traits(J[L].generate(beta, gamma, seq=J[L].iid()))
        print(f"## T213: layout {L}{' (held out)' if L == 'B' else ' (tuned)'}\n\n" + table([(f"Voynich {L}", tv[L]), ("Model 3", m3), ("Model 3, no plaintext order", tw)], tv[L]) + "\n")
