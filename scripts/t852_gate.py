"""Reproduce T442b and freeze the reference pair indices before omission tests."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
from random import Random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t442b_map as prior
from t442_load import tables
from t824_gate import require, table

ROOT = HERE.parent / "results"
OUT = ROOT / "t852"


def save(name, header, rows, check=False):
    data = table(header, rows)
    path = OUT / (name + ".csv")
    if check or "--verify" in sys.argv:
        require(path.read_bytes() == data, "replay " + name)
    else:
        path.write_bytes(data)


def tags():
    result = {}
    with (ROOT / "t786/pages.csv").open() as f:
        for row in csv.DictReader(f):
            p, q = row["page"], row["ref_Q"]
            require(result.setdefault(p,q) == q, "inconsistent ref_Q")
    return result


def priority(n):
    rnd = Random(prior.SEED)
    first = rnd.sample(range(n), min(n, prior.NPAIR))
    drawn = set(first)
    extra = [i for i in range(n) if i not in drawn]
    rnd.shuffle(extra)
    return first + extra


def selection(order, labels, q):
    kept = [i for i in order if labels[i][1] != q][:prior.NPAIR]
    require(len(set(kept)) == len(kept) ==
            min(prior.NPAIR, sum(x[1] != q for x in labels)), "refill size")
    require(all(labels[i][1] != q for i in kept), "held-out index")
    return kept


def digest(indices):
    return sha256(",".join(map(str, indices)).encode()).hexdigest()


def inventory(dl, check=False):
    quire = tags()
    native = prior.load(dl, prior.NATIVE["GC"], "GC")[1]
    training, labels = [], []
    inputs = []
    for name, filename in [("GC",prior.NATIVE["GC"]), *prior.REFS.items()]:
        path = dl / "ivtff" / filename
        inputs.append([name, sha256(path.read_bytes()).hexdigest()])
        if name == "GC":
            continue
        ref = prior.load(dl, filename)[1]
        full = prior.pairs(native, ref)
        tagged = []
        for k in sorted(native.keys() & ref.keys()):
            pairs = prior.pairs({k:native[k]}, {k:ref[k]})
            tagged.extend(pairs)
            labels.extend([(name, quire.get(k[0],""), k[0])] * len(pairs))
        require(tagged == full, "pair order " + name)
        training.extend(full)
    order = priority(len(training))
    original = order[:prior.NPAIR]
    require([training[i] for i in original] ==
            Random(prior.SEED).sample(training, min(prior.NPAIR,len(training))), "baseline sample")
    by_q = Counter(quire.get(k[0],"") for k in native)
    tokens = Counter()
    for k, row in native.items():
        tokens[quire.get(k[0],"")] += len(row["toks"])
    folds, manifest = {}, []
    for q in sorted(set(quire.values())-{""}):
        indices = selection(order, labels, q)
        require(not any(quire.get(labels[i][2],"") == q for i in indices), "panel leak")
        folds[q] = indices
        removed = Counter(labels[i][0] for i in original if labels[i][1] == q)
        available = Counter(labels[i][0] for i in indices)
        manifest.append([q,by_q[q],tokens[q],removed["ZL"],removed["IT2a"],
                         available["ZL"],available["IT2a"],digest(indices)])
    save("sources", "reading sha256", inputs, check)
    save("panels", "panel quire", sorted(quire.items()), check)
    save("folds", "quire lines words removed_ZL removed_IT fitted_ZL fitted_IT index_sha256", manifest, check)
    save("inventory", "lines words untagged_lines untagged_words training sampled sample_sha256",
         [[len(native), sum(tokens.values()), by_q[""], tokens[""], len(training),
           len(original), digest(original)]], check)
    return native, training, original, folds, quire


def fit(training, indices):
    return prior.table(prior.em([training[i] for i in indices])[1])[0]


def state(word):
    return word.lower() if re.fullmatch("[a-z]+", word.lower()) else None


def render(native, mapping):
    return {(k[0], k[1], j):state(w)
            for k, row in prior.rendered(native, mapping).items()
            for j,w in enumerate(row["eva"],1)}


def differences(old, new):
    require(old.keys() == new.keys(), "token inventory")
    return {k:("gain" if old[k] is None else "loss" if new[k] is None else "spelling")
            for k in old if old[k] != new[k]}


def verdict(changed, n):
    return "supported" if 100*changed <= n else "refuted"


def fixtures():
    toy = [((unit,), letter) for unit,letter in (("A","a"),("B","b")) for _ in range(24)]
    labels = [("ZL" if i%2 else "IT2a", "Q" if i<24 else "R", "panel") for i in range(48)]
    pool = fit(toy,range(48))
    limited = fit(toy,selection(priority(48),labels,"Q"))
    require(pool=={"A":"a","B":"b"} and limited=={"B":"b"}, "synthetic mapping")
    native = {("p",1):{"toks":[("A",), ("B",), ("?",)]}}
    require(differences(render(native,pool),render(native,limited)) == {("p",1,1):"loss"},
            "fallback")
    rnd, trials = Random(852), []
    for trial in range(1,21):
        for n in (10,11):
            tokens = [("U",),("V",),("W",)]*(n//3) + [("U",)]*(n%3) + [("X",)]*(1000-n)
            rnd.shuffle(tokens)
            data = {("p",trial):{"toks":tokens}}
            a = render(data, {"U":"a","V":"?","W":"ch","X":"xy"})
            b = render(data, {"U":"?","V":"b","W":"sh","X":"xy"})
            expected = {("p",trial,j):{"U":"loss","V":"gain","W":"spelling"}[t[0]]
                        for j,t in enumerate(tokens,1) if t[0]!="X"}
            if "--mutate=offset" in sys.argv:
                expected.pop(min(expected))
            got = differences(a,b)
            require(got==expected and len(got)==n and len(a)==1000, "fixture offsets")
            require(differences(b,a)=={k:{"gain":"loss","loss":"gain","spelling":"spelling"}[v]
                                       for k,v in expected.items()}, "reversal")
            call = verdict(len(got),len(a))
            require(call==("supported" if n==10 else "refuted"), "threshold")
            trials.append([trial, n, len(got), len(got)/len(a), call])
    save("trials", "trial planted recovered rate decision", trials)


def gate(dl):
    fixtures()
    native, training, original, _, _ = inventory(dl)
    baseline = fit(training, original)
    require(baseline == tables()["GC"], "archived pooled table")
    a = render(native, baseline)
    require(not differences(a,render(native,tables()["GC"])), "self render")
    result = [sum(v!="?" for v in baseline.values()), len(a), sum(v is None for v in a.values())]
    require(result == [54,36663,685], "T442b reproduction " + str(result))
    save("gate", "mapped words unreadable self_changes status", [[*result,0,"pass"]])
    print(result, "pass")


if __name__ == "__main__":
    gate(Path(sys.argv[4]))
