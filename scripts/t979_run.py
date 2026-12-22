"""T979: are one-off words thinner at the top of a page? Plan: results/t979/plan.md.
Usage: t979_run.py REPO DL OUTDIR selftest|gate|score
gate never sums the manuscript's own top-half count. score refuses unless plan.sha256 matches plan.md
and gate.json exists."""
import gzip
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict, namedtuple
from itertools import combinations, product
from pathlib import Path

import numpy as np

HDR = re.compile(r"^<(f[^>.,]*)>\s*(?:<!(.*?)>)?\s*$")
LOC = re.compile(r"^<(f[^>.,]*)\.([^>,]*),([^>]*)>\s*(.*)$")
READINGS = ("ZL3b", "IT2a")
LOW, ALPHA, FLOOR, RICH = .95, .01, .93, 1.05
COPIES, SWAP, PLANT_MIN, FALSE_MAX, REFUTE_MIN = 200, .10, 160, 5, 140
STRETCHES, FAR, NAT_CALLS, NAT_MEAN = 10, .05, 2, .025
PAGE_LINES, TIMM_MIN = 29, 14
NATURAL = {"Latin": "bible/Latin.xml", "Italian": "bible/Italian.xml", "German": "bible/German.xml",
           "English": "bible/English.xml", "Pliny": "pliny/phi0978.phi001.perseus-lat2.xml"}

Line = namedtuple("Line", "words opens closes gap")


def nrng(label):
    return np.random.default_rng(random.Random(f"979:{label}").getrandbits(64))


def clean(text):
    text = re.sub(r"<!.*?>", "", text).replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}']", "", text)
    return [w for w in re.split(r"[.,\s]+", text) if w]


def load(path):
    """Pages in file order as (language, lines), P loci only."""
    pages, cur = {}, None
    for raw in path.read_text(encoding="latin-1").splitlines():
        if m := HDR.match(raw):
            cur = m[1]
            pages[cur] = (dict(re.findall(r"\$(\w)=(\S+)", m[2] or "")).get("L"), [])
        elif (m := LOC.match(raw)) and m[3][1] == "P":
            if words := clean(m[4]):
                pages[cur][1].append(Line(words, "<%>" in m[4], "<$>" in m[4], "<->" in m[4] or "<~>" in m[4]))
    return [(lang, lines) for lang, lines in pages.values() if lang in ("A", "B") and lines]


def type_counts(pages):
    return Counter(w for lines in pages for line in lines for w in line.words)


def value(words, counts):
    return sum(counts[w] == 1 and "?" not in w for w in words)


def strata(pages, parts=2, drop=None):
    """(top lines, bottom lines) for each page and word count."""
    out = []
    for lines in pages:
        kept = [l for l in lines if not l.opens and not (drop and getattr(l, drop))]
        h = len(kept) // parts
        if not h:
            continue
        by = defaultdict(lambda: ([], []))
        for side, chosen in enumerate((kept[:h], kept[-h:])):
            for l in chosen:
                by[len(l.words)][side].append(l.words)
        out += [by[k] for k in sorted(by)]
    return out


def counting(st, counts):
    """The strata that count, with their top and bottom values."""
    for top, bot in st:
        if top and bot:
            t, b = [value(w, counts) for w in top], [value(w, counts) for w in bot]
            if len(set(t + b)) > 1:
                yield top, bot, t, b


def dist(vals, m):
    """Exact distribution of the sum of m of the values, all choices equally likely."""
    total = sum(vals)
    dp = np.zeros((m + 1, total + 1))
    dp[0, 0] = 1
    for i, v in enumerate(vals, 1):
        for j in range(min(i, m), 0, -1):
            dp[j, v:] += dp[j - 1, :total + 1 - v]
    return dp[m] / dp[m].sum()


def margins(st, counts):
    """Everything about the null that does not say which lines are on top. Returns the distribution too."""
    d, mean, var, n_strata, n_lines, top_words = np.ones(1), 0., 0., 0, 0, 0
    for top, bot, t, b in counting(st, counts):
        vals, m = sorted(t + b), len(t)
        n = len(vals)
        d = np.convolve(d, dist(vals, m))
        mean += m * sum(vals) / n
        var += m * (n - m) / (n - 1) * float(np.var(vals))
        n_strata += 1
        n_lines += n
        top_words += sum(map(len, top))
    x = np.arange(len(d))
    assert abs((x * d).sum() - mean) < 1e-6 and abs(((x - mean) ** 2 * d).sum() - var) < 1e-5
    return {"strata": n_strata, "lines": n_lines, "top_words": top_words, "E": mean, "sd": var ** .5}, d


