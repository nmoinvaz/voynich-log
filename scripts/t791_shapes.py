"""T791. Does the sh plume's shape carry the q-next link in Claston's alphabet? Plan: results/t791/plan.md.

Usage: t791_shapes.py GC2A TABLES OUTDIR fixture|gate|score|report
Only score joins a real shape or a real sh/ch contrast to the next word. The gate uses shuffled or
planted shapes and a simulated next word.
"""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from random import Random

import numpy as np

SEED, NULLS, RUNS, ALPHA, CHUNK = 791, 10000, 200, .05, 1000
SH, CH, Q = "!%+235", "1", "4"
CLASSES = ("2", "3", "5", "rare")
GLYPHS = {"2": 3152, "3": 495, "5": 378, "%": 133, "+": 87, "!": 44}  # paragraph loci
UNITS = {"2": 2956, "3": 459, "5": 349, "rare": 237}
INFORMATIVE = {"A": [2439, 797], "B": [2389, 729], "C": [1378, 601]}  # units and non-2 units in strata holding 2 and non-2
PLANT, CLUSTER_SD, CONTROL_GAP, CONTROL_P = .08, 1, .05, .001
STRATA = {"A": lambda u: (u["page"], u["word"][-2:]),
          "B": lambda u: (u["section"], u["language"], u["word"]),
          "C": lambda u: u["line"]}
HEADER = re.compile(r"<(f\w+)>\s+<!(.*?)>")
LOCUS = re.compile(r"<(f[\w.]+),[@+*=&~/!]P\w?>\s*(.*)")


def check(ok, message):
    if not ok:
        sys.exit(f"check failed: {message}")


def load(lines, table):
    """Paragraph words with a bench and a next word on the line, and the raw sh glyph counts."""
    raw, sh, ch, page, meta = Counter(), [], [], None, {}
    for line in lines:
        if m := HEADER.match(line):
            page, meta = m[1], dict(re.findall(r"\$(\w)=(\w)", m[2]))
            continue
        if not (m := LOCUS.match(line)):
            continue
        text = re.sub(r"<[%$~]>", "", re.sub(r"<!.*?>", "", m[2])).replace("<->", ".")
        raw.update(c for c in re.findall(r"@\d+;|.", text) if len(c) == 1 and c in SH)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        words = [w for w in re.split(r"[.,\s]+", re.sub(r"[{}']", "", text)) if w]
        for w, after in zip(words, words[1:]):
            chars = re.findall(r"@\d+;|.", w)
            eva = [table.get(c, "?") for c in chars]
            shapes = [c for c in chars if c in SH]
            if any("?" in e for e in eva) or not (shapes or CH in chars):
                continue
            unit = {"page": page, "section": meta.get("I"), "language": meta.get("L"), "line": m[1],
                    "word": "".join(eva).lower(), "q": int(after.startswith(Q))}
            if shapes:
                first = chars.index(shapes[0])
                frame = "".join(eva[:first] + ["ch"] + eva[first + 1:]).lower()
                sh.append(unit | {"frame": frame, "shape": CLASSES.index(shapes[0] if shapes[0] in "235" else "rare")})
            else:
                ch.append(unit | {"frame": unit["word"], "shape": None})
    return sh, ch, dict(raw)


def ids(rows, key):
    seen = {}
    return np.array([seen.setdefault(key(r), len(seen)) for r in rows])


