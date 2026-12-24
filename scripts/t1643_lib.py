"""T1643: twin-form tables, pooled chi-square over df, within-cell permutation and planted copies.

A cell is one twin group in one stratum: (section, language, hand, frame) with the pages that hold the
group and each page's counts of the four vowels. The rules are in results/t1643/plan.md. Run as a
script for the self-test.
"""
import json, random, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1632_lib as L  # noqa: E402
import t1643_twins as T  # noqa: E402

SEED, PERMS, GAP, MIN_N, MIN_PAGES = 1643, 10000, .15, 10, 30
ALPHA, DRAWS = .01, 20
K = len(L.VOWELS)


def twin_groups(name):
    return json.loads((L.ROOT / "results/t1643/twins.json").read_text())[name]["groups"]


def cells_of(meta, words, groups):
    """Cells in sorted order from the pages with at least MIN_N twin tokens."""
    form = {g["frame"].replace("_", v): (g["frame"], L.VOWELS.index(v)) for g in groups for v in g["forms"]}
    pages = {}
    for page, word in words:
        if word in form:
            frame, v = form[word]
            pages.setdefault(page, {}).setdefault(frame, [0] * K)[v] += 1
    cells = {}
    for page, frames in pages.items():
        if sum(sum(c) for c in frames.values()) < MIN_N: continue
        stratum = tuple(meta[page].get(f, "?") for f in "ILH")
        for frame, c in frames.items():
            cells.setdefault(stratum + (frame,), []).append((page, c))
    return sorted(cells.items())


def load(dl, name):
    return cells_of(*T.words(dl, name), twin_groups(name))


def scored(cells):
    """The cells that carry degrees of freedom."""
    return [(key, pages) for key, pages in cells if L.shape(*L.table_of(pages), K)[1] > 0]


def pages_of(cells):
    return sorted({page for _, pages in cells for page, _ in pages})


def score(cells, perms=PERMS, keep=False):
    """Pooled chi-square over df with its permutation p, and the same by stratum and by twin group."""
    cells = scored(cells)
    used = L.usable(cells, K)
    rng = random.Random(SEED)
    shufflers = [L.Shuffler(units) for _, _, units, _, _ in used]
    obs = [L.chi2(sizes, units, weights) for _, sizes, units, weights, _ in used]
    parts = {"all": {"": list(range(len(used)))}, "strata": {}, "groups": {}}
    for i, (key, *_) in enumerate(used):
        parts["strata"].setdefault(key[:3], []).append(i)
        parts["groups"].setdefault(key[3], []).append(i)
    flat = [(kind, label, ids, sum(obs[i] for i in ids)) for kind, p in parts.items() for label, ids in p.items()]
    hits, null = [0] * len(flat), []
    for _ in range(perms):
        xs = [L.chi2(u[1], shuffle(rng), u[3]) for u, shuffle in zip(used, shufflers)]
        for j, (_, _, ids, total) in enumerate(flat):
            hits[j] += sum(xs[i] for i in ids) >= total - 1e-7
        if keep: null.append(sum(xs))

    def row(j):
        _, label, ids, total = flat[j]
        df = sum(used[i][4] for i in ids)
        return dict(ratio=total / df, chi2=total, df=df, hits=hits[j], p=(1 + hits[j]) / (1 + perms),
                    pages=len(pages_of([cells[i] for i in ids])), tokens=sum(len(used[i][2]) for i in ids))

    out = row(0)
    out["strata"] = [dict(section=f[1][0], language=f[1][1], hand=f[1][2], **row(j))
                     for j, f in enumerate(flat) if f[0] == "strata"]
    out["groups"] = sorted((dict(frame=f[1], **row(j)) for j, f in enumerate(flat) if f[0] == "groups"),
                           key=lambda r: r["frame"])
    if keep: out["null"] = [x / out["df"] for x in null]
    return out


def twin_mixes(q, forms):
    """Two vowel mixes around the cell mix q whose e shares differ by GAP. forms are the group's vowel codes."""
    low = min(max(0.0, q[0] - GAP / 2), 1.0 - GAP)
    rest = 1 - q[0]
    share = [(q[v] / rest if rest else 1 / (len(forms) - 1)) if v and v in forms else 0.0 for v in range(K)]
    return [[e] + [share[v] * (1 - e) for v in range(1, K)] for e in (low, low + GAP)]


def planted(cells, rng, groups):
    """Every page takes one of two mixes by a fair coin and redraws its twin tokens from it.

    A group without an e form has one mix, its cell mix."""
    switching = {g["frame"]: [L.VOWELS.index(v) for v in g["forms"]] for g in groups if "e" in g["forms"]}
    coins = {page: rng.getrandbits(1) for page in pages_of(cells)}
    out = []
    for key, pages in cells:
        _, units = L.table_of(pages)
        q = [units.count(v) / len(units) for v in range(K)]
        mixes = twin_mixes(q, switching[key[3]]) if key[3] in switching else [q, q]
        new = []
        for page, c in pages:
            drawn = rng.choices(range(K), weights=mixes[coins[page]], k=sum(c))
            new.append((page, [drawn.count(v) for v in range(K)]))
        out.append((key, new))
    return out


def selftest():
    groups = T.groups({"chedy": 30, "chody": 25, "chol": 40, "chal": 20, "shol": 19, "cho?": 50})[0]
    assert [(g["frame"], g["forms"]) for g in groups] == [("ch_l", {"o": 40, "a": 20}), ("ch_dy", {"e": 30, "o": 25})]
    meta = {p: dict(I="H", L="A", H="1") for p in ("f1r", "f1v", "f2r")}
    words = ([("f1r", "chedy")] * 8 + [("f1r", "chody")] * 2 + [("f1v", "chedy")] * 2 + [("f1v", "chody")] * 8
             + [("f1r", "daiin")] * 5 + [("f2r", "chol")] * 9)
    cells = cells_of(meta, words, groups)
    assert cells == [(("H", "A", "1", "ch_dy"), [("f1r", [8, 2, 0, 0]), ("f1v", [2, 8, 0, 0])])]
    r = score(cells, perms=2000)
    assert abs(r["ratio"] - 7.2) < 1e-9 and r["df"] == 1 and r["pages"] == 2 and r["tokens"] == 20
    # two pages of 10 with 10 e in all: P(chi-square at least 7.2) = P(e on one page <= 2 or >= 8) = 4252 / 184756
    assert abs(r["hits"] / 2000 - 4252 / 184756) < .012, r["hits"]
    assert r["strata"][0]["p"] == r["p"] == r["groups"][0]["p"]
    low, high = twin_mixes([.5, .5, 0, 0], [0, 1])
    assert abs(high[0] - low[0] - GAP) < 1e-12 and abs(sum(low) - 1) < 1e-12
    low, high = twin_mixes([1.0, 0, 0, 0], [0, 1, 3])
    assert abs(high[0] - 1) < 1e-12 and abs(low[0] - .85) < 1e-12 and low[2] == 0 and abs(sum(low) - 1) < 1e-12
    new = planted(cells, random.Random(1), groups)
    assert [sum(c) for _, c in new[0][1]] == [10, 10] and all(c[2] == c[3] == 0 for _, c in new[0][1])
    print("self-test passed")


if __name__ == "__main__":
    selftest()
