"""T988 (#591): do common word types lean early or late inside a paragraph?

Usage: t988_run.py REPO DL OUTDIR selftest|gate|score
"""
import gzip
import hashlib
import itertools
import json
import random
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from t979_run import load  # noqa: E402

READINGS = ("ZL3b", "IT2a")
NATURAL = ("Latin", "Italian", "German", "English")
DRAWS, ALPHA, COPIES, SHARE, MOVE = 10_000, .01, 200, .15, .3
PLANT_MIN, FALSE_MAX, DIO_DRAWS, DIO_MIN, NAT_DRAWS, NAT_MAX, TIMM_MAX = 160, 6, 20, 14, 10, 3, 3


def nrng(label):
    return np.random.default_rng(random.Random(f"988:{label}").getrandbits(64))


def paragraphs(path):
    """(language, lines of words) for each paragraph of 4 or more lines."""
    out = []
    for lang, lines in load(path):
        cur = None
        for line in lines:
            if line.opens:
                cur = []
            if cur is not None:
                cur.append(line.words)
            if line.closes and cur:
                if len(cur) >= 4:
                    out.append((lang, cur))
                cur = None
    return out


def interior(paras, skip=1):
    """Lines skip to n-2 (from 0), each without its first and last word."""
    out = []
    for lang, lines in paras:
        kept = [line[1:-1] for line in lines[skip:-1]]
        if len(kept) >= 2:
            out.append((lang, kept))
    return out


def shuffled(paras, rng):
    return [(lang, [lines[i] for i in rng.permutation(len(lines))]) for lang, lines in paras]


def units_of(paras):
    tokens, spread = Counter(), Counter()
    for lang, lines in paras:
        here = Counter((lang, w) for line in lines for w in line)
        tokens.update(here)
        spread.update(here.keys())
    names = sorted(u for u in tokens if tokens[u] >= 10 and spread[u] >= 5)
    return {u: j for j, u in enumerate(names)}, tokens


def matrix(paras):
    """Paragraph by unit: the sum of the unit's line positions in the paragraph."""
    units, tokens = units_of(paras)
    S = np.zeros((len(paras), len(units)))
    for i, (lang, lines) in enumerate(paras):
        n = len(lines)
        for k, line in enumerate(lines):
            for w in line:
                if (j := units.get((lang, w))) is not None:
                    S[i, j] += k / (n - 1) - .5
    return S, units, tokens


def zsquared(S):
    V = (S ** 2).sum(0)
    keep = V > 1e-12
    return S[:, keep], V[keep], S[:, keep].sum(0) ** 2 / V[keep], keep


def measure(paras, label, draws=DRAWS):
    S, units, tokens = matrix(paras)
    S, V, z2, _ = zsquared(S)
    R = float(z2.mean())
    eps = nrng(f"{label}:flips").choice((-1.0, 1.0), size=(draws, len(paras)))
    null = ((eps @ S) ** 2 / V).mean(1)
    return {"R": R, "p": float((1 + (null >= R - 1e-9).sum()) / (draws + 1)), "units": int(len(V)),
            "null_sd": float(null.std())}


def margins(paras):
    units, tokens = units_of(paras)
    return {"paragraphs": len(paras), "lines": sum(len(ls) for _, ls in paras),
            "words": sum(len(l) for _, ls in paras for l in ls), "units": len(units),
            "unit_tokens": sum(tokens[u] for u in units)}


def plant(paras, rng):
    """Move tokens of a share of the units later, trading places with words of other types."""
    names = list(units_of(paras)[0])
    chosen = {names[i] for i in rng.choice(len(names), int(round(SHARE * len(names))), replace=False)}
    out = []
    for lang, lines in paras:
        lines = [list(l) for l in lines]
        hits = [(k, t) for k, l in enumerate(lines) for t, w in enumerate(l) if (lang, w) in chosen]
        for k, t in hits:
            if rng.random() >= MOVE:
                continue
            later = [(a, b) for a in range(k + 1, len(lines)) for b, w in enumerate(lines[a])
                     if (lang, w) not in chosen]
            if later:
                a, b = later[rng.integers(len(later))]
                lines[k][t], lines[a][b] = lines[a][b], lines[k][t]
        out.append((lang, lines))
    return out


def chapters(path):
    out = []
    for div in ET.parse(path).iter():
        if not (div.tag.endswith("div") and div.get("subtype") == "chapter"
                and div.get("n") not in ("preface", "praef")):
            continue
        for e in div.iter():
            if e.tag.split("}")[-1] in ("note", "bibl", "head"):
                e.text = ""
                for child in list(e):
                    e.remove(child)
        out.append(re.findall(r"[^\W\d_]+", " ".join(div.itertext()).lower()))
    return out