class Strata:
    """Within-stratum shuffles over the units whose stratum holds 2 or more."""

    def __init__(self, sid):
        size = np.bincount(sid)
        self.idx = np.flatnonzero(size[sid] > 1)
        self.idx = self.idx[np.argsort(sid[self.idx], kind="stable")]
        self.sid = np.unique(sid[self.idx], return_inverse=True)[1]
        self.size = np.bincount(self.sid).astype(float)

    def shuffles(self, rng, n=NULLS):
        out = []
        for done in range(0, n, CHUNK):
            keys = rng.random((min(CHUNK, n - done), len(self.sid))) + self.sid
            out.append(np.argsort(keys, axis=1).astype(np.int16))
        return out

    def moments(self, labels, y, k):
        """Residual q, its one-hot classes and the covariance of the class sums under the shuffle."""
        labels, y = labels[self.idx], y[self.idx].astype(float)
        share = np.bincount(self.sid, y) / self.size
        fpc = share * (1 - share) * self.size / (self.size - 1)
        x = np.stack([labels == c for c in range(1, k)], 1).astype(float)
        n = np.stack([np.bincount(self.sid, x[:, j], len(self.size)) for j in range(k - 1)])
        cov = np.diag((fpc * n).sum(1)) - (fpc / self.size * n) @ n.T
        return y - share[self.sid], x, cov

    def test(self, labels, y, shuffles, k=len(CLASSES)):
        res, x, cov = self.moments(labels, y, k)
        inverse = np.linalg.pinv(cov)

        def stat(u):
            return np.einsum("ri,ij,rj->r", u, inverse, u)
        observed = float(stat((res @ x)[None])[0])
        null = np.concatenate([stat(res[perm] @ x) for perm in shuffles])
        return observed, float((1 + (null >= observed - 1e-9).sum()) / (len(null) + 1))


def informative(rows, key):
    sid = ids(rows, key)
    minor = np.array([r["shape"] != 0 for r in rows])
    n_minor, size = np.bincount(sid, minor), np.bincount(sid)
    keep = ((n_minor > 0) & (n_minor < size))[sid]
    return [int(keep.sum()), int(minor[keep].sum())]


def gap(rows, labels, group):
    """Cochran's weighted difference in q share, rows labelled 1 minus rows labelled 0, within frames."""
    sid = ids(rows, lambda r: (r["section"], r["language"], r["frame"]))
    y = np.array([r["q"] for r in rows], float)
    one = (labels == group).astype(float)
    size = np.bincount(sid).astype(float)
    n1, y1, total = np.bincount(sid, one), np.bincount(sid, one * y), np.bincount(sid, y)
    weight = (n1 * (size - n1) / size).sum()
    return float((y1 - n1 * total / size).sum() / weight)


def real(data, tables):
    sh, ch, raw = load(data.read_text(encoding="latin-1").splitlines(), json.loads(tables.read_text())["GC"])
    check(raw == GLYPHS, f"glyph counts {raw}")
    units = {name: sum(u["shape"] == j for u in sh) for j, name in enumerate(CLASSES)}
    check(units == UNITS, f"class counts {units}")
    info = {name: informative(sh, key) for name, key in STRATA.items()}
    check(info == INFORMATIVE, f"informative units {info}")
    return sh, ch, {"glyphs": raw, "units": units, "informative": info, "ch_units": len(ch),
                    "sha256": hashlib.sha256(data.read_bytes()).hexdigest()}


def generator(rng):
    return np.random.default_rng(rng.getrandbits(64))


def logistic(x):
    return 1 / (1 + np.exp(-x))


def stand_in(sh, rng, shapes, rate, cells, kind):
    """One stand-in data set: shapes and next-word q that carry no real pairing."""
    n = len(sh)
    shuffled = shapes[np.lexsort((rng.random(n), cells["A"]))]
    if kind == "none":
        return shuffled, (rng.random(n) < rate).astype(int)
    if kind == "plant":
        return shuffled, (rng.random(n) < np.clip(rate + PLANT * (shuffled != 0), 0, 1)).astype(int)
    level, group = kind.split()
    g = cells[group]
    k = g.max() + 1
    share = np.bincount(shapes, minlength=len(CLASSES)) / n
    shape_effect = CLUSTER_SD * rng.standard_normal((k, len(CLASSES)))
    q_effect = CLUSTER_SD * rng.standard_normal(k)
    if level == "correlated":
        q_effect = (shape_effect[:, 1:].mean(1) - shape_effect[:, 0]) * np.sqrt(3) / 2
    weight = share * np.exp(shape_effect[g])
    drawn = (rng.random(n)[:, None] > (weight / weight.sum(1, keepdims=True)).cumsum(1)).sum(1)
    base = np.clip(rate, .02, .9)
    p = logistic(np.log(base / (1 - base)) + q_effect[g])
    return np.minimum(drawn, len(CLASSES) - 1), (rng.random(n) < p).astype(int)