def measure(st, counts):
    out, d = margins(st, counts)
    top = sum(sum(t) for _, _, t, _ in counting(st, counts))
    ratio = top / out["E"]
    out.update(T=top, R=ratio, p=float(min(1, 2 * min(d[:top + 1].sum(), d[top:].sum()))),
               low=ratio - 1.96 * out["sd"] / out["E"])
    return out


def supported(r):
    return r["R"] <= LOW and r["p"] < ALPHA


def refuted(r):
    return r["low"] > FLOOR


def rounded(r):
    return {k: round(v, 5) if isinstance(v, float) else v for k, v in r.items()}


def shuffled(st, rng):
    out = []
    for top, bot in st:
        lines = top + bot
        lines = [list(lines[i]) for i in rng.permutation(len(lines))]
        out.append((lines[:len(top)], lines[len(top):]))
    return out


def plant(st, counts, rng):
    """In a shuffled copy, trade places between a share of the top one-offs and common words below."""
    donors, total = [], 0
    for top, bot, t, _ in counting(st, counts):
        total += sum(t)
        donors += [(line, i, bot) for line in top for i, w in enumerate(line) if value([w], counts)]
    need, done = round(SWAP * total), 0
    for k in rng.permutation(len(donors)):
        if done == need:
            break
        line, i, bot = donors[k]
        common = [(other, j) for other in bot for j, w in enumerate(other) if counts[w] >= 2 and "?" not in w]
        if common:
            other, j = common[rng.integers(len(common))]
            line[i], other[j] = other[j], line[i]
            done += 1
    assert done == need, (done, need)
    return need


def arm(st, counts, label, planted):
    rows = []
    for i in range(COPIES):
        rng = nrng(f"{label}-{i}")
        copy = shuffled(st, rng)
        if planted:
            plant(copy, counts, rng)
        rows.append(measure(copy, counts))
    return {"supported": sum(map(supported, rows)), "refuted": sum(map(refuted, rows)),
            "mean_R": round(float(np.mean([r["R"] for r in rows])), 5),
            "R_range": [round(min(r["R"] for r in rows), 5), round(max(r["R"] for r in rows), 5)]}


def cell(dl, name):
    pages = load(dl / f"ivtff/{name}-n.txt")
    return pages, type_counts([lines for _, lines in pages])


def words_of(path):
    text = path.read_text(encoding="utf-8")
    body = " ".join(a or b for a, b in re.findall(r"<seg[^>]*>(.*?)</seg>|<p>(.*?)</p>", text, re.S))
    return re.findall(r"[^\W\d_]+", re.sub(r"<[^>]+>", " ", body).lower())


def judged_text(pages):
    """A control text as written."""
    return rounded(measure(strata(pages), type_counts(pages)))


def natural_control(dl):
    layout = [lines for _, lines in load(dl / "ivtff/ZL3b-n.txt")]
    size = sum(len(l.words) for lines in layout for l in lines)
    out = {}
    for name, rel in NATURAL.items():
        words = words_of(dl / rel)
        step = (len(words) - size) // STRETCHES
        assert step > 0, (name, len(words), size)
        rows = []
        for i in range(STRETCHES):
            at = i * step
            pages = []
            for lines in layout:
                page = []
                for l in lines:
                    page.append(l._replace(words=words[at:at + len(l.words)]))
                    at += len(l.words)
                pages.append(page)
            rows.append(judged_text(pages))
        out[name] = {"stretches": rows, "mean_R": round(float(np.mean([r["R"] for r in rows])), 5),
                     "calls": sum(r["p"] < ALPHA and abs(r["R"] - 1) >= FAR for r in rows),
                     "p_below_01": sum(r["p"] < ALPHA for r in rows)}
        print(name, {k: out[name][k] for k in ("mean_R", "calls", "p_below_01")}, flush=True)
    calls = sum(t["calls"] for t in out.values())
    passed = calls <= NAT_CALLS and all(abs(t["mean_R"] - 1) < NAT_MEAN for t in out.values())
    return {"texts": out, "calls": calls, "pass": passed}


def timm_control(repo):
    out = {}
    for path in sorted((repo / "results/t795/texts").glob("seed*.txt.gz")):
        lines = [l.split() for l in gzip.decompress(path.read_bytes()).decode().splitlines()]
        pages = [[Line(w, i == 0, False, False) for i, w in enumerate(lines[a:a + PAGE_LINES]) if w]
                 for a in range(0, len(lines), PAGE_LINES)]
        out[path.name] = judged_text(pages)
    n = sum(map(supported, out.values()))
    median = round(float(np.median([r["R"] for r in out.values()])), 5)
    print("timm supported", n, "of", len(out), "median R", median, flush=True)
    return {"texts": out, "supported": n, "median_R": median, "pass": len(out) == 20 and n >= TIMM_MIN}


