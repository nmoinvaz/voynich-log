"""T151 (exploratory): is the T150 bigram near-miss noise? Exhaustive and selection-matched nulls.
Usage: t151_bigram_noise.py REPO BIBLES WORK DL"""
import random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t149_lord_match import paras  # noqa: E402
from t150_read import lyrics, checks  # noqa: E402
from t147_lord import psalms  # noqa: E402

def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5
    return (c - h) / d, (c + h) / d

def score(vw, vc, lc, vbig, lbig, texts):
    sub = [b for b in vbig if b[0] in set(vw) and b[1] in set(vw)]  # same pairs checks() keeps, faster
    return [checks(vw, t[:13], vc, lc, sub, lbig) for t in texts]

def row(name, ctrl, rho, reuse):
    cr = sorted(c[1] for c in ctrl if c[1] == c[1]); cu = sorted(c[2] for c in ctrl if c[2] == c[2])
    kr, ku = sum(x >= rho for x in cr), sum(x >= reuse for x in cu)
    lo, hi = wilson(ku, len(cu))
    print(f"| {name} | {len(cu):,} | {cu[int(0.95 * len(cu))]:.0%} | {ku:,} ({ku / len(cu):.1%}; {lo:.1%}-{hi:.1%}) "
          f"| {kr / len(cr):.1%} | {sum(c[0] for c in ctrl) / len(ctrl):.0%} |")
    return ku / len(cu), kr / len(cr)

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); dl = Path(sys.argv[4])
    PL = paras(zl_lines(Path(sys.argv[1])), "B")
    vw = next(ws for pg, ws in PL if pg == "f103v" and len(ws) == 17 and ws[2] == ws[12] == "ol")[:13]
    L = lyrics(dl); lc = Counter(w for t, _ in L for w in t); lbig = {b for t, _ in L for b in zip(t, t[1:])}
    target = next(t for t, cid in L if cid == "g00871" and "custodi" in t and len(t) == 13)
    vb = [ws for _, ws in PL]; vc = Counter(w for ws in vb for w in ws); vbig = [b for ws in vb for b in zip(ws, ws[1:])]
    ok, rho, reuse, n, _ = checks(vw, target, vc, lc, vbig, lbig)
    pool = [t for t, _ in L if 13 <= len(t) <= 22]
    var = [t for t in pool if t[:6] == target[:6]]; pool = [t for t in pool if t[:6] != target[:6]]
    same = [t for t in pool if t[2] == t[12]]
    dom = [t for t in pool if t[2].startswith("domin") and t[12].startswith("domin")]

    # positive control: Latin Psalms as a cipher text, Ps 139:5 read with its true key
    ch = psalms(Path(sys.argv[2])); rnd = random.Random(7)
    types = sorted({w for c in ch for w in c}); codes = [f"w{i}" for i in range(len(types))]; rnd.shuffle(codes)
    enc = dict(zip(types, codes)); ec = [[enc[w] for w in c] for c in ch]
    k, i = next((k, j) for k, c in enumerate(ch) for j in range(len(c))
                if c[j:j + 5] == ["custodi", "me", "domine", "de", "manu"])
    pw, pl = ec[k][i:i + 13], ch[k][i:i + 13]
    pc = Counter(w for c in ec for w in c); pbig = [b for c in ec for b in zip(c, c[1:])]
    pok, prho, preuse, pn, _ = checks(pw, pl, pc, lc, pbig, lbig)

    print("## Positive control: true key on encoded Latin Psalms\n")
    print(f"Ps 139:5 words 1-13: {' '.join(pl)}\n")
    print("| Null | Texts | Bigram 95th pct | Texts >= true key (share; 95% CI) | Frequency: share >= | Consistency holds |\n|---|---:|---:|---:|---:|---:|")
    print(f"| True key | 1 | {preuse:.0%} of {pn} | | rho {prho:+.2f} | {'yes' if pok else 'no'} |")
    pp = row("All texts (a)", score(pw, pc, lc, pbig, lbig, pool), prho, preuse)
    print(f"\nPositive control {'passes' if pp[0] < 0.05 else 'FAILS: abstain'} (bigram share {pp[0]:.1%}).\n")

    print("## f103v key vs Custodi me Domine (T150 key)\n")
    print(f"Key: consistency {'holds' if ok else 'fails'}, frequency rho {rho:+.2f}, bigrams {reuse:.0%} of {n}. "
          f"{len(var)} variant texts of the target excluded.\n")
    print("| Null | Texts | Bigram 95th pct | Texts >= this key (share; 95% CI) | Frequency: share >= | Consistency holds |\n|---|---:|---:|---:|---:|---:|")
    r200 = random.Random(1); p200 = [t for t, _ in L if 13 <= len(t) <= 22]
    row("T150: 200 random draws", score(vw, vc, lc, vbig, lbig, [r200.choice(p200) for _ in range(200)]), rho, reuse)
    out = {}
    for name, texts in (("All texts (a)", pool), ("Same word at 3 and 13 (b)", same), ("Domin- at 3 and 13 (b)", dom)):
        out[name] = row(name, score(vw, vc, lc, vbig, lbig, texts), rho, reuse)

    print("\n## Where the 97 translated bigrams come from\n")
    key = {}
    for v, l in zip(vw, target): key.setdefault(v, l)
    tr = Counter((key[a], key[b]) for a, b in vbig if a in key and b in key)
    print("| Latin pair | Voynich B tokens | In Cantus |\n|---|---:|---|")
    for (a, b), k in tr.most_common(12):
        print(f"| {a} {b} | {k} | {'yes' if (a, b) in lbig else 'no'} |")
    wd = sum(k for (a, b), k in tr.items() if "domine" in (a, b))
    print(f"\nPairs with domine (ol): {wd} of {sum(tr.values())} tokens.")
