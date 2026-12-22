"""T781. Do the quire 20 margin stars classify their paragraphs? Plan: results/t781/plan.md.

Usage: t781_stars.py DATA OUTDIR fixture|gate|score|report
DATA holds ZL3b-n.txt and IT2a-n.txt. Only score pairs the real star classes with the text.
"""
import json
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path
from random import Random

import numpy as np

SEED, COPIES, NULLS, HITS, FALSE_CALLS = 781, 20, 10000, 16, 2
ALPHA, CONFIRM = .0125, .05
NO_MATCH = {"f108v", "f111r", "f111v", "f116r"}  # stars and paragraphs don't match one to one
READINGS = ("ZL3b", "IT2a")
DESIGNS = ("points", "dot")
SETS = {"words": 10, "bigrams": 20}  # least uses for a feature
PLANTS = {"vocabulary": "words", "glyph": "bigrams"}  # plant and the set that must find it
MIX, PREFIX, POOL, MID = .05, .4, 5, (10, 60)
UNITS = {"points": {"paragraphs": 214, "classes": [86, 128], "pages": 18},
         "dot": {"paragraphs": 191, "pages": 16}}
LOCUS = re.compile(r"<(f[\w.]+),[@+*=&~/!]P\w?>\s*(.*)")


def check(ok, message):
    if not ok:
        sys.exit(f"check failed: {message}")


def paragraphs(path):
    """Quire T star paragraphs, without each page's first, with the comment above each."""
    page, meta, star, out = None, {}, None, []
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        if m := re.match(r"<(f\w+)>\s+<!(.*)>", line):
            page, meta, star = m[1], dict(re.findall(r"\$(\w)=(\w)", m[2])), None
        elif line.startswith("#"):
            if re.search(r"(light|dark|lightish|darkish) star", line, re.I):
                star = line[1:].strip().lower()
        elif (m := LOCUS.match(line)) and meta.get("Q") == "T" and meta.get("I") == "S" and page not in NO_MATCH:
            if "<%>" in m[2]:
                out.append({"page": page, "star": star, "loci": []})
                star = None
            if out and out[-1]["page"] == page:
                out[-1]["loci"].append(m[1])
    seen, kept = set(), []
    for p in out:
        if p["page"] in seen and p["star"]:
            kept.append(p)
        seen.add(p["page"])
    return kept


def words(raw):
    t = re.sub(r"<!.*?>|<[%$~]>", "", raw).replace("<->", ".")
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    t = re.sub(r"@\d+;|[{}']", "", t)
    return [w for w in re.split(r"[.,\s]+", t) if w and "?" not in w]


def texts(path):
    """Words of every paragraph-text line, by locus."""
    lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    return {m[1]: words(m[2]) for m in map(LOCUS.match, lines) if m}


def points(star):
    """1 for seven points, 0 for eight, None for anything else or ambiguous."""
    m = re.search(r"(\S+) points?", star)
    return {"7": 1, "8": 0}.get(m[1]) if m else None


def design(paras, name):
    """(paragraph, class) for every unit of one comparison."""
    if name == "points":
        return [(p, points(p["star"])) for p in paras if points(p["star"]) is not None]
    on = Counter(p["page"] for p in paras)
    dotted = Counter(p["page"] for p in paras if "dotted" in p["star"] and "dark" not in p["star"])
    return [(p, int("dotted" in p["star"])) for p in paras
            if dotted[p["page"]] >= .4 * on[p["page"]] and "dark" not in p["star"]]


def by_page(units):
    pages = list(dict.fromkeys(p["page"] for p, _ in units))
    return [np.array([i for i, (p, _) in enumerate(units) if p["page"] == g]) for g in pages]


def stand_in(units, name):
    """Classes that carry the class counts (points) or the alternation (dot), not the real order."""
    base = np.zeros(len(units), int)
    for ix in by_page(units):
        if name == "points":
            base[ix[:sum(units[i][1] for i in ix)]] = 1
        else:
            base[ix] = np.arange(len(ix)) % 2
    return base


def draws(rng, classes, pages, name, n):
    """n labellings: points shuffled within each page, or dot classes kept or swapped by page."""
    out = np.tile(classes, (n, 1))
    for ix in pages:
        own = [int(c) for c in classes[ix]]
        for row in out:
            if name == "points":
                shuffled = own[:]
                rng.shuffle(shuffled)
                row[ix] = shuffled
            elif rng.getrandbits(1):
                row[ix] = [1 - c for c in own]
    return out


def centre(labels, pages):
    a = labels.astype(float)
    for ix in pages:
        a[:, ix] -= a[:, ix].mean(1, keepdims=True)
    return a


def features(word, kind):
    if kind == "words":
        return (word,)
    w = f"^{word}$"
    return tuple(w[i:i + 2] for i in range(len(w) - 1))