def entries(chaps, lengths, target, rng):
    """Chapters as paragraphs, in random order, until the kept words reach the target."""
    out, got = [], 0
    for i in rng.permutation(len(chaps)):
        words, lines, at = chaps[i], [], 0
        while at < len(words):
            n = int(rng.choice(lengths))
            lines.append(words[at:at + n])
            at += n
        if len(lines) < 4:
            continue
        kept = interior([("x", lines)])
        out += kept
        got += sum(map(len, kept[0][1])) if kept else 0
        if got >= target:
            return out
    raise AssertionError("chapters ran out")


def poured(words, shapes, start=0):
    """Running words in the paragraph shapes, up to the last paragraph they fill."""
    out, at = [], start
    for lang, lines in shapes:
        if at + sum(map(len, lines)) > len(words):
            break
        new = []
        for line in lines:
            new.append(words[at:at + len(line)])
            at += len(line)
        out.append((lang, new))
    return out


def bible(path):
    text = path.read_text("utf-8")
    return [w for s in re.findall(r"<seg[^>]*>(.*?)</seg>", text, re.S)
            for w in re.findall(r"[^\W\d_]+", s.lower())]


def calls(results):
    return sum(r["p"] <= ALPHA for r in results)


def gate_reading(job):
    repo, dl, name = job
    paras = paragraphs(dl / f"ivtff/{name}-n.txt")
    base = shuffled(interior(paras), nrng(f"{name}:base"))
    out = {"margins": margins(base)}

    arms = {}
    for arm in ("plant", "noplant"):
        arms[arm] = []
        for i in range(COPIES):
            label = f"{name}:{arm}:{i}"
            rng = nrng(label)
            copy = shuffled(base, rng)
            arms[arm].append(measure(plant(copy, rng) if arm == "plant" else copy, label))

    chaps = chapters(dl / "dioscorides/dioscorides.xml")
    lengths = np.array([len(l) for _, lines in paras for l in lines[1:-1]])
    dio = []
    for i in range(DIO_DRAWS):
        label = f"{name}:dioscorides:{i}"
        text = entries(chaps, lengths, out["margins"]["words"], nrng(label))
        dio.append(measure(text, label) | margins(text))

    shape_words = sum(len(l) for _, lines in paras for l in lines)
    natural = {}
    for lang in NATURAL:
        words = bible(dl / f"bible/{lang}.xml")
        natural[lang] = []
        for i in range(NAT_DRAWS):
            label = f"{name}:{lang}:{i}"
            start = int(nrng(label).integers(len(words) - shape_words))
            natural[lang].append(measure(interior(poured(words, paras, start)), label) | {"start": start})

    timm = {}
    for f in sorted((repo / "results/t795/texts").glob("seed*.txt.gz")):
        seed = f.name.split(".")[0]
        text = interior(poured(gzip.open(f, "rt").read().split(), paras))
        timm[seed] = measure(text, f"{name}:timm:{seed}") | {"paragraphs": len(text)}

    plant_R = [r["R"] for r in arms["plant"]]
    all_natural = [r for rs in natural.values() for r in rs]
    out.update(
        arms={a: {"supported": calls(rs), "mean_R": float(np.mean([r["R"] for r in rs])),
                  "R": [r["R"] for r in rs], "p": [r["p"] for r in rs]} for a, rs in arms.items()},
        planted_q05=float(np.quantile(plant_R, .05)),
        dioscorides={"supported": calls(dio), "draws": dio},
        natural={"supported": calls(all_natural), "texts": natural},
        timm={"supported": calls(timm.values()), "texts": timm})
    out["checks"] = {
        "plant": out["arms"]["plant"]["supported"] >= PLANT_MIN,
        "noplant": out["arms"]["noplant"]["supported"] <= FALSE_MAX,
        "dioscorides": out["dioscorides"]["supported"] >= DIO_MIN,
        "natural": out["natural"]["supported"] <= NAT_MAX}
    return name, out


def gate(repo, dl):
    with ProcessPoolExecutor(2) as pool:
        readings = dict(pool.map(gate_reading, [(repo, dl, name) for name in READINGS]))
    return {"readings": readings,
            "passed": all(all(r["checks"].values()) for r in readings.values())}


def verdict(r, q05):
    if r["p"] <= ALPHA:
        return "supported"
    return "refuted" if r["R"] < q05 else "undecided"


