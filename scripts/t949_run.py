"""T949: of two word forms one glyph apart on a page, which is used first? Plan: results/t949/plan.md.
Usage: t949_run.py REPO DL OUTDIR gate|score
gate never scores the manuscript's own word order. score refuses unless plan.sha256 matches plan.md and gate.json exists."""
import gzip
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HDR = re.compile(r"^<(f[^>.,]*)>\s*(?:<!(.*?)>)?\s*$")
LOC = re.compile(r"^<(f[^>.,]*)\.([^>,]*),([^>]*)>\s*(.*)$")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
BAR, ALPHA, BAND, SECOND = .015, .01, .025, .01
NULL, DRAWS, CHUNK, CAP = 10000, 200, 1000, 4
NAT_MEAN, NAT_CALLS, STRETCHES = .01, 4, 10
DRIFT_POINTS = 1.6
NATURAL = {"Latin": "bible/Latin.xml", "Italian": "bible/Italian.xml", "German": "bible/German.xml",
           "English": "bible/English.xml", "Pliny": "pliny/phi0978.phi001.perseus-lat2.xml"}
CELLS = (("ZL3b", "B"), ("IT2a", "B"), ("ZL3b", "A"))
KEYS, KEY_GLYPH = {}, []


def nrng(label):
    return np.random.default_rng(random.Random(f"949:{label}").getrandbits(64))


def clean(text):
    text = re.sub(r"<!.*?>", "", text).replace("<->", ".")
    text = re.sub(r"<[%$~]>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}']", "", text)
    return [w for w in re.split(r"[.,\s]+", text) if w]


def cells(path, lang):
    """Per page of one language: interior words of P lines that do not open a paragraph."""
    pages, cur = {}, None
    for raw in path.read_text(encoding="latin-1").splitlines():
        if m := HDR.match(raw):
            cur = m[1]
            pages[cur] = (dict(re.findall(r"\$(\w)=(\S+)", m[2] or "")).get("L"), [])
        elif (m := LOC.match(raw)) and m[3][1] == "P" and "<%>" not in m[4]:
            pages[cur][1].extend(clean(m[4])[1:-1])
    return [ws for l, ws in pages.values() if l == lang and len(ws) > 1]


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def key(glyph, held, length, na, nb):
    k = (glyph, held, length, min(na, CAP), min(nb, CAP))
    if k not in KEYS:
        KEYS[k] = len(KEY_GLYPH)
        KEY_GLYPH.append(glyph)
    return KEYS[k]


class Page:
    def __init__(self, words):
        self.glyphs = [GLYPH.findall(w) for w in words]
        toks = [tuple(g) if w.isascii() and w.isalpha() and w.islower() else None for w, g in zip(words, self.glyphs)]
        types = sorted({t for t in toks if t})
        ix = {t: i for i, t in enumerate(types)}
        self.ids = np.array([ix.get(t, len(types)) for t in toks])
        self.n = n = np.bincount(self.ids, minlength=len(types) + 1)[: len(types)]
        bags = [Counter(t) for t in types]
        real, other, by_len = [], [], defaultdict(list)
        for t in types:
            by_len[len(t)].append(t)
            seen = set()
            for i in range(len(t)):
                s = t[:i] + t[i + 1:]
                if s and s in ix and s not in seen:
                    seen.add(s)
                    a, b = ix[t], ix[s]
                    real.append((a, b, key(t[i], bags[a][t[i]], len(t), n[a], n[b])))
        for t in types:
            a = ix[t]
            for s in by_len.get(len(t) - 1, []):
                b = ix[s]
                if lev(t, s) >= 2:
                    other += [(a, b, key(g, c, len(t), n[a], n[b])) for g, c in bags[a].items() if c - bags[b][g] == 1]
        self.real, self.other = (self.by_key(r) for r in (real, other))

    @staticmethod
    def by_key(rows):
        r = np.array(rows, int).reshape(-1, 3)
        return r[np.argsort(r[:, 2], kind="stable")]

    def first(self, ids):
        """ids: (rows, slots) -> first slot of each form."""
        order = np.argsort(ids, axis=1, kind="stable")
        return order[:, np.concatenate([[0], np.cumsum(self.n)[:-1]])]