# arm, stand-in kind, tests that must call it, side and bar of 200 runs
ARMS = (("shape effect +8", "plant", "AB", ">=", 150), ("none", "none", "AB", "<=", 20),
        ("word clustering", "independent word", "AB", "<=", 20),
        ("page clustering", "independent page", "AB", "<=", 20),
        ("line clustering", "independent line", "AB", "<=", 20),
        ("tied word", "correlated word", "ABC", "<=", 20), ("tied page", "correlated page", "ABC", "<=", 20),
        ("tied line", "correlated line", "ABC", "<=", 20))


def gate(sh, meta, out):
    rng = Random(SEED + 2)
    designs = {name: Strata(ids(sh, key)) for name, key in STRATA.items()}
    shuffles = {name: d.shuffles(generator(rng)) for name, d in designs.items()}
    draw = generator(rng)
    shapes = np.array([u["shape"] for u in sh])
    q = np.array([u["q"] for u in sh], float)
    b = ids(sh, STRATA["B"])
    rate = (np.bincount(b, q) / np.bincount(b))[b]  # q by section x language x word, shapes pooled
    cells = {"A": ids(sh, STRATA["A"]), "word": ids(sh, lambda u: u["word"]),
             "page": ids(sh, lambda u: u["page"]), "line": ids(sh, lambda u: u["line"])}

    arms = []
    for name, kind, tests, side, bar in ARMS:
        hits = Counter()
        for _ in range(RUNS):
            labels, y = stand_in(sh, draw, shapes, rate, cells, kind)
            called = {s: designs[s].test(labels, y, shuffles[s])[1] <= ALPHA for s in STRATA}
            hits.update({s: called[s] for s in STRATA})
            hits.update({"AB": called["A"] and called["B"], "ABC": all(called.values())})
        a = {"arm": name} | {s: int(hits[s]) for s in (*STRATA, "AB", "ABC")}
        a |= {"runs": RUNS, "counted": tests, "bar": f"{side} {bar}",
              "passed": a[tests] >= bar if side == ">=" else a[tests] <= bar}
        print(f"{name}: " + ", ".join(f"{s} {a[s]}" for s in (*STRATA, "AB", "ABC")), flush=True)
        arms.append(a)
    result = {"arms": arms, "passed": all(a["passed"] for a in arms), **meta}
    (out / "gate.json").write_text(json.dumps(result, indent=1) + "\n")


def score(sh, ch, meta, out):
    check(json.loads((out / "gate.json").read_text())["passed"], "gate not passed: untestable")
    rng = Random(SEED)
    both = sh + ch
    is_sh = np.array([int(u["shape"] is not None) for u in both])
    y = np.array([u["q"] for u in both])
    frames = Strata(ids(both, lambda r: (r["section"], r["language"], r["frame"])))
    res, x, _ = frames.moments(is_sh, y, 2)
    observed = float(res @ x[:, 0])
    null = np.concatenate([res[perm] @ x[:, 0] for perm in frames.shuffles(generator(rng))])
    control = {"gap": round(gap(both, is_sh, 1), 4),
               "p": float((1 + (null >= observed - 1e-9).sum()) / (len(null) + 1))}
    control["passed"] = control["gap"] >= CONTROL_GAP and control["p"] <= CONTROL_P
    result = {"control": control}
    if control["passed"]:
        shapes, y = np.array([u["shape"] for u in sh]), np.array([u["q"] for u in sh])
        tests = {}
        for name, key in STRATA.items():
            d = Strata(ids(sh, key))
            stat, p = d.test(shapes, y, d.shuffles(generator(rng)))
            tests[name] = {"statistic": round(stat, 3), "p": round(p, 5)}
        called = {name: t["p"] <= ALPHA for name, t in tests.items()}
        result["tests"] = tests
        result["verdict"] = "supported" if all(called.values()) else "refuted" if not called["B"] else "undecided"
        classes = {}
        for j, name in enumerate(CLASSES):
            rows = [u for u in both if u["shape"] in (j, None)]
            labels = np.array([int(u["shape"] == j) for u in rows])
            classes[name] = {"units": UNITS[name], "gap_against_ch": round(gap(rows, labels, 1), 4)}
        result["classes"] = classes
    else:
        result["verdict"] = "untestable"
    print(json.dumps(result))
    (out / "score.json").write_text(json.dumps(result | meta, indent=1) + "\n")


