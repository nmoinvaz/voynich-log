"""T875. Does the gallows that opens a B paragraph go with how its body is spelled?

Plan: results/t875/plan.md.
Usage: t875_head.py IVTFF_DIR OUTDIR fixture|gate|score
"""
import collections
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from random import Random

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t806_tie as t

SEED, RUNS, PLANTS, SHARE, ALPHA = 875, 200, 20, .5, .01
GATE_DRAWS, DRAWS = 999, 9999
HEADS = "pktf"
PAIRS = {"t": ("ch", "sh"), "k": ("o", "a"), "f": ("d", "l")}
SIZES = {"ZL": (400, 68), "IT": (405, 69)}
UNIT = re.compile(r"@\d+;|c[tkpf]h|ch|sh|.")
KINDS = ("any", "first", "last")


def seeded(label):
    return Random(f"{SEED}:{label}")


def generator(rng):
    return np.random.default_rng(rng.getrandbits(64))


def gallows(word):
    m = re.match(r"c([ktpf])h|([ktpf])", word)
    return (m[1] or m[2]) if m else None


def units(word):
    """Glyphs of a body word, with every gallows and every benched gallows as one sign each."""
    return ["cGh" if re.fullmatch(r"c[tkpf]h", u) else "G" if u in HEADS else u
            for u in UNIT.findall(word)]


def paragraphs(lines):
    """Every <%> to <$> paragraph, in order, and how many <%> never reached a <$>."""
    out, unclosed, language, cur = [], 0, None, None
    for raw in lines:
        if m := t.HEADER.match(raw):
            unclosed += cur is not None
            language, cur = dict(re.findall(r"\$(\w)=(\w)", m[2])).get("L"), None
        elif m := t.LOCUS.match(raw):
            words = ["".join(w) for w, _ in t.parse(m[2])]
            if "<%>" in m[2]:
                unclosed += cur is not None
                cur = {"page": m[1], "language": language, "lines": []}
            if cur is None:
                continue
            cur["lines"].append(words)
            if "<$>" in m[2]:
                out.append(cur)
                cur = None
    return out, unclosed + (cur is not None)


def paired(ps):
    """Drop paragraphs that are alone on their page."""
    n = collections.Counter(p["page"] for p in ps)
    return [p for p in ps if n[p["page"]] > 1]


def load(ivtff, name):
    """The eligible paragraphs, each with its own head, the next paragraph's head and its body."""
    every, unclosed = paragraphs((ivtff / t.FILES[name]).read_text().splitlines())
    pages = collections.defaultdict(list)
    for p in every:
        pages[p["page"]].append(p)
    out = []
    for page, ps in pages.items():
        for i, p in enumerate(ps):
            head = gallows(p["lines"][0][0])
            raw = [w for line in p["lines"][1:] for w in line if "?" not in w]
            if p["language"] == "B" and head and raw:
                out.append({"page": page, "first": i == 0, "head": head,
                            "next": gallows(ps[i + 1]["lines"][0][0]) if i + 1 < len(ps) else None,
                            "raw": raw, "body": [units(w) for w in raw]})
    out = paired(out)
    t.check((len(out), len({p["page"] for p in out})) == SIZES[name], f"{name} sizes")
    return out, unclosed


def features(bodies):
    """Per body, each glyph's share of glyphs, of first glyphs and of last glyphs (1% or more)."""
    counts = []
    for body in bodies:
        c = collections.Counter()
        for w in body:
            c.update(("any", u) for u in w)
            c["first", w[0]] += 1
            c["last", w[-1]] += 1
        counts.append(c)
    total = sum(counts, collections.Counter())
    size = {k: sum(v for (kind, _), v in total.items() if kind == k) for k in KINDS}
    keys = sorted(f for f, v in total.items() if v >= .01 * size[f[0]])
    x = np.array([[c[f] for f in keys] for c in counts], float)
    for kind in KINDS:
        cols = [i for i, f in enumerate(keys) if f[0] == kind]
        x[:, cols] /= np.array([sum(v for (k, _), v in c.items() if k == kind) for c in counts],
                               float)[:, None]
    return x, keys