def statistic(pages, ids_by_page, glyphs=None):
    """X = mean d over matched deletion pairs, V = X minus the same page's matched unrelated pairs.
    With a dict in glyphs, also adds up [units, V numerator] per dropped glyph for the first row."""
    rows = ids_by_page[0].shape[0]
    x, v, n, pairs_all = np.zeros(rows), np.zeros(rows), 0, 0
    for page, ids in zip(pages, ids_by_page):
        pairs_all += len(page.real)
        if not len(page.real) or not len(page.other):
            continue
        for lo in range(0, rows, CHUNK):
            first = page.first(ids[lo:lo + CHUNK])
            out = []
            for pairs in (page.real, page.other):
                a, b, k = pairs.T
                d = (first[:, a] < first[:, b]) - page.n[a] / (page.n[a] + page.n[b])
                keys, start, many = np.unique(k, return_index=True, return_counts=True)
                out.append((np.add.reduceat(d, start, axis=1), keys, many))
            (rs, rk, rn), (os_, ok, on) = out
            both, i, j = np.intersect1d(rk, ok, assume_unique=True, return_indices=True)
            diff = rs[:, i] - os_[:, j] / on[j] * rn[i]
            x[lo:lo + CHUNK] += rs[:, i].sum(axis=1)
            v[lo:lo + CHUNK] += diff.sum(axis=1)
            if lo == 0:
                n += int(rn[i].sum())
                if glyphs is not None:
                    for k, units, num in zip(both, rn[i], diff[0]):
                        tally = glyphs.setdefault(KEY_GLYPH[k], [0, 0.])
                        tally[0] += int(units)
                        tally[1] += float(num)
    return x / n, v / n, n, pairs_all


def shuffled(pages, rng, rows):
    return [rng.permuted(np.tile(p.ids, (rows, 1)), axis=1) for p in pages]


def null_of(pages, label):
    return statistic(pages, shuffled(pages, nrng(label), NULL))[1]


def judge(v, null):
    """Direction called (+1 shorter, -1 longer, 0 none), p, sd and whether the band refutes."""
    p = (1 + int((np.abs(null) >= abs(v) - 1e-12).sum())) / (1 + len(null))
    sd = float(null.std())
    call = int(np.sign(v)) if abs(v) >= BAR and p <= ALPHA else 0
    return call, p, sd, bool(not call and abs(v) + 1.96 * sd < BAND)


def plant(pages, rng, share):
    """Shuffle, then in a share of the deletion pairs swap the two first uses if they stand the wrong way."""
    out = []
    for page, ids in zip(pages, shuffled(pages, rng, 1)):
        row = ids[0]
        for a, b, _ in page.real[rng.permutation(len(page.real))]:
            if rng.random() < abs(share):
                i, j = np.flatnonzero(row == a)[0], np.flatnonzero(row == b)[0]
                if (j < i) == (share > 0):
                    row[i], row[j] = row[j], row[i]
        out.append(row)
    return out


def drift(pages, rng, glyph, beta):
    """Words with more of one glyph sit lower. Returns the order and bottom minus top glyph share in points."""
    out, have, size = [], np.zeros(2), np.zeros(2)
    for page in pages:
        count = np.array([g.count(glyph) for g in page.glyphs], float)
        order = np.argsort(rng.random(len(count)) + beta * count, kind="stable")
        out.append(page.ids[order])
        half = len(count) // 2
        for h, part in enumerate((order[:half], order[half:])):
            have[h] += count[part].sum()
            size[h] += sum(len(page.glyphs[i]) for i in part)
    share = have / size
    return out, float((share[1] - share[0]) * 100)


