"""Reproduce unordered line margins and quantify sensitivity before scoring positions."""
from bisect import bisect_right
from hashlib import sha256
from itertools import accumulate, permutations, product
from pathlib import Path
from random import Random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t442_ivtff as iv
from t824_gate import table, require
from t862_gate import cutoff, distribution

OUT = HERE.parent/"results/t874"
FROZEN = {"ZL3b":"2625dc8238224c4678e96c5664c7ecd0fed001babdb87bf663ee2cf963967d0c",
          "IT2a":"ba1e7f304d05e6b4027b7c1034d6b18b727f7b884b17d7cdf47c12cde3eed98a"}


def save(name, fields, rows, verify=False):
    path = OUT/(name+".csv")
    data = table(fields, rows)
    if verify or "--verify" in sys.argv:
        require(path.read_bytes() == data, name)
    else:
        path.write_bytes(data)


def interior(tokens, fault=False):
    words = ["".join(token) for token in tokens]
    if len(words) < 4 or not all(re.fullmatch("[a-z]+", w) for w in words):
        return ()
    return words[1:] if fault else words[1:-1]


def sample(name, clean=False):
    folder = Path(sys.argv[1])/"voynich_20261028/data"
    headers = iv.read(folder/"ZL3b-n.txt")[0]
    for row in iv.read(folder/(name+"-n.txt"))[1]:
        if not row["ltype"].startswith("P") or headers.get(row["page"], {}).get("L") not in ("A","B"):
            continue
        if clean and any(c in iv.clean_text(row["raw"]) for c in (",","<->","<~>")):
            continue
        words = interior(row["toks"])
        if words:
            yield (row["page"], row["num"]), words


def margins(samples):
    return sorted((key, 1, len(words)-1, sum(w.endswith("m") for w in words)) for key, words in samples)


def fixture():
    for sep in ("<->","<~>",","):
        tokens = iv.tokens("am.a"+sep+"bm.cm")[0]
        require(interior(tokens, "--mutate=end" in sys.argv) == ["a","bm"], "edges or gap")
    for line in ("?.a.b.c", "a.b.c.?", "a.b.?.c", "a.b.c"):
        require(not interior(iv.tokens(line)[0]), "whole-line rejection")
    toy = [("a", ["am","a"]), ("b", ["bm","bm","b"]), ("c", ["b","b"])]
    w = distribution(margins(toy))
    enum = [0]*len(w)
    for order in product(*(permutations(words) for _, words in toy)):
        enum[sum(line[-1].endswith("m") for line in order)] += 1
    require(all(a*sum(w) == b*sum(enum) for a, b in zip(enum, w)), "permutations")


def gate(verify=False):
    fixture()
    frozen, summary, trials = [], [], []
    ok = True
    rng = Random(874)
    for name, digest in FROZEN.items():
        rows = margins(sample(name))
        require(sha256(repr(rows).encode()).hexdigest() == digest, "pilot "+name)
        frozen.extend((name, *key, n+1, k) for key, _, n, k in rows)
        w = distribution(rows)
        cut = cutoff(w)
        for odds in (1, 2):
            cdf = list(accumulate(v*odds**i for i, v in enumerate(w)))
            num, den = cdf[-1]-cdf[cut-1], cdf[-1]
            calls = 0
            for rep in range(200):
                x = bisect_right(cdf, rng.randrange(den))
                calls += x >= cut
                trials.append((name, odds, rep, x, int(x >= cut)))
            passed = (calls <= 16 and 20*num <= den) if odds == 1 else (calls >= 160 and 5*num >= 4*den)
            ok &= passed
            summary.append((name, odds, cut, f"{num/den:.10f}", calls, int(passed)))
    save("margins", "reading page locus interior ending_m", frozen, verify)
    save("trials", "reading odds trial synthetic_X call", trials, verify)
    save("gate", "reading odds cut exact_probability calls passed", summary, verify)
    print(summary, "pass" if ok else "untestable")
    return ok


if __name__ == "__main__":
    if not gate():
        raise SystemExit(2)
