"""T229: do 15th-century cipher methods reproduce the Voynich's glyph/word distributions and scorecard traits?
Usage: t229_period.py REPO BIBLES WORK DL"""
import math, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import CORE, structure, skeleton, wrap_into, words, mean_len, traits, match, fmt, LABEL  # noqa: E402
from t223_solver3 import pliny  # noqa: E402

VOW = set("aeiou")
ENDS = ["orum", "arum", "ibus", "que", "tur", "mus", "nt", "us", "um", "is", "es", "em", "am", "ae", "ur", "er", "en"]
PRES = ["prae", "con", "per", "pro"]

class Period:
    def __init__(self, plain, hom=1, nulls=0.0, nomen=0, syll=0, dbl=False, abbrev=False, seed=3):
        self.rnd = random.Random(seed); self.hom, self.nulls, self.dbl, self.abbrev = hom, nulls, dbl, abbrev
        letters = sorted({c for w in plain for c in w}); self.sym, k = {}, 0
        for c in letters:
            n = hom if c in VOW else 1; self.sym[c] = [f"L{k + i}" for i in range(n)]; k += n
        self.null = [f"X{i}" for i in range(3)] if nulls else []
        cw = Counter(plain); self.code = {}
        cs = [f"N{i}" for i in range(20)]; pairs = [(a, b) for a in cs for b in cs]
        for (w, _), p in zip(cw.most_common(nomen), pairs): self.code[w] = p
        if syll:
            sc = Counter(w[i:i + 2] for w in plain for i in range(len(w) - 1) if w[i] not in VOW and w[i + 1] in VOW)
            self.syl = {s: f"Y{i}" for i, (s, _) in enumerate(sc.most_common(syll))}
        else: self.syl = {}
        self.ends = {e: f"E{i}" for i, e in enumerate(ENDS)} if abbrev else {}; self.pres = {p: f"P{i}" for i, p in enumerate(PRES)} if abbrev else {}
        self.back = {s: c for c, ss in self.sym.items() for s in ss}; self.back.update({v: k for k, v in self.syl.items()})
        self.back.update({v: k for k, v in self.ends.items()}); self.back.update({v: k for k, v in self.pres.items()})
        self.decode_code = {v: k for k, v in self.code.items()}

    def clean(self, w):
        if not self.dbl: return w
        out = w[:1]
        for c in w[1:]:
            if c != out[-1]: out += c
        return out

    def encode(self, w):
        if w in self.code: return tuple(self.code[w])
        w = self.clean(w); head, tail = [], []
        if self.abbrev:
            for p in PRES:
                if w.startswith(p) and len(w) > len(p) + 1: head = [self.pres[p]]; w = w[len(p):]; break
            for e in ENDS:
                if w.endswith(e) and len(w) > len(e): tail = [self.ends[e]]; w = w[:-len(e)]; break
        out, i = list(head), 0
        while i < len(w):
            if w[i:i + 2] in self.syl: out.append(self.syl[w[i:i + 2]]); i += 2
            else: out.append(self.rnd.choice(self.sym[w[i]])); i += 1
            if self.nulls and self.rnd.random() < self.nulls: out.append(self.rnd.choice(self.null))
        return tuple(out + tail)

    def decode(self, s):
        if len(s) == 2 and s in self.decode_code: return self.decode_code[s]
        return "".join(self.back[x] for x in s if not x.startswith("X"))

def dist(T):
    ws = words(T); g = Counter(x for w in ws for x in w); n = sum(g.values())
    types = sum(v >= .001 * n for v in g.values()); h1 = -sum(v / n * math.log2(v / n) for v in g.values())
    stream = [x for w in ws for x in w + ("_",)]; big = Counter(zip(stream, stream[1:])); uni = Counter(stream[:-1]); m = sum(big.values())
    h2 = -sum(v / m * math.log2(v / uni[a]) for (a, _), v in big.items())
    L = [len(w) for w in ws]; mu = sum(L) / len(L); sd = (sum((x - mu) ** 2 for x in L) / len(L)) ** .5
    return {"glyphs": types, "h1": h1, "h2": h2, "len": mu, "sd": sd}