def calibrate(pages, glyph):
    lo, hi = 0., 1.
    for step in range(12):
        mid, rng = (lo + hi) / 2, nrng(f"calibrate-{glyph}-{step}")
        gap = np.mean([drift(pages, rng, glyph, mid)[1] for _ in range(20)])
        lo, hi = (mid, hi) if gap < DRIFT_POINTS else (lo, mid)
    return lo


def arm(pages, null, draws):
    v = statistic(pages, [np.array(column) for column in zip(*draws)])[1]
    judged = [judge(x, null) for x in v]
    calls = Counter(j[0] for j in judged)
    refuted = sum(j[3] for j in judged)
    return {"draws": len(v), "mean_V": round(float(v.mean()), 5), "shorter": calls[1], "longer": calls[-1],
            "refuted": refuted, "undecided": len(v) - calls[1] - calls[-1] - refuted}


def words_of(path):
    text = path.read_text(encoding="utf-8")
    body = " ".join(a or b for a, b in re.findall(r"<seg[^>]*>(.*?)</seg>|<p>(.*?)</p>", text, re.S))
    return re.findall(r"[a-z]+", re.sub(r"<[^>]+>", " ", body).lower())


def poured(words, layout, start=0):
    pages = []
    for size in layout:
        pages.append(Page(words[start:start + size]))
        start += size
    assert start <= len(words), (start, len(words))
    return pages


def own_order(pages, label):
    """V of a control text as written, judged against its own shuffles."""
    _, v, n, _ = statistic(pages, [p.ids[None, :] for p in pages])
    call, p, sd, refuted = judge(v[0], null_of(pages, label))
    return {"units": n, "V": round(float(v[0]), 5), "p": round(p, 5), "sd": round(sd, 5), "call": call, "refuted": refuted}


