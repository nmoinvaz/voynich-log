"""T788. Does a word keep its d form in Claston's alphabet? Plan: results/t788/plan.md.

Usage: t788_forms.py GC2A TABLES OUTDIR fixture|gate|score|report
Only score joins the real form labels to word types. The gate uses the labels' totals per stratum.
"""
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from random import Random

import numpy as np

SEED, NULLS, RUNS, ALPHA, CHUNK = 788, 10000, 200, .05, 1000
FORMS, MAIN, MIN_HALF = "876", "8", 3
RAW = {"8": 9429, "7": 2370, "6": 88}  # paragraph loci, every reading
FILED = {"tokens": 8077, "types": 117, "covered": 5527, "share": .229}
ARMS = (("word preference", "word", .5, ">=", 160), ("none", None, 0, "<=", 20),
        ("local copying", "page_word", 1, "<=", 20), ("line drift", "line", 1, "<=", 20))
HEADER = re.compile(r"<(f\w+)>\s+<!.*?\$Q=(\w)")
LOCUS = re.compile(r"<(f[\w.]+),[@+*=&~/!]P\w?>\s*(.*)")


def check(ok, message):
    if not ok:
        sys.exit(f"check failed: {message}")


def load(lines, table):
    """One d token per line, EVA word and glyph context, the raw form counts and the quires in order."""
    raw, quires, rows, page, quire = Counter(), [], {}, None, None
    for line in lines:
        if m := HEADER.match(line):
            page, quire = m[1], m[2]
            if quire not in quires:
                quires.append(quire)
            continue
        if not (m := LOCUS.match(line)):
            continue
        loc, text = m[1], re.sub(r"<!.*?>", "", m[2])
        first = int("<%>" in text)
        text = re.sub(r"<[%$~]>", "", text).replace("<->", ".")
        raw.update(c for c in re.findall(r"@\d+;|.", text) if c in FORMS)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        words = [w for w in re.split(r"[.,\s]+", re.sub(r"[{}']", "", text)) if w]
        for i, w in enumerate(words):
            chars = re.findall(r"@\d+;|.", w)
            eva = [table.get(c, "?") for c in chars]
            if any("?" in e for e in eva):
                continue
            word, pos = "".join(eva).lower(), 0
            place = 0 if i == 0 else 2 if i == len(words) - 1 else 1
            for c, e in zip(chars, eva):
                if c in FORMS:
                    prev = word[pos - 1] if pos else "^"
                    nxt = word[pos + len(e)] if pos + len(e) < len(word) else "$"
                    rows[loc, word, prev, nxt] = {
                        "page": page, "quire": quire, "line": loc, "word": word,
                        "stratum": (page, prev, nxt, place, first), "label": int(c != MAIN)}
                pos += len(e)
    return list(rows.values()), dict(raw), quires


class Design:
    """Tokens of strata holding 2+ word types, and the types with enough tokens in both halves."""

    def __init__(self, rows, quires, min_half=MIN_HALF):
        strata = defaultdict(list)
        for r in rows:
            strata[r["stratum"]].append(r)
        kept = [s for s in strata.values() if len({r["word"] for r in s}) > 1]
        self.rows = [r for s in kept for r in s]
        self.sizes = np.array([len(s) for s in kept])
        self.sid = np.repeat(np.arange(len(kept)), self.sizes)
        self.start = np.cumsum(self.sizes) - self.sizes
        self.y = np.array([r["label"] for r in self.rows], np.uint8)
        half = [quires.index(r["quire"]) % 2 for r in self.rows]
        count = [Counter(r["word"] for r, h in zip(self.rows, half) if h == a) for a in (0, 1)]
        self.types = sorted(w for w in count[0] if count[0][w] >= min_half and count[1][w] >= min_half)
        at = {w: j for j, w in enumerate(self.types)}
        self.idx, self.at, self.pairs = [], [], []
        for a in (0, 1):
            tokens = sorted((at[r["word"]], i) for i, (r, h) in enumerate(zip(self.rows, half))
                            if h == a and r["word"] in at)
            self.idx.append(np.array([i for _, i in tokens], int))
            self.at.append(np.cumsum([0] + [count[a][w] for w in self.types])[:-1])
            m = Counter((j, self.sid[i]) for j, i in tokens)
            self.pairs.append((np.array([j for j, _ in m], int), np.array([s for _, s in m], int),
                               np.array(list(m.values()), float)))

    def shares(self, y):
        return np.add.reduceat(y.astype(float), self.start) / self.sizes

    def moments(self, y):
        """Mean and variance of each type's minority count under the shuffle, per half."""
        p, n, out = self.shares(y), self.sizes, []
        for j, s, m in self.pairs:
            mean = np.bincount(j, m * p[s], len(self.types))
            var = np.bincount(j, m * p[s] * (1 - p[s]) * (n[s] - m) / (n[s] - 1), len(self.types))
            out.append((mean, var))
        return out

    def counts(self, labels, a):
        """labels: runs x the tokens of half a, in type order."""
        if not self.types:
            return np.zeros((len(labels), 0))
        return np.add.reduceat(labels, self.at[a], axis=1, dtype=np.int32)

    def z(self, counts, moments):
        ok = (moments[0][1] > 1e-12) & (moments[1][1] > 1e-12)
        return [(c[:, ok] - mean[ok]) / np.sqrt(var[ok]) for c, (mean, var) in zip(counts, moments)], ok

    def shuffles(self, rng, n=NULLS):
        """Within-stratum permutations, cut to the tokens each half counts."""
        out = [[], []]
        for done in range(0, n, CHUNK):
            keys = rng.random((min(CHUNK, n - done), len(self.y))) + self.sid
            perm = np.argsort(keys, axis=1).astype(np.int16)
            for a in (0, 1):
                out[a].append(perm[:, self.idx[a]])
        return [np.concatenate(o) for o in out]

    def test(self, y, shuffles):
        moments = self.moments(y)
        z, _ = self.z([self.counts(y[None, self.idx[a]], a) for a in (0, 1)], moments)
        observed = float((z[0] * z[1]).sum())
        null = []
        for i in range(0, len(shuffles[0]), CHUNK):
            zs, _ = self.z([self.counts(y[shuffles[a][i:i + CHUNK]], a) for a in (0, 1)], moments)
            null.append((zs[0] * zs[1]).sum(axis=1))
        null = np.concatenate(null)
        return observed, float((1 + (null >= observed - 1e-9).sum()) / (len(null) + 1)), null