DBAND = {"glyphs": None, "h1": .3, "h2": .25, "len": .5, "sd": .4}
def dmatch(k, v, t): return abs(v - t) <= (.25 * t if k == "glyphs" else DBAND[k])

SYSTEMS = {"1 Simple substitution": {}, "2 Mantua 1401 (vowel homophones)": {"hom": 3}, "3 Mantua + nulls": {"hom": 3, "nulls": .1},
           "4 Lavinde 1379 (nulls + codebook)": {"nulls": .1, "nomen": 60},
           "5 Tranchedino c. 1450 (all tricks)": {"hom": 4, "syll": 40, "nomen": 100, "nulls": .1, "dbl": True}, "6 Scribal abbreviation": {"abbrev": True}}

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); dl = Path(sys.argv[4]); V = {L: structure(L) for L in "AB"}
    pl = [w.replace("j", "i").replace("v", "u") for w in pliny(dl, set(range(20, 28)))]
    nB = len(words(V["B"])); nA = len(words(V["A"])); PT = {"B": pl[:nB + 2000], "A": pl[nB + 2000:nB + nA + 4000]}
    tv = {L: traits(V[L]) for L in "AB"}; dv = {L: dist(V[L]) for L in "AB"}
    print("## T229: 15th-century cipher methods vs the Voynich (plaintext Pliny NH 20-27)\n")
    print("Decryption check (each generator decrypts its own output):\n")
    res = {}
    for name, kw in SYSTEMS.items():
        P = Period(PT["B"] + PT["A"], **kw); ok = True
        for L in "AB":
            enc = [P.encode(w) for w in PT[L]]; ok &= all(P.decode(e) == (w if w in P.code else P.clean(w)) for e, w in zip(enc, PT[L]))
            T = wrap_into(enc, skeleton(V[L]), mean_len(enc[:20000]) / mean_len(words(V[L]))); res[(name, L)] = (traits(T), dist(T))
        print(f"- {name}: {'exact' if ok else 'FAILED'}")
    print()
    dk = ["glyphs", "h1", "h2", "len", "sd"]; DL = {"glyphs": "Glyph types (>= 0.1%)", "h1": "h1 (bits)", "h2": "h2, conditional (bits)", "len": "Mean word length", "sd": "SD of word length"}
    for L in "AB":
        names = list(SYSTEMS)
        print(f"### Layout {L} (✓ = within the band around Voynich {L})\n\n| Trait | Voynich {L} | " + " | ".join(n.split(" (")[0] for n in names) + " |\n|---|---:|" + "---:|" * len(names))
        for k in dk:
            cells = []
            for n in names:
                v = res[(n, L)][1][k]; cells.append((f"{v:.0f}" if k == "glyphs" else f"{v:.2f}") + (" ✓" if dmatch(k, v, dv[L][k]) else " ✗"))
            print(f"| {DL[k]} | {dv[L][k]:.0f} | " + " | ".join(cells) + " |" if k == "glyphs" else f"| {DL[k]} | {dv[L][k]:.2f} | " + " | ".join(cells) + " |")
        for k in CORE:
            print(f"| {LABEL[k]} | {fmt(k, tv[L][k])} | " + " | ".join(fmt(k, res[(n, L)][0][k]) + (" ✓" if match(k, res[(n, L)][0][k], tv[L][k]) else " ✗") for n in names) + " |")
        md = [sum(not dmatch(k, res[(n, L)][1][k], dv[L][k]) for k in dk) for n in names]; mc = [sum(not match(k, res[(n, L)][0][k], tv[L][k]) for k in CORE) for n in names]
        print("| Distribution traits missed (of 5) | - | " + " | ".join(map(str, md)) + " |\n| Core traits missed (of 9) | - | " + " | ".join(map(str, mc)) + " |\n")