def gate(repo, dl):
    words = cells(dl / "ivtff/ZL3b-n.txt", "B")
    pages = [Page(w) for w in words]
    layout = [len(w) for w in words]
    null = null_of(pages, "null-ZL3b-B")
    units = statistic(pages, shuffled(pages, nrng("units"), 1))[2]
    out = {"layout": {"pages": len(pages), "slots": sum(layout), "units": units, "null_sd": round(float(null.std()), 5)}}
    arms = {}
    for name, share in (("plant +.07", .07), ("plant -.07", -.07), ("no plant", 0)):
        rng = nrng(f"gate-{name}")
        arms[name] = arm(pages, null, [plant(pages, rng, share) for _ in range(DRAWS)])
        print(name, arms[name], flush=True)
    for glyph in ("q", "e"):
        name = f"{glyph} {DRIFT_POINTS} points lower"
        beta, rng = calibrate(pages, glyph), nrng(f"gate-drift-{glyph}")
        made = [drift(pages, rng, glyph, beta) for _ in range(DRAWS)]
        arms[name] = arm(pages, null, [m[0] for m in made])
        arms[name].update(b=round(beta, 5), points=round(float(np.mean([m[1] for m in made])), 3))
        print(name, arms[name], flush=True)
    calls = {k: a["shorter"] + a["longer"] for k, a in arms.items()}
    checks = {"plant +.07 shorter >= 170": arms["plant +.07"]["shorter"] >= 170,
              "plant -.07 longer >= 160": arms["plant -.07"]["longer"] >= 160,
              "no plant calls <= 8": calls["no plant"] <= 8,
              "no plant refuted >= 150": arms["no plant"]["refuted"] >= 150,
              "q drift calls <= 20": calls["q 1.6 points lower"] <= 20,
              "e drift calls <= 20": calls["e 1.6 points lower"] <= 20}
    out.update(arms=arms, gate_checks=checks, gate_pass=all(checks.values()))

    natural = {}
    for name, rel in NATURAL.items():
        whole = words_of(dl / rel)
        k = min(STRETCHES, len(whole) // sum(layout))
        rows = [own_order(poured(whole, layout, i * (len(whole) // k)), f"natural-{name}-{i}") for i in range(k)]
        v = np.array([r["V"] for r in rows])
        natural[name] = {"stretches": rows, "mean_V": round(float(v.mean()), 5),
                         "mean_abs_V": round(float(np.abs(v).mean()), 5), "calls": sum(r["call"] != 0 for r in rows)}
        print(name, {k_: natural[name][k_] for k_ in ("mean_V", "mean_abs_V", "calls")}, flush=True)
    total = sum(len(t["stretches"]) for t in natural.values())
    called = sum(t["calls"] for t in natural.values())
    out.update(natural=natural, natural_stretches=total, natural_calls=called,
               natural_pass=total == STRETCHES * len(NATURAL) and called <= NAT_CALLS
               and all(abs(t["mean_V"]) < NAT_MEAN for t in natural.values()))

    timm = {}
    for path in sorted((repo / "results/t795/texts").glob("seed*.txt.gz")):
        timm[path.name] = own_order(poured(gzip.decompress(path.read_bytes()).decode().split(), layout), f"timm-{path.name}")
    out["timm"] = timm
    print("timm calls", sum(r["call"] != 0 for r in timm.values()), "of", len(timm), flush=True)
    return out


def cell(dl, name, lang):
    pages = [Page(w) for w in cells(dl / f"ivtff/{name}-n.txt", lang)]
    by_glyph = {}
    x, v, n, pairs = statistic(pages, [p.ids[None, :] for p in pages], by_glyph)
    call, p, sd, _ = judge(v[0], null_of(pages, f"null-{name}-{lang}"))
    num = v[0] * n
    glyphs = {g: {"units": u, "V": round(s / u, 5), "V_without": round((num - s) / (n - u), 5)}
              for g, (u, s) in sorted(by_glyph.items(), key=lambda kv: (-kv[1][0], kv[0]))}
    return {"pages": len(pages), "slots": int(sum(len(p.ids) for p in pages)), "pairs": pairs, "units": n,
            "X": round(float(x[0]), 5), "placebo": round(float(x[0] - v[0]), 5), "V": round(float(v[0]), 5),
            "sd": round(sd, 5), "p": round(p, 5), "call": call, "by_glyph": glyphs}


def verdict(g, c):
    if not (g["gate_pass"] and g["natural_pass"]):
        return "control-failed"
    main, second = c["ZL3b B"], c["IT2a B"]
    for sign, word in ((1, "supported: comes back shorter"), (-1, "supported: comes back longer")):
        if main["call"] == sign and sign * second["V"] >= SECOND:
            return word
    if all(abs(r["V"]) + 1.96 * r["sd"] < BAND for r in (main, second)):
        return "refuted"
    return "undecided"


def main():
    repo, dl, outdir, step = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    outdir.mkdir(parents=True, exist_ok=True)
    inputs = [dl / "ivtff/ZL3b-n.txt", dl / "ivtff/IT2a-n.txt"] + [dl / rel for rel in NATURAL.values()]
    if step == "gate":
        out = gate(repo, dl)
        out["inputs_sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:12] for p in inputs}
    else:
        plan = repo / "results/t949"
        want = (plan / "plan.sha256").read_text().split()[0]
        assert hashlib.sha256((plan / "plan.md").read_bytes()).hexdigest() == want, "plan.md changed"
        g = json.loads((outdir / "gate.json").read_text())
        c = {f"{name} {lang}": cell(dl, name, lang) for name, lang in CELLS}
        out = {"cells": c, "verdict": verdict(g, c)}
        for label, r in c.items():
            print(label, {k: r[k] for k in ("units", "X", "placebo", "V", "sd", "p")})
        print("verdict:", out["verdict"])
    (outdir / f"{step}.json").write_text(json.dumps(out, indent=1) + "\n")
    if step == "gate":
        print("gate", out["gate_checks"], "natural_pass", out["natural_pass"])


if __name__ == "__main__":
    assert sys.argv[4] in ("gate", "score")
    main()