def residuals(paras, pages, kind):
    """Per paragraph and feature, the count minus paragraph length times page share."""
    counts = [Counter(f for w in p for f in features(w, kind)) for p in paras]
    total = sum(counts, Counter())
    names = sorted(f for f in total if total[f] >= SETS[kind])
    x = np.array([[c[f] for f in names] for c in counts], float).reshape(len(paras), len(names))
    length = np.array([len(p) for p in paras], float)
    for ix in pages:
        x[ix] -= np.outer(length[ix], x[ix].sum(0) / length[ix].sum())
    return x


def statistic(x, pages, labels):
    """Sum over features of the squared, standardized class total, for each row of centred labels."""
    total = labels @ x
    var = sum(((x[ix] - x[ix].mean(0)) ** 2).sum(0) * (labels[0, ix] ** 2).sum() / max(len(ix) - 1, 1)
              for ix in pages)
    keep = var > 1e-9
    return (total[:, keep] ** 2 / var[keep]).sum(1)


def p_value(x, pages, real, null):
    s = statistic(x, pages, real)[0]
    return float(s), float((1 + (statistic(x, pages, null) >= s - 1e-9).sum()) / (len(null) + 1))


def plant(rng, paras, hi, kind, mid):
    """Change one class's words: swap some for a small vocabulary, or prefix q to some o-words."""
    out = list(paras)
    if kind == "vocabulary":
        pool = rng.sample(mid, POOL)
        for i in np.flatnonzero(hi):
            out[i] = [rng.choice(pool) if rng.random() < MIX else w for w in paras[i]]
    elif kind == "glyph":
        for i in np.flatnonzero(hi):
            out[i] = ["q" + w if w.startswith("o") and rng.random() < PREFIX else w for w in paras[i]]
    return out


def gate_design(rng, paras, pages, base, name, nulls=NULLS):
    """Calls at ALPHA on COPIES random labellings, unplanted and with each plant."""
    freq = Counter(w for p in paras for w in p)
    mid = sorted(w for w in freq if MID[0] <= freq[w] <= MID[1])
    null = centre(draws(rng, base, pages, name, nulls), pages)
    calls = {k: {s: 0 for s in SETS} for k in ("none", *PLANTS)}
    for _ in range(COPIES):
        truth = draws(rng, base, pages, name, 1)
        real = centre(truth, pages)
        for kind in calls:
            made = plant(rng, paras, truth[0], kind, mid)
            for s in SETS:
                calls[kind][s] += int(p_value(residuals(made, pages, s), pages, real, null)[1] <= ALPHA)
    return calls


def passed(calls):
    return (all(calls[k][s] >= HITS for k, s in PLANTS.items())
            and all(n <= FALSE_CALLS for n in calls["none"].values()))


def load(data):
    paras = paragraphs(data / "ZL3b-n.txt")
    out = {name: design(paras, name) for name in DESIGNS}
    for name, units in out.items():
        pages = by_page(units)
        seen = {"paragraphs": len(units), "pages": len(pages)}
        if name == "points":
            ones = sum(c for _, c in units)
            seen["classes"] = [len(units) - ones, ones]
            seen["pages"] = sum(0 < sum(units[i][1] for i in ix) < len(ix) for ix in pages)
        check(seen == UNITS[name], f"{name} units {seen}, expected {UNITS[name]}")
    return out


def reading(units, text):
    """Each unit's words in one transcription, keeping units that have any."""
    found = [(u, [w for l in u[0]["loci"] for w in text.get(l, [])]) for u in units]
    missing = sum(l not in text for u in units for l in u[0]["loci"])
    return [u for u, w in found if w], [w for _, w in found if w], missing


def gate(data, out):
    rng, designs, text = Random(SEED), load(data), texts(data / "ZL3b-n.txt")
    result = {}
    for name in DESIGNS:
        units, paras, missing = reading(designs[name], text)
        check(len(units) == len(designs[name]) and not missing, f"{name}: ZL paragraphs without text")
        calls = gate_design(rng, paras, by_page(units), stand_in(units, name), name)
        result[name] = {"units": len(units), "words": sum(map(len, paras)), "calls": calls, "passed": passed(calls)}
        print(name, result[name], flush=True)
    result["passed"] = all(result[n]["passed"] for n in DESIGNS)
    (out / "gate.json").write_text(json.dumps(result, indent=1) + "\n")


