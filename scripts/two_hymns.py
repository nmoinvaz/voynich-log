"""Could each Voynich word hold one note of hymn A (first half) and one of hymn B (second half)?
Predictions: (1) halves independent within a word; (2) consecutive first halves (and second halves)
depend on each other like consecutive notes of a melody. Measures: mutual information, minus a
shuffle baseline (mean of 5), divided by the smaller entropy. Rule fixed before running: the idea
fits only if the Voynich is closer to the positive control (two real chants coded this way) than to
Latin on both measures. Usage: two_hymns.py REPO BIBLES WORK DL"""
import math, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import chant_match as cm, datatypes_screen as ds, repeat_screen as rs, song_check as sc  # noqa: E401,E402

CAP = 20000

def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())

def mi(xs, ys):
    return H(Counter(xs)) + H(Counter(ys)) - H(Counter(zip(xs, ys)))

def excess(xs, ys, seed=0):
    r = random.Random(seed); base = []
    for _ in range(5):
        y2 = ys[:]; r.shuffle(y2); base.append(mi(xs, y2))
    return (mi(xs, ys) - sum(base) / 5) / min(H(Counter(xs)), H(Counter(ys)))

def halves(words):
    pre = ["".join(w[:(len(w) + 1) // 2]) for w in words]; suf = ["".join(w[(len(w) + 1) // 2:]) for w in words]
    return pre, suf

def measures(words):
    words = [w for w in words if w][:CAP]; pre, suf = halves(words)
    return excess(pre, suf), excess(pre[:-1], pre[1:]), excess(suf[:-1], suf[1:])

if __name__ == "__main__":
    ds.DL = Path(sys.argv[4])
    vy = rs.voynich_by_language()
    mel = [m for m, _ in cm.chant_melodies(ds.chants())]
    r = random.Random(0); r.shuffle(mel)
    a = "".join(mel[:400]); b = "".join(mel[400:800])
    ca = {p: "PQ"[i % 2] + "RSTUVWXYZO"[i // 2] for i, p in enumerate("9abcdefghjklmnopqrs")}
    cb = {p: "abcdefghij"[i // 2] + "yz"[i % 2] for i, p in enumerate("9abcdefghjklmnopqrs")}
    ctrl = [list(ca[x] + cb[y]) for x, y in zip(a, b)]
    rows = [("Two chants, one note each per word (positive control)", ctrl),
            ("Latin words", [list(w) for w in rs.bible_words(rs.BIBLES / "Latin.xml")]),
            ("Voynich A", [sc.TOK.findall(w) for w in vy["A"]]), ("Voynich B", [sc.TOK.findall(w) for w in vy["B"]])]
    print("| Text | (1) Halves depend on each other | (2a) First halves, word to word | (2b) Second halves, word to word |\n|---|---:|---:|---:|")
    res = {}
    for name, words in rows:
        res[name] = measures(words); print(f"| {name} | {res[name][0]:.1%} | {res[name][1]:.1%} | {res[name][2]:.1%} |", flush=True)
    c, l = res[rows[0][0]], res["Latin words"]
    for L in ("Voynich A", "Voynich B"):
        v = res[L]
        p1 = abs(v[0] - c[0]) < abs(v[0] - l[0]); p2 = abs((v[1] + v[2]) / 2 - (c[1] + c[2]) / 2) < abs((v[1] + v[2]) / 2 - (l[1] + l[2]) / 2)
        print(f"{L}: prediction 1 {'closer to control' if p1 else 'closer to Latin'}, prediction 2 "
              f"{'closer to control' if p2 else 'closer to Latin'} -> {'fits' if p1 and p2 else 'does not fit'}")