def generator(rng):
    return np.random.default_rng(rng.getrandbits(64))


def real(data, tables):
    rows, raw, quires = load(data.read_text(encoding="latin-1").splitlines(),
                             json.loads(tables.read_text())["GC"])
    check(raw == RAW, f"form counts {raw}")
    d = Design(rows, quires)
    covered = sum(len(i) for i in d.idx)
    got = {"tokens": len(d.y), "types": len(d.types), "covered": covered, "share": round(float(d.y.mean()), 3)}
    check(got == FILED, f"units {got}")
    return d, {"raw": raw, "d_tokens": len(rows), "units": got, "quires": quires,
               "sha256": hashlib.sha256(data.read_bytes()).hexdigest()}


def plant(d, rng, group, sd):
    """Stand-in labels with each stratum's share, shifted by a random effect per group."""
    share = d.shares(d.y)[d.sid]
    if group is None:
        return d.y[np.argsort(rng.random(len(d.y)) + d.sid)]
    keys = {"word": lambda r: r["word"], "page_word": lambda r: (r["page"], r["word"]),
            "line": lambda r: r["line"]}
    ids = {}
    g = np.array([ids.setdefault(keys[group](r), len(ids)) for r in d.rows])
    clipped = np.clip(share, 1e-3, 1 - 1e-3)
    p = 1 / (1 + np.exp(-(np.log(clipped / (1 - clipped)) + sd * rng.standard_normal(len(ids))[g])))
    mixed = (share > 0) & (share < 1)
    return np.where(mixed, rng.random(len(share)) < p, share).astype(np.uint8)


def fixture():
    def made(label):
        rows = [{"quire": q, "word": w, "stratum": (q, s), "label": label(s, w)}
                for q in "AB" for s in range(20) for w in ("aa", "bb", "cc")]
        return Design(rows, ["A", "B"])
    rng = generator(Random(SEED))
    d = made(lambda s, w: int(w == "aa"))
    observed, p, _ = d.test(d.y, d.shuffles(rng))
    check(len(d.types) == 3 and p < .001, f"known preference: {len(d.types)} types, p {p}")
    print(f"known preference: S {observed:.1f}, p {p:.4f}")
    d = made(lambda s, w: s % 2)
    observed, p, _ = d.test(d.y, d.shuffles(rng))
    check(observed == 0 and p == 1, f"constant strata: S {observed}, p {p}")
    print(f"constant strata: S {observed:.1f}, p {p:.4f}")
    d = made(lambda s, w: int((s + len(w) + ord(w[0])) % 3 == 0 or (s % 4 == 0 and w == "bb")))
    shuffles = d.shuffles(rng)
    for a, (mean, var) in enumerate(d.moments(d.y)):
        c = d.counts(d.y[shuffles[a]], a)
        check(np.allclose(c.mean(0), mean, atol=.1) and np.allclose(c.var(0), var, rtol=.08, atol=.05),
              f"half {a}: shuffles {c.mean(0)} {c.var(0)}, closed form {mean} {var}")
    print("closed-form mean and variance match the shuffles")
    lines = ["<f1r>      <! $Q=A $P=A>", "<f1r.1,@P0>       <%>8a7.[6:8]o<->k@152;8.89",
             "<f1r.2,+P0>       89<$>", "<f1r.3,@Lz>       888"]
    table = {"8": "d", "7": "d", "6": "d", "a": "a", "o": "o", "9": "y", "k": "t"}
    rows, raw, quires = load(lines, table)
    got = [(r["line"], r["word"], r["stratum"][1:], r["label"]) for r in rows]
    want = [("f1r.1", "dad", ("^", "a", 0, 1), 0), ("f1r.1", "dad", ("a", "$", 0, 1), 1),
            ("f1r.1", "do", ("^", "o", 1, 1), 1), ("f1r.1", "dy", ("^", "y", 2, 1), 0),
            ("f1r.2", "dy", ("^", "y", 0, 0), 0)]
    check(got == want and raw == {"8": 5, "7": 1, "6": 1} and quires == ["A"], f"loader {got} {raw}")
    print("loader reads the snippet")


