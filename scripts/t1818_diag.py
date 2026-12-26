"""T1818, post hoc, decides nothing: why the positive control reads the shared units at .744.

Per shared unit: letters recovered before and after stage 2, and by an oracle that picks each token's letter from the
true pair with every other letter true. Also the joint of the true two-letter state.
Usage: t1818_diag.py REPO BIBLES DL SCRATCH OUT"""
import collections, json, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1818_run as R  # noqa: E402

repo, bib, dl, scratch, out = (Path(a).resolve() for a in sys.argv[1:6])
ctx, cs, probs = R.setup(repo, bib, dl, scratch, out)
prob, marked = probs["c_true"], cs["c"]["marked"]
found = R.parse((scratch / "control" / "positive.txt").read_text())
al, ids = prob["alphabet"], {u: i for i, u in enumerate(prob["labels"])}
true_units = [u for w in prob["tw"] for u in w]
truth = [c if c in al else c.translate(R.NORM) for c in prob["truth"]]
assert found["choice"] == [0] * len(prob["types"])
# the cipher's own units, which tell the two halves of a shared unit apart
read = [prob["labels"][u] for t in prob["words"] for u in prob["types"][t][0]]
assert len(read) == len(true_units) == len(found["letters"])

counts = collections.defaultdict(collections.Counter)
for u, c in zip(read, truth):
    counts[u][c] += 1
one = R.G.reference(prob)["key"]
reference = [al[one[ids[u]]] for u in read]

# the truth as a two-letter state: each shared unit holds its two commonest true letters, every other unit its commonest
key, key2 = [-1] * len(prob["units"]), [-1] * len(prob["units"])
for u, i in ids.items():
    top = [al.index(c) for c, _ in counts[u].most_common(2)]
    key[i] = top[0]
    if u in marked:
        key2[i] = top[1]
letters = "".join(c if u in marked and al.index(c) in (key[ids[u]], key2[ids[u]]) else al[key[ids[u]]] for u, c in zip(read, truth))
true_state = dict(choice=found["choice"], key=key, key2=key2, letters=letters)

lm = R.Q.Letters(prob["train"])
oracle = list(letters)
for i, u in enumerate(read):
    if u not in marked:
        continue

    def window(c):
        text = letters[max(0, i - 2):i] + c + letters[i + 1:i + 3]
        at = min(i, 2)
        return sum(R.math.log(lm.p(tuple(text[max(0, j - 2):j]), text[j])) for j in range(at, len(text)))

    oracle[i] = max((al[key[ids[u]]], al[key2[ids[u]]]), key=window)

rows = []
for u in sorted(marked, key=lambda u: -sum(counts[u].values())):
    at = [i for i, v in enumerate(read) if v == u]
    share = lambda text: sum(text[i].translate(R.NORM) == truth[i].translate(R.NORM) for i in at) / len(at)
    rows.append(dict(unit=list(u), letters="".join(c for c, _ in counts[u].most_common(2)), tokens=len(at),
                     one_letter=share(reference), stage2=share(found["letters"]), oracle=share(oracle)))
total = lambda k: sum(r[k] * r["tokens"] for r in rows) / sum(r["tokens"] for r in rows)
res = dict(units=rows, all=dict(tokens=sum(r["tokens"] for r in rows), one_letter=total("one_letter"), stage2=total("stage2"),
                                oracle=total("oracle")),
           joint_stage2=found["joint"], joint_true_state=R.recount(prob, true_state))
(out / "diag.json").write_text(json.dumps(res, indent=1) + "\n")
print(json.dumps(res, indent=1))