def by_page(ps):
    pages = collections.defaultdict(list)
    for i, p in enumerate(ps):
        pages[p["page"]].append(i)
    return pages


def residuals(ps):
    """Shares less the page mean and the first-paragraph effect, each feature in sd units."""
    x, keys = features([p["body"] for p in ps])
    w = np.array([len(p["body"]) for p in ps], float)
    z = np.array([float(p["first"]) for p in ps])
    r = x.copy()
    for ix in by_page(ps).values():
        r[ix] -= (w[ix] @ x[ix]) / w[ix].sum()
        z[ix] -= (w[ix] @ z[ix]) / w[ix].sum()
    if (w * z) @ z:
        r -= np.outer(z, (w * z) @ r / ((w * z) @ z))
    r /= np.sqrt((w @ r**2) / w.sum())
    return r, w, keys


def test(ps, labels, rng, draws):
    """p, T and the mean of T over shuffles of the head letters within page."""
    r, w, _ = residuals(ps)
    wr = r * w[:, None]
    codes = np.array([HEADS.index(l) for l in labels])

    def stat(c):
        total = 0.0
        for k in range(len(HEADS)):
            if (m := c == k).any():
                s = wr[m].sum(0)
                total += s @ s / w[m].sum()
        return total

    perm = np.tile(codes, (draws, 1))
    for ix in by_page(ps).values():
        order = rng.random((draws, len(ix))).argsort(1)
        perm[:, ix] = codes[ix][order]
    obs = stat(codes)
    null = np.array([stat(c) for c in perm])
    return {"p": float((1 + (null >= obs).sum()) / (draws + 1)), "T": float(obs),
            "null mean": float(null.mean()), "ratio": float(obs / null.mean())}


def recount(ps, labels):
    """T again, in plain Python from the word strings."""
    shares = []
    for p in ps:
        words = [units(w) for w in p["raw"]]
        seen = {"any": [u for w in words for u in w], "first": [w[0] for w in words],
                "last": [w[-1] for w in words]}
        shares.append({(k, u): seen[k].count(u) / len(seen[k]) for k in KINDS for u in set(seen[k])})
    keys = []
    for kind in KINDS:
        all_of = collections.Counter()
        for p in ps:
            for w in p["raw"]:
                u = units(w)
                all_of.update(u if kind == "any" else [u[0] if kind == "first" else u[-1]])
        keys += [(kind, u) for u, v in sorted(all_of.items()) if v >= .01 * sum(all_of.values())]
    w = [len(p["raw"]) for p in ps]
    pages = by_page(ps).values()

    def centered(v):
        out = list(v)
        for ix in pages:
            mean = math.fsum(w[i] * v[i] for i in ix) / sum(w[i] for i in ix)
            for i in ix:
                out[i] -= mean
        return out

    z = centered([float(p["first"]) for p in ps])
    zz = math.fsum(a * b * b for a, b in zip(w, z))
    classes = {l: [i for i, got in enumerate(labels) if got == l] for l in sorted(set(labels))}
    total = 0.0
    for key in keys:
        r = centered([s.get(key, 0.0) for s in shares])
        if zz:
            beta = math.fsum(a * b * c for a, b, c in zip(w, z, r)) / zz
            r = [c - beta * b for b, c in zip(z, r)]
        var = math.fsum(a * c * c for a, c in zip(w, r)) / sum(w)
        total += math.fsum(math.fsum(w[i] * r[i] for i in ix) ** 2 / sum(w[i] for i in ix)
                           for ix in classes.values()) / var
    return total, len(keys)


def shuffled(ps, rng):
    pages = by_page(ps)
    labels = [None] * len(ps)
    for page in sorted(pages):
        heads = [ps[i]["head"] for i in pages[page]]
        rng.shuffle(heads)
        for i, head in zip(pages[page], heads):
            labels[i] = head
    return labels