def fixture():
    rng = generator(Random(SEED))
    sid = np.repeat(np.arange(30), 8)
    shapes = np.tile(np.repeat(np.arange(4), 2), 30)
    d = Strata(sid)
    shuffles = d.shuffles(rng)
    stat, p = d.test(shapes, (shapes == 1).astype(int), shuffles)
    check(p < .001, f"known shape effect: statistic {stat}, p {p}")
    print(f"known shape effect: statistic {stat:.1f}, p {p:.4f}")
    stat, p = d.test(shapes, sid % 2, shuffles)
    check(stat == 0 and p == 1, f"constant strata: statistic {stat}, p {p}")
    print(f"constant strata: statistic {stat:.1f}, p {p:.4f}")
    y = (rng.random(len(sid)) < .3).astype(int)
    res, x, cov = d.moments(shapes, y, 4)
    sums = np.concatenate([res[perm] @ x for perm in shuffles])
    check(np.allclose(sums.mean(0), 0, atol=.15) and np.allclose(np.cov(sums.T), cov, rtol=.08, atol=.3),
          f"shuffle covariance {np.cov(sums.T)}, closed form {cov}")
    print("closed-form covariance matches the shuffles")
    lines = ["<f1r>      <! $I=H $L=A>", "<f1r.1,@P0>       <%>2o.4oy<->1o.3[o:a].8a1o.%o<$>",
             "<f1r.2,@Lz>       2o.4o"]
    table = {"1": "ch", "2": "sh", "3": "sh", "%": "sh", "4": "q", "8": "d", "a": "a", "o": "o", "y": "y"}
    sh, ch, raw = load(lines, table)
    got = [(u["word"], u["frame"], u["shape"], u["q"]) for u in sh + ch]
    want = [("sho", "cho", 0, 1), ("sho", "cho", 1, 0), ("cho", "cho", None, 0), ("dacho", "dacho", None, 0)]
    check(got == want and raw == {"2": 1, "3": 1, "%": 1}, f"loader {got} {raw}")
    check(abs(gap(sh + ch, np.array([1, 1, 0, 0]), 1) - .5) < 1e-9, "gap")
    print("loader reads the snippet and the gap is as worked by hand")


def report(out):
    g, s = (json.loads((out / f"{n}.json").read_text()) for n in ("gate", "score"))
    info = s["informative"]
    text = ["# T791 tables", "", f"Units: {sum(s['units'].values()):,} sh words with a next word on the line, "
            f"and {s['ch_units']:,} ch words for the control. Informative: "
            + ", ".join(f"{k} {v[0]:,}" for k, v in info.items()) + ".",
            "", "## Gate", "", "| Plant | A | B | C | A and B | All three | Bar | On |",
            "|---|---:|---:|---:|---:|---:|---|---|"]
    text += [f"| {a['arm']} | {a['A']} | {a['B']} | {a['C']} | {a['AB']} | {a['ABC']} | {a['bar']} | "
             f"{'A and B' if a['counted'] == 'AB' else 'all three'} |" for a in g["arms"]]
    c = s["control"]
    text += ["", "Counts are of 200 runs.", "", "## Control", "",
             f"sh against ch in v101: +{100 * c['gap']:.1f} points, p = {c['p']:.4f}.", "",
             "## Shapes", "", "| Stratification | Statistic (3 df) | p |", "|---|---:|---:|"]
    text += [f"| {k} | {v['statistic']} | {v['p']:.4f} |" for k, v in s["tests"].items()]
    text += ["", "| Shape | Units | q next, against ch (points) |", "|---|---:|---:|"]
    text += [f"| {k} | {v['units']:,} | {100 * v['gap_against_ch']:+.1f} |" for k, v in s["classes"].items()]
    text += ["", f"Verdict: **{s['verdict']}**."]
    (out / "t791.md").write_text("\n".join(text) + "\n")


def main():
    data, tables, out, phase = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    if phase == "fixture":
        return fixture()
    if phase == "report":
        return report(out)
    sh, ch, meta = real(data, tables)
    if phase == "gate":
        return gate(sh, meta, out)
    score(sh, ch, meta, out)


if __name__ == "__main__":
    main()
