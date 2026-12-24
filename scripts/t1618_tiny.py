"""T1618: on a four-page toy file, A scores move under the binding fix and B scores do not.
Usage: t1618_tiny.py REPO_WITH_SCRIPTS DL WORKDIR"""
import math, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1618_bind as bind  # noqa: E402

work = Path(sys.argv[3]) / "toy"
data = work / "voynich_20261028/data"
data.mkdir(parents=True, exist_ok=True)
pages = {"f1r": ("A", ["daiin.chol.chor.daiin", "chol.shol.dain"]), "f2r": ("A", ["chor.chol.sho.daiin", "cthol.dain"]),
         "f3r": ("B", ["qokeedy.qokain.shedy.qoky", "okain.chedy.lkeedy"]), "f4r": ("B", ["shedy.qokedy.chdy.ol", "qokain.okedy"])}
text = ""
for page, (lang, lines) in pages.items():
    text += f"<{page}>      <! $I=H $L={lang} $H=1 $Q=A>\n"
    for n, line in enumerate(lines, 1):
        mark, para = ("@", "<%>") if n == 1 else ("+", "")
        text += f"<{page}.{n},{mark}P0>       {para}{line}{'<$>' if n == len(lines) else ''}\n"
(data / "ZL3b-n.txt").write_text(text, encoding="utf-8")


def odd_from(words):
    """Letter-pair surprisal per glyph from these words only, written apart from anomaly_map."""
    big, un = Counter(), Counter()
    for w in words:
        g = ("^",) + w + ("$",); big.update(zip(g, g[1:])); un.update(g[:-1])
    v = len({x for w in words for x in w}) + 2
    def s(w):
        g = ("^",) + w + ("$",)
        return sum(-math.log2((big[a, b] + .5) / (un[a] + .5 * v)) for a, b in zip(g, g[1:])) / len(g[1:])
    return s


def scores(folios, lang):
    return [(f["f"], t[0], t[2], t[3], t[5]) for f in folios if f["lang"] == lang for ln in f["lines"] for t in ln]


def centered(model, words):
    raw = [model(tuple(bind.am.vx.glyphs(w))) for w in words]
    return [round(x - sum(raw) / len(raw), 2) for x in raw]


buggy = bind.build(work, sys.argv[2], fixed=False)[0]
fixed = bind.build(work, sys.argv[2], fixed=True)[0]
tables = {L: odd_from([tuple(bind.am.vx.glyphs(w)) for p, (l, ls) in pages.items() if l == L for ln in ls for w in ln.split(".")])
          for L in "AB"}
for name, folios, used in (("as the code is", buggy, "B"), ("fixed", fixed, "A")):
    a = scores(folios, "A")
    assert [x[4] for x in a] == centered(tables[used], [x[1] for x in a]), name
    print(f"{name}: A odd scores equal an independent {used}-table computation")
for kind, i in (("pos", 2), ("junc", 3), ("odd", 4)):
    a0, a1, b0, b1 = (scores(f, L) for L in "AB" for f in (buggy, fixed))
    print(f"{kind}: A words changed {sum(x[i] != y[i] for x, y in zip(a0, a1))} of {len(a0)}, "
          f"B words changed {sum(x[i] != y[i] for x, y in zip(b0, b1))} of {len(b0)}")
    assert any(x[i] != y[i] for x, y in zip(a0, a1)) and all(x[i] == y[i] for x, y in zip(b0, b1))
assert scores(buggy, "B") == scores(fixed, "B")