def plant(ps, labels, share, rng):
    """In bodies labeled t, k or f, exchange that letter's pair of glyphs in a share of the words."""
    out = []
    for p, l in zip(ps, labels):
        if l != "p":
            a, b = PAIRS[l]
            swap = {a: b, b: a}
            p = {**p, "body": [[swap.get(u, u) for u in w] if rng.random() < share else w
                               for w in p["body"]]}
        out.append(p)
    return out


def inputs(ivtff):
    return {name: hashlib.sha256((ivtff / f).read_bytes()).hexdigest() for name, f in t.FILES.items()}


def gate(ivtff, out):
    result = {"inputs": inputs(ivtff)}
    for name in t.FILES:
        ps, unclosed = load(ivtff, name)
        arms = {}
        for arm, runs in (("unplanted", RUNS), ("planted", PLANTS)):
            ps_p = []
            for i in range(runs):
                rng = seeded(f"gate:{name}:{arm}:{i}")
                labels = shuffled(ps, rng)
                bodies = plant(ps, labels, SHARE, rng) if arm == "planted" else ps
                ps_p.append(test(bodies, labels, generator(rng), GATE_DRAWS)["p"])
            arms[arm] = {"runs": runs, "found": sum(p <= ALPHA for p in ps_p), "p": ps_p}
        passed = arms["unplanted"]["found"] <= 5 and arms["planted"]["found"] >= 19
        result[name] = {"paragraphs": len(ps), "pages": len(by_page(ps)),
                        "heads": {h: sum(p["head"] == h for p in ps) for h in HEADS},
                        "unclosed": unclosed, **arms, "passed": passed}
        print(name, {a: f"{arms[a]['found']}/{arms[a]['runs']}" for a in arms}, "passed" if passed else "FAILED")
    result["passed"] = all(result[name]["passed"] for name in t.FILES)
    t.save(out, "gate", result)


def t_share(ps):
    """t among body k and t glyphs, plain or benched, by the paragraph's head."""
    have = collections.defaultdict(set)
    for p in ps:
        have[p["page"]].add(p["head"])
    out = {}
    for label, keep in (("all pages", ps),
                        ("pages with t and k heads", [p for p in ps if {"t", "k"} <= have[p["page"]]])):
        out[label] = {}
        for head in HEADS:
            c = collections.Counter(ch for p in keep if p["head"] == head for w in p["raw"] for ch in w)
            out[label][head] = {"t": c["t"], "k": c["k"],
                                "share": c["t"] / (c["t"] + c["k"]) if c["t"] + c["k"] else None}
    return out


def profile(ps, labels, top=8):
    """The features that add most to T, with each head letter's mean residual in sd units."""
    r, w, keys = residuals(ps)
    x, _ = features([p["body"] for p in ps])
    rows = []
    for j, key in enumerate(keys):
        row = {"feature": " ".join(key), "T part": 0.0, "heads": {}}
        for head in HEADS:
            m = np.array([l == head for l in labels])
            s = float(w[m] @ r[m, j])
            row["T part"] += s * s / float(w[m].sum())
            row["heads"][head] = {"residual": s / float(w[m].sum()),
                                  "share": float(w[m] @ x[m, j] / w[m].sum())}
        rows.append(row)
    return sorted(rows, key=lambda row: -row["T part"])[:top]