def score(data, out):
    check(json.loads((out / "gate.json").read_text())["passed"], "the gate did not pass")
    designs, result = load(data), {}
    for r in READINGS:
        text, rng = texts(data / f"{r}-n.txt"), Random(SEED)
        for name in DESIGNS:
            units, paras, missing = reading(designs[name], text)
            pages = by_page(units)
            classes = np.array([c for _, c in units])
            real = centre(classes[None, :], pages)
            null = centre(draws(rng, classes, pages, name, NULLS), pages)
            for s in SETS:
                x = residuals(paras, pages, s)
                stat, p = p_value(x, pages, real, null)
                mean = float(statistic(x, pages, null).mean())
                result[f"{r} {name} {s}"] = {"units": len(units), "missing lines": missing,
                                             "features": x.shape[1], "statistic": stat, "null mean": mean, "p": p}
    tests = [f"{name} {s}" for name in DESIGNS for s in SETS]
    supported = [t for t in tests if result[f"ZL3b {t}"]["p"] <= ALPHA and result[f"IT2a {t}"]["p"] <= CONFIRM]
    zl = [t for t in tests if result[f"ZL3b {t}"]["p"] <= ALPHA]
    verdict = "supported" if supported else "undecided" if zl else "refuted"
    (out / "score.json").write_text(json.dumps({"tests": result, "supported": supported, "verdict": verdict},
                                               indent=1) + "\n")
    print(verdict)


def table(head, rows):
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return "\n".join(lines + ["| " + " | ".join(map(str, r)) + " |" for r in rows])


def report(data, out):
    gate_, score_ = (json.loads((out / f"{n}.json").read_text()) for n in ("gate", "score"))
    designs = load(data)
    parts = ["# T781 tables", "## Units (points pages are those with both classes)", table(["Comparison", "Paragraphs", "Pages", "Words (ZL)"], [
        (n, len(designs[n]), UNITS[n]["pages"], gate_[n]["words"]) for n in DESIGNS])]
    parts += [f"## Gate: calls at p <= {ALPHA} on {COPIES} random labellings",
              table(["Comparison", "Plant", "Word test", "Bigram test"], [
                  (n, k, c["words"], c["bigrams"]) for n in DESIGNS for k, c in gate_[n]["calls"].items()])]
    parts += [f"## Real star classes, {NULLS:,} null draws",
              table(["Reading", "Comparison", "Set", "Paragraphs", "Features", "Statistic", "Null mean", "p"], [
                  (*k.split(), v["units"], v["features"], f"{v['statistic']:.1f}", f"{v['null mean']:.1f}",
                   f"{v['p']:.4f}") for k, v in score_["tests"].items()]),
              f"Verdict: **{score_['verdict']}**."]
    (out / "t781.md").write_text("\n\n".join(parts) + "\n")


def fixture():
    """A parser check and a synthetic text where a strong plant must be found and nothing otherwise."""
    check([points(s) for s in ("light star, 7 points, tail", "light star, 8 points", "light star, 7/8 points",
                               "light star, dotted, 8/7 points", "light star, 7? points", "light star, 9 points")]
          == [1, 0, None, None, None, None], "points classes")
    check(words("<%>ab.c[d:e]f,g{hi}<->j?.k<$>") == ["ab", "cdf", "ghi", "k"], "tokenization")
    head = "<f1r>      <! $Q=T $I=S>\n"
    body = "".join(f"# Light star, {7 + i % 2} points\n<f1r.{i},@P0> <%>aa.bb<$>\n" for i in range(4))
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "x.txt"
        path.write_text(head + body)
        got = paragraphs(path)
        check([points(p["star"]) for p in got] == [0, 1, 0], "the first paragraph of a page is dropped")
        check(texts(path)["f1r.1"] == ["aa", "bb"], "text by locus")
    rng = Random(SEED)
    vocab = [f"o{c}" for c in "abcdefgh"] + [f"d{c}" for c in "abcdefgh"]
    paras = [[rng.choice(vocab) for _ in range(30)] for _ in range(120)]
    pages = [np.arange(i, i + 12) for i in range(0, 120, 12)]
    classes = np.tile([0, 1], 60)
    for name in DESIGNS:
        x = residuals(paras, pages, "words")
        check(all(abs(x[ix].sum(0)).max() < 1e-9 for ix in pages), "residuals sum to zero on each page")
        null = centre(draws(rng, classes, pages, name, 2000), pages)
        real = centre(classes[None, :], pages)
        check(p_value(x, pages, real, null)[1] > ALPHA, f"{name}: called without a plant")
        strong = [p if not classes[i] else ["q" + w if rng.random() < .5 else w for w in p]
                  for i, p in enumerate(paras)]
        check(all(p_value(residuals(strong, pages, s), pages, real, null)[1] <= ALPHA for s in SETS),
              f"{name}: strong plant missed")
    print("fixture passed")


if __name__ == "__main__":
    data, out, phase = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    if phase == "fixture":
        fixture()
    else:
        {"gate": gate, "score": score, "report": report}[phase](data, out)