def score(dl, gate_result):
    if not gate_result["passed"]:
        return {"verdict": "control-failed"}
    out = {"readings": {}}
    for name in READINGS:
        paras = paragraphs(dl / f"ivtff/{name}-n.txt")
        text = interior(paras)
        r = measure(text, f"{name}:score") | margins(text)
        r["planted_q05"] = gate_result["readings"][name]["planted_q05"]
        r["verdict"] = verdict(r, r["planted_q05"])
        if r["verdict"] == "supported":
            later = interior(paras, skip=2)
            r["lines_3_on"] = measure(later, f"{name}:lines3") | margins(later)
            S, units, _ = matrix(text)
            _, V, z2, keep = zsquared(S)
            names = [u for u, k in zip(units, keep) if k]
            order = np.argsort(-z2)[:10]
            r["largest"] = [[*names[j], round(float(S[:, keep][:, j].sum() / V[j] ** .5), 2)] for j in order]
        out["readings"][name] = r
    found = {r["verdict"] for r in out["readings"].values()}
    out["verdict"] = found.pop() if len(found) == 1 else "undecided"
    return out


def selftest(dl):
    rng = nrng("selftest")
    tiny = [("A", [[str(rng.integers(3)) for _ in range(6)] for _ in range(4)]) for _ in range(7)]
    S, units, _ = matrix(tiny)
    S, V, z2, _ = zsquared(S)
    assert len(V) == 3
    every = [((np.array(e) @ S) ** 2 / V).mean() for e in itertools.product((-1, 1), repeat=len(tiny))]
    assert abs(np.mean(every) - 1) < 1e-9
    exact = np.mean([x >= z2.mean() - 1e-9 for x in every])
    assert abs(measure(tiny, "selftest")["p"] - exact) < .02
    back = [(lang, lines[::-1]) for lang, lines in tiny]
    assert abs(measure(back, "selftest")["R"] - z2.mean()) < 1e-9

    out = {}
    want = {"ZL3b": (491, 16751, 284, 10696), "IT2a": (492, 16142, 285, 10178)}
    for name in READINGS:
        base = shuffled(interior(paragraphs(dl / f"ivtff/{name}-n.txt")), nrng(f"{name}:selftest"))
        m = margins(base)
        assert (m["paragraphs"], m["words"], m["units"], m["unit_tokens"]) == want[name], m
        new = plant(base, nrng(f"{name}:selftest:plant"))
        assert margins(new) == m
        for (_, a), (_, b) in zip(base, new):
            assert [len(l) for l in a] == [len(l) for l in b]
            assert Counter(w for l in a for w in l) == Counter(w for l in b for w in l)
        moved = matrix(new)[0].sum(0) - matrix(base)[0].sum(0)
        assert (moved > 1e-9).sum() > 30
        out[name] = m
    return out


def main():
    repo, dl, outdir, step = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    plan = repo / "results/t988"
    want = (plan / "plan.sha256").read_text().split()[0]
    assert hashlib.sha256((plan / "plan.md").read_bytes()).hexdigest() == want, "plan.md changed"
    if step == "selftest":
        print(json.dumps(selftest(dl), indent=1))
        return
    if step == "gate":
        out = gate(repo, dl)
    else:
        out = score(dl, json.loads((outdir / "gate.json").read_text()))
    inputs = [dl / f"ivtff/{n}-n.txt" for n in READINGS]
    if step == "gate":
        inputs += [dl / "dioscorides/dioscorides.xml", *(dl / f"bible/{n}.xml" for n in NATURAL)]
    out["inputs_sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:12] for p in inputs}
    (outdir / f"{step}.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    if step == "gate":
        for name, r in out["readings"].items():
            print(name, r["margins"])
            print(f"  plant {r['arms']['plant']['supported']}/{COPIES}, no plant "
                  f"{r['arms']['noplant']['supported']}/{COPIES}, planted q05 {r['planted_q05']:.3f}")
            print(f"  Dioscorides {r['dioscorides']['supported']}/{DIO_DRAWS}, running Bible "
                  f"{r['natural']['supported']}/{NAT_DRAWS * len(NATURAL)}, Timm {r['timm']['supported']}/20")
            print(" ", r["checks"])
        print("passed", out["passed"])
    else:
        print(out["verdict"])
        for name, r in out.get("readings", {}).items():
            print(name, f"R {r['R']:.4f} p {r['p']:.4f} units {r['units']} planted q05 {r['planted_q05']:.3f}",
                  r["verdict"])


if __name__ == "__main__":
    assert sys.argv[4] in ("selftest", "gate", "score")
    main()