def score(ivtff, out):
    gate_result = json.loads((out / "gate.json").read_text())
    t.check(gate_result["passed"], "gate did not pass: control-failed")
    t.check(gate_result["inputs"] == inputs(ivtff), "inputs changed since the gate")
    result = {"inputs": inputs(ivtff)}
    for name in t.FILES:
        ps, _ = load(ivtff, name)
        heads = [p["head"] for p in ps]
        main = test(ps, heads, generator(seeded(f"score:{name}:head")), DRAWS)
        again, n = recount(ps, heads)
        t.check(math.isclose(again, main["T"], rel_tol=1e-9), f"{name} recount {again} {main['T']}")
        later = paired([p for p in ps if p["next"]])
        nxt = test(later, [p["next"] for p in later], generator(seeded(f"score:{name}:next")), DRAWS)
        # the pilot's labeling: the next eligible paragraph
        pairs = [(ps[a], ps[b]["head"]) for ix in by_page(ps).values() if len(ix) > 2
                 for a, b in zip(ix, ix[1:])]
        eligible = test([p for p, _ in pairs], [l for _, l in pairs],
                        generator(seeded(f"score:{name}:next-eligible")), DRAWS)
        result[name] = {
            "head": {**main, "paragraphs": len(ps), "pages": len(by_page(ps)), "features": n,
                     "recount T": again},
            "next head": {**nxt, "paragraphs": len(later), "pages": len(by_page(later)),
                          "same as own head": sum(p["next"] == p["head"] for p in later)},
            "next eligible head": {**eligible, "paragraphs": len(pairs)},
            "t share": t_share(ps),
            "profile": profile(ps, heads),
        }
        print(name, {k: (round(result[name][k]["p"], 4), round(result[name][k]["ratio"], 3))
                     for k in ("head", "next head", "next eligible head")})
    head = [result[name]["head"]["p"] for name in t.FILES]
    placebo = [result[name]["next head"]["p"] for name in t.FILES]
    if all(p <= ALPHA for p in head):
        result["verdict"] = "supported" if all(p > ALPHA for p in placebo) else "explained-by-control"
    else:
        result["verdict"] = "refuted" if all(p > .05 for p in head) else "undecided"
    print("verdict", result["verdict"])
    t.save(out, "score", result)


def made_up(rng, tied):
    ps = []
    for page in range(30):
        for i in range(4):
            head = rng.choice("pt")
            words = ["daiin", "chedy", "qokeey", "shedy", "ol", "aiin"]
            weights = [3, 3, 3, 3 if not (tied and head == "t") else 9, 2, 2]
            raw = rng.choices(words, weights, k=30)
            ps.append({"page": str(page), "first": i == 0, "head": head, "raw": raw,
                       "body": [units(w) for w in raw]})
    return ps


def fixture(ivtff, out):
    t.check(units("chckhdy") == ["ch", "cGh", "d", "y"], "bench gallows")
    t.check(units("qokeedy") == ["q", "o", "G", "e", "e", "d", "y"], "gallows")
    t.check([gallows(w) for w in ("cphol", "tchedy", "okal", "?p")] == ["p", "t", None, None], "heads")
    got, unclosed = paragraphs(['<f1r> <! $L=B>', '<f1r.1,@P0> <%>tol<->shedy',
                                '<f1r.2,+P0> ar<~>al<$>', '<f1r.3,@P0> <%>kol'])
    t.check([p["lines"] for p in got] == [[["tol", "shedy"], ["ar", "al"]]] and unclosed == 1,
            "gaps and paragraphs")
    result = {}
    for tied in (False, True):
        ps = made_up(seeded(f"fixture:{tied}"), tied)
        labels = [p["head"] for p in ps]
        got = test(ps, labels, generator(seeded(f"fixture:draws:{tied}")), GATE_DRAWS)
        t.check(math.isclose(recount(ps, labels)[0], got["T"], rel_tol=1e-9), "recount")
        result["tied" if tied else "untied"] = got
    t.check(result["tied"]["p"] <= ALPHA < result["untied"]["p"], "made-up tie")
    ps = made_up(seeded("fixture:plant"), False)
    labels = [p["head"] for p in ps]
    for p, l, q in zip(ps, labels, plant(ps, labels, 1.0, seeded("fixture:swap"))):
        want = p["body"] if l == "p" else [["sh" if u == "ch" else "ch" if u == "sh" else u for u in w]
                                           for w in p["body"]]
        t.check(q["body"] == want, "plant")
    t.save(out, "fixture", result)
    print("fixture pass")


def main():
    t.check(len(sys.argv) == 4 and sys.argv[3] in ("fixture", "gate", "score"), __doc__)
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    {"fixture": fixture, "gate": gate, "score": score}[sys.argv[3]](ivtff, out)


if __name__ == "__main__":
    main()