def gate(repo, dl):
    out = {"readings": {}}
    for name in READINGS:
        pages, counts = cell(dl, name)
        st = strata([lines for _, lines in pages])
        arms = {"plant": arm(st, counts, f"gate-{name}-plant", True),
                "no plant": arm(st, counts, f"gate-{name}-none", False)}
        checks = {f"plant supported >= {PLANT_MIN}": arms["plant"]["supported"] >= PLANT_MIN,
                  f"no plant supported <= {FALSE_MAX}": arms["no plant"]["supported"] <= FALSE_MAX,
                  f"no plant refuted >= {REFUTE_MIN}": arms["no plant"]["refuted"] >= REFUTE_MIN}
        out["readings"][name] = {"pages": len(pages), "margins": rounded(margins(st, counts)[0]),
                                 "arms": arms, "checks": checks}
        print(name, out["readings"][name], flush=True)
    out["natural"] = natural_control(dl)
    out["timm"] = timm_control(repo)
    out["pass"] = (out["natural"]["pass"] and out["timm"]["pass"]
                   and all(all(r["checks"].values()) for r in out["readings"].values()))
    print("gate and controls pass", out["pass"])
    return out


def score(dl, gate_result):
    cells, beside = {}, {}
    for name in READINGS:
        pages, counts = cell(dl, name)
        every = [lines for _, lines in pages]
        cells[name] = rounded(measure(strata(every), counts))
        rows = {f"{lang} pages": strata([lines for l, lines in pages if l == lang]) for lang in ("A", "B")}
        rows.update({"paragraph last lines dropped": strata(every, drop="closes"),
                     "drawing-gap lines dropped": strata(every, drop="gap"),
                     "page thirds": strata(every, parts=3)})
        beside[name] = {k: rounded(measure(st, counts)) for k, st in rows.items()}
    if not gate_result["pass"]:
        verdict = "control-failed"
    elif all(map(supported, cells.values())):
        verdict = "supported"
    elif all(map(refuted, cells.values())):
        verdict = "refuted"
    else:
        verdict = "undecided"
    rich = [n for n, r in cells.items() if r["R"] >= RICH and r["p"] < ALPHA]
    for name in READINGS:
        print(name, cells[name])
        for k, r in beside[name].items():
            print(" ", k, {f: r[f] for f in ("strata", "T", "E", "R", "p")})
    print("verdict:", verdict, "| top richer:", rich or "no")
    return {"cells": cells, "beside": beside, "top_richer": rich, "verdict": verdict}


def selftest(dl):
    rng = random.Random(979)
    for _ in range(200):
        groups = [[rng.randint(0, 3) for _ in range(rng.randint(2, 6))] for _ in range(3)]
        groups = [(g, rng.randint(1, len(g) - 1)) for g in groups]
        every = [sum(map(sum, pick)) for pick in product(*[list(combinations(g, m)) for g, m in groups])]
        want = np.bincount(every) / len(every)
        got = np.ones(1)
        for g, m in groups:
            got = np.convolve(got, dist(g, m))
        assert np.allclose(got[:len(want)], want) and np.allclose(got[len(want):], 0)
    for name in READINGS:
        pages, counts = cell(dl, name)
        st = strata([lines for _, lines in pages])
        r = nrng(f"selftest-{name}")
        copy = shuffled(st, r)
        before, m0 = type_counts_of(copy), margins(copy, counts)[0]
        t0 = measure(copy, counts)["T"]
        need = plant(copy, counts, r)
        after, m1 = type_counts_of(copy), margins(copy, counts)[0]
        assert before == after, "type counts moved"
        assert [list(map(len, a + b)) for a, b in copy] == [list(map(len, a + b)) for a, b in shuffled(st, nrng(f"selftest-{name}"))]
        t1 = measure(copy, counts)["T"]
        gone = m0["E"] - m1["E"]
        print(name, "plant moved", need, "T", t0, "->", t1, "E", round(m0["E"], 2), "->", round(m1["E"], 2))
        assert abs(gone - round(gone)) < 1e-6 and t1 == t0 - need - round(gone)
    print("selftest ok")


def type_counts_of(st):
    return Counter(w for top, bot in st for line in top + bot for w in line)


def main():
    repo, dl, outdir, step = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    if step == "selftest":
        return selftest(dl)
    outdir.mkdir(parents=True, exist_ok=True)
    inputs = [dl / f"ivtff/{n}-n.txt" for n in READINGS] + [dl / rel for rel in NATURAL.values()]
    if step == "gate":
        out = gate(repo, dl)
        out["inputs_sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:12] for p in inputs}
    else:
        plan = repo / "results/t979"
        want = (plan / "plan.sha256").read_text().split()[0]
        assert hashlib.sha256((plan / "plan.md").read_bytes()).hexdigest() == want, "plan.md changed"
        out = score(dl, json.loads((outdir / "gate.json").read_text()))
    (outdir / f"{step}.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    assert sys.argv[4] in ("selftest", "gate", "score")
    main()
