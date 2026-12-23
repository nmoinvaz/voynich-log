"""Freeze single-glyph margins among short interior words and test sensitivity."""
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from itertools import accumulate, permutations, product
from pathlib import Path
from random import Random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t442_ivtff as iv
from t409_label_closers import G
from t824_gate import require, table
from t862_gate import cutoff, distribution

OUT = HERE.parent/"results/t1249/replay"
FROZEN = {"ZL3b":"6a8316f2a57a5a2b01195b1865c3cbfc8f4080d61011a63acc24fdf5e6fe8248",
          "IT2a":"7051828c5685092656eabbded3df4fb3714145e6e468a2e2846dea394ef97f35"}


def save(name, header, rows, verify=False):
    path = OUT/(name+".csv")
    data = table(header, rows)
    if verify or "--verify" in sys.argv:
        require(path.read_bytes() == data, name)
    else:
        path.write_bytes(data)


def select(tokens, fault=False):
    words = list(map("".join,tokens))
    if len(words) < 7:
        return "short", ()
    if not all(re.fullmatch("[a-z]+",w) for w in words):
        return "unreadable", ()
    lengths = [len(G.findall(w)) for w in words[1:-1]]
    if lengths[0] > 2:
        return "long_second", ()
    small = tuple(k for k in lengths if k <= 2)
    if len(small) < 2:
        return "no_peer", ()
    return "kept", small[::-1] if fault else small


def sample(name, clean=False):
    folder = Path(sys.argv[1])/"voynich_20261028/data"
    headers = iv.read(folder/"ZL3b-n.txt")[0]
    counts, kept = Counter(), {}
    for r in iv.read(folder/(name+"-n.txt"))[1]:
        page = r["page"]
        if not r["ltype"].startswith("P") or headers.get(page,{}).get("L") not in ("A","B"):
            continue
        if clean and any(s in iv.clean_text(r["raw"]) for s in (",","<->","<~>")):
            continue
        group, small = select(r["toks"])
        counts[group] += 1
        if small:
            key = page,r["num"]
            require(key not in kept,"duplicate locus")
            kept[key] = small
    return kept, counts


def margins(kept):
    return sorted((key,1,len(small)-1,small.count(1)) for key,small in kept.items())


def fixture():
    for sep in ("<->","<~>",",","."):
        text = "a.ckh"+sep+"aaa.bbb.ccc.sha.z"
        group, small = select(iv.tokens(text)[0],"--mutate=slot" in sys.argv)
        require((group,small) == ("kept",(1,2)), "second slot and bench")
    for s,reason in [("a.aa.b.c.d.e","short"), ("?.aa.b.c.d.e.f","unreadable"),
                     ("a.b.c.d.e.f.?","unreadable"), ("a.aaa.b.c.d.e.f","long_second"),
                     ("a.bb.aaa.bbb.ccc.ddd.z","no_peer")]:
        require(select(iv.tokens(s)[0]) == (reason,()), reason)
    kept = {j:select(iv.tokens(s)[0])[1] for j,s in enumerate(
        ("x.oo.t.aaa.bbb.ccc.z","x.a.b.cc.abc.abc.z","x.a.b.c.d.e.z"))}
    w = distribution(margins(kept))
    brute = Counter(sum(p[0]==1 for p in order)
                    for order in product(*(permutations(s) for s in kept.values())))
    require(set(brute) == {1,2,3} and len(w)==4 and
            all(v*sum(brute.values()) == brute[i]*sum(w) for i,v in enumerate(w)), "permutations")


def gate(verify=False):
    fixture()
    rng = Random(882)
    summary, trials, counts, frozen = [], [], [], []
    ok = True
    fields = "short unreadable long_second no_peer kept"
    for name, target in FROZEN.items():
        kept, cov = sample(name)
        rows = margins(kept)
        require(sha256(repr(rows).encode()).hexdigest() == target, "frozen margins "+name)
        counts.append((name,*(cov[key] for key in fields.split()),sum(0 < k < m+1 for _,_,m,k in rows)))
        frozen.extend((name,*key,m+1,k) for key,_,m,k in rows)
        w = distribution(rows)
        cut = cutoff(w)
        for odds in (1,2):
            cdf = list(accumulate(v*odds**i for i,v in enumerate(w)))
            den = cdf[-1]
            num = den-cdf[cut-1]
            calls = 0
            for rep in range(200):
                x = bisect_right(cdf,rng.randrange(den))
                calls += x>=cut
                trials.append((name,odds,rep,x,int(x>=cut)))
            passed = (20*num<=den and calls<=16) if odds==1 else (5*num>=4*den and calls>=160)
            ok &= passed
            summary.append((name,odds,cut,calls,f"{num/den:.10f}",int(passed)))
    save("margins","reading page locus short_slots single_glyphs",frozen,verify)
    save("coverage","reading "+fields+" variable",counts,verify)
    save("gate","reading odds cutoff calls exact_probability passed",summary,verify)
    save("trials","reading odds trial synthetic_X call",trials,verify)
    print(counts,summary,"pass" if ok else "untestable")
    return ok


if __name__ == "__main__":
    if not gate():
        raise SystemExit(2)
