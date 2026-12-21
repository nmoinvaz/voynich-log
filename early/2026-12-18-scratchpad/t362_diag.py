import sys, random, collections, subprocess; sys.path.insert(0,'/Users/nathan/Source/voynich-log/scripts')
from pathlib import Path
import t362_square as Q
from t346_decode import LM, bible_letters
S = Q.S; S.MOVES, S.RESTARTS = int(sys.argv[5]), int(sys.argv[6])
repo, bib, dl = Path('.').resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve()
Q.init((repo, bib, dl), S.MOVES, S.RESTARTS); Q.mx.setup(str(repo), str(dl)); rnd = random.Random(5)
text = bible_letters(bib, "Latin", "tail"); o = S.ORDER; lm = S.NLM(text, o) if o > 3 else LM(text); pc = collections.Counter(zip(text, text[1:])); lm.pf = [pc[(x, y)] for x in lm.al for y in lm.al]
units = Q.layout_units(repo, "B"); _, rows, cols, _, cp, cs = Q.symbols(units); tab = Q.code_table(lm, rows, cols, cp, cs, rnd)
cu, truth, parts = Q.coded(units, bible_letters(bib, "Latin", "head"), lm, tab, rnd, False)
sp, rows2, cols2, cov, _, _ = Q.symbols(cu); toks, words = Q.stream(cu, sp, rows2, cols2)
tl = [c for ch, n in zip(truth, words) for c in (ch if n == len(ch) else "?" * n)]
ix = {c: i for i, c in enumerate(lm.al)}; maj = collections.defaultdict(collections.Counter)
for t, c in zip(toks, tl):
    if t >= 0 and c != "?": maj[t][c] += 1
nt = max(toks) + 1; true = [ix[maj[t].most_common(1)[0][0]] if maj[t] else 0 for t in range(nt)]
print("symbols", len(maj), "purity %.3f" % (sum(m.most_common(1)[0][1] for m in maj.values()) / sum(sum(m.values()) for m in maj.values())))
def score(K):
    groups = [[v] for v in range(nt)]
    head = f"score {lm.A} {S.LAMBDA!r} {S.MOVES} {S.RESTARTS} 1 0 {S.T0!r} {S.T1!r} {S.SRATE!r} {getattr(lm, 'order', 3)} {S.lpfile(lm)} {len(toks)}"
    gs = " ".join(f"{len(g)} " + " ".join(map(str, g)) for g in groups)
    body = " ".join([head, " ".join(map(repr, lm.freq)), " ".join(map(str, toks)), " ".join(["-1"] * len(toks)), str(len(groups)), gs, " ".join(map(repr, lm.pf)), repr(S.GRATE), "0", str(nt), " ".join(map(str, K)), "1", "0", str(len(SD))] + list(map(str, SD)))
    return subprocess.run([S.RUST], input=body, capture_output=True, text=True, check=True).stdout.strip()
SD = [0]*Q.K + [1]*Q.K; s_free, K2, _ = S.solve(toks, [-1]*len(toks), lm, rnd, False, None, None, SD)
acc = lambda K: sum(1 for t, c in zip(toks, tl) if t >= 0 and lm.al[K[t]] == c) / sum(t >= 0 for t in toks)
print("true key: trigram, objective", score(true), "acc %.3f" % acc(true))
print("found key: trigram, objective", score(K2[:nt]), "solve() per", s_free, "acc %.3f" % acc(K2))
print("".join(lm.al[K2[t]] if t>=0 else "." for t in toks[:80])); print("".join(tl[:80]))