def gate(d, meta, out):
    rng = Random(SEED + 1)
    shuffles, draw = d.shuffles(generator(rng)), generator(rng)
    arms = []
    for name, group, sd, side, bar in ARMS:
        called = sum(d.test(plant(d, draw, group, sd), shuffles)[1] <= ALPHA for _ in range(RUNS))
        passed = called >= bar if side == ">=" else called <= bar
        arms.append({"arm": name, "sd": sd, "called": called, "runs": RUNS, "bar": f"{side} {bar}",
                     "passed": passed})
        print(f"{name}: {called}/{RUNS} (bar {side} {bar})", flush=True)
    result = {"arms": arms, "passed": all(a["passed"] for a in arms), **meta}
    (out / "gate.json").write_text(json.dumps(result, indent=1) + "\n")


def score(d, meta, out):
    check(json.loads((out / "gate.json").read_text())["passed"], "gate not passed: untestable")
    observed, p, null = d.test(d.y, d.shuffles(generator(Random(SEED + 2))))
    moments = d.moments(d.y)
    counts = [d.counts(d.y[None, d.idx[a]], a) for a in (0, 1)]
    z, ok = d.z(counts, moments)
    size = [np.diff(np.append(d.at[a], len(d.idx[a]))) for a in (0, 1)]
    types = [{"word": w, "n": [int(size[a][j]) for a in (0, 1)],
              "minority": [int(counts[a][0, j]) for a in (0, 1)],
              "expected": [round(float(moments[a][0][j]), 2) for a in (0, 1)],
              "z": [round(float(z[a][0, k]), 3) for a in (0, 1)]}
             for k, (j, w) in enumerate((j, w) for j, w in enumerate(d.types) if ok[j])]
    result = {"S": round(observed, 3), "p": round(p, 5), "null_mean": round(float(null.mean()), 3),
              "null_sd": round(float(null.std()), 3), "null_95": round(float(np.quantile(null, .95)), 3),
              "correlation": round(float(np.corrcoef(z[0][0], z[1][0])[0, 1]), 3), "types_used": len(types),
              "verdict": "supported" if p <= ALPHA else "refuted", "types": types, **meta}
    (out / "score.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("types", "quires", "sha256")}))


def report(out):
    g, s = (json.loads((out / f"{n}.json").read_text()) for n in ("gate", "score"))
    u = s["units"]
    text = ["# T788 tables", "",
            f"Units: {u['tokens']:,} d tokens in strata holding 2+ words, of {s['d_tokens']:,}. "
            f"{u['types']} word types with 3+ in each half cover {u['covered']:,}.", "",
            "## Gate", "", "| Plant | SD | Called | Bar |", "|---|---:|---:|---|"]
    text += [f"| {a['arm']} | {a['sd']} | {a['called']}/{a['runs']} | {a['bar']} |" for a in g["arms"]]
    text += ["", "## Real labels", "", "| Measure | Value |", "|---|---:|",
             f"| S | {s['S']} |", f"| one-sided p | {s['p']:.4f} |",
             f"| shuffle mean, SD | {s['null_mean']}, {s['null_sd']} |", f"| shuffle 95% | {s['null_95']} |",
             f"| correlation of z across halves | {s['correlation']} |", f"| word types used | {s['types_used']} |",
             "", f"Verdict: **{s['verdict']}**.", "", "## Ten largest terms (post hoc)", "",
             "Minority means form 7 or 6. Counts are given as half A, half B.", "",
             "| Word | Tokens | Minority | Expected | z |", "|---|---|---|---|---|"]
    for t in sorted(s["types"], key=lambda t: -t["z"][0] * t["z"][1])[:10]:
        text.append("| {} | {}, {} | {}, {} | {}, {} | {:+.1f}, {:+.1f} |".format(
            t["word"], *t["n"], *t["minority"], *t["expected"], *t["z"]))
    (out / "t788.md").write_text("\n".join(text) + "\n")


def main():
    data, tables, out, phase = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    if phase == "fixture":
        return fixture()
    if phase == "report":
        return report(out)
    d, meta = real(data, tables)
    {"gate": gate, "score": score}[phase](d, meta, out)


if __name__ == "__main__":
    main()
