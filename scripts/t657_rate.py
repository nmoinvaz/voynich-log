"""T657: Parisel's end-to-start rate from the text and from the junction table alone. Plan: results/t657/plan.md.
Usage: t657_rate.py REPO BIBLES WORK DL OUTDIR PART   (PART: controls | diagnose | counts | step1)"""
import json, random, re, sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t130_133  # noqa: E402

# Grapheme list, folio map, manuscript(), runs(), pieces(), head(), clean() and the rate step of
# measure() are copied from scripts/t458_signatures.py (branch agent/t458-gibberish-self-citation, 0550058).
BRIDGE = ["o", "a"]
GRAPHEMES = BRIDGE + "q d s t k p f c ch sh ck cth cph ok ot ol or k2 t2 p2 f2 d2 s2 ch2 sh2 ckh cth2 cfh".split() + (
    "dy dl dm ds dar dal iin in ir iir iiir al am an ar ain aiin ey ed es edy eey eedy ly ry ny my ldy").split()
ORDER = sorted(set(GRAPHEMES), key=lambda g: (-len(g), g))
TOKEN = re.compile("|".join(map(re.escape, ORDER)) + "|.")
B_LEAVES = {26, 31, 33, 34, 39, 40, 41, 43, 46, 48, 50, 55, 66, 94, 95} | set(range(75, 85)) | set(range(103, 109)) | set(range(111, 117))
B_ONE_SIDE = {"57r", "85r", "86v"}
A_LEAVES = set(range(1, 12)) | set(range(13, 26)) | {27, 28, 29, 30, 32, 35, 36, 37, 38, 42, 44, 45, 47, 49, 51, 52, 53, 54, 56, 58} | {
    87, 88, 89, 90, 93, 96, 99, 100, 101, 102}
WORDS = {"A": 9892, "B": 19640}
PUBLISHED = {"A": 71.0, "B": 64.3}
SEEDS, PLANT = (657, 658, 659), (.2, .5)


def manuscript(path):
    page, by = None, {}
    for raw in open(path, encoding="utf-8"):
        raw = raw.rstrip("\n")
        h = re.match(r"^<(f\d+[rv]\d?)[\.\w]*>", raw)
        if h: page = re.sub(r"(\d+[rv])\d*$", r"\1", h[1]); continue
        if raw.startswith("#") or not raw.strip(): continue
        m = re.match(r"^<([^>]+)>\s+(.*)", raw)
        if m:
            body = m[2].replace("<->", ".")
            if t := re.match(r"(f\d+[rv])", m[1]): page = t[1]
        elif page: body = raw
        else: continue
        words = [re.sub(r"[{}$!?*%=,]", "", x.strip()) for x in re.split(r"[.\s]+", body)]
        words = [w for w in words if len(w) > 1 and w.isalpha()]
        if words: by.setdefault(page, []).append(words)
    out = {"A": [], "B": []}
    for page in sorted(by):
        n = int(page[1:-1]); L = "A" if n in A_LEAVES else "B" if n in B_LEAVES or page[1:] in B_ONE_SIDE else None
        if L: out[L] += [s for s in by[page] if len(s) >= 2]
    return out


def pieces(sents, k=10):
    n = len(sents) // k
    return [sents[i * n:len(sents) if i == k - 1 else (i + 1) * n] for i in range(k)]


def runs(sents, n):
    out, cur, c = [], [], 0
    for s in sents:
        cur.append(s); c += len(s)
        if c >= n: out.append(cur); cur, c = [], 0
    return out


def head(sents, n):
    out, c = [], 0
    for s in sents:
        if c >= n: break
        out.append(s); c += len(s)
    return out


def clean(lines): return [s for l in lines if len(s := [w for w in l if len(w) > 1 and w.isalpha()]) >= 2]


def eva(w): t = TOKEN.findall(w); return t[0], t[-1]
def letters(w): return w[0], w[-1]
def classes(first, last): return {g: "s" if first[g] > 2 * last[g] else "e" if last[g] > 2 * first[g] else "" for g in set(first) | set(last)}


def text_rate(E):
    """E: lines of (first unit, last unit). Parisel's rate: classes from every word in the sample."""
    kind = classes(Counter(a for s in E for a, _ in s), Counter(b for s in E for _, b in s))
    bounds = [(a[1], b[0]) for s in E for a, b in zip(s, s[1:])]
    return 100 * sum(kind[a] == "e" and kind[b] == "s" for a, b in bounds) / len(bounds)


def junction(E): return Counter((a[1], b[0]) for s in E for a, b in zip(s, s[1:]))


def table_rate(J):
    """Rate from the junction table alone: classes from its row (last unit) and column (first unit) sums."""
    row, col = Counter(), Counter()
    for (a, b), k in J.items(): row[a] += k; col[b] += k
    kind, n = classes(col, row), sum(J.values())
    pe = sum(v for g, v in row.items() if kind[g] == "e") / n
    ps = sum(v for g, v in col.items() if kind[g] == "s") / n
    return dict(rate=100 * sum(k for (a, b), k in J.items() if kind[a] == "e" and kind[b] == "s") / n,
                indep=100 * pe * ps, after_end=pe, before_start=ps)


def score(sents, tok):
    E = [[tok(w) for w in s] for s in sents]
    return dict(text=text_rate(E), **table_rate(junction(E)), words=sum(map(len, sents)))


def sizes(sents, tok, native_words=None):
    """One piece, native (10 pieces) and 1,000-word runs; native and runs on the first native_words words if given."""
    base = head(sents, native_words) if native_words else sents
    out = {"one piece": score(sents, tok)}
    for name, parts in (("native", pieces(base)), ("1000", runs(base, 1000))):
        ms = [score(p, tok) for p in parts]
        gaps = [abs(m["text"] - m["rate"]) for m in ms]
        out[name] = {k: float(np.mean([m[k] for m in ms])) for k in ("text", "rate", "indep", "after_end", "before_start")}
        out[name].update(samples=len(ms), max_gap=max(gaps), within=sum(g <= 1 for g in gaps), sample_text=[m["text"] for m in ms])
    return out


def bibles(path):
    langs = {}
    for name in ("Latin", "Italian", "German"):
        verses = ["".join(s.itertext()) for s in ET.parse(path / f"{name}.xml").iter("seg")]
        langs[name] = head(clean([re.findall(r"[^\W\d_]+", v.lower()) for v in verses]), 21000)
    return langs


def plant(sents, p, seed):
    """Each word after a line's first gets its first letter replaced by the previous word's last letter with chance p."""
    rnd, out = random.Random(seed), []
    for s in sents:
        t = [s[0]]
        for w in s[1:]: t.append(t[-1][-1] + w[1:] if rnd.random() < p else w)
        out.append(t)
    return out


def zl():
    out = {"A": [], "B": []}
    for lang, _, words, _, _ in t130_133.zl_lines(Path(sys.argv[1])):
        s = [w for w in ("".join(g) for g in words) if len(w) > 1 and w.isalpha()]
        if lang in out and len(s) >= 2: out[lang].append(s)
    return out


def controls(out, dl, langs):
    T = json.loads((out / "t458_stored.json").read_text()); V = manuscript(dl / "t458_currier_signatures/repo/RF1b-e.txt"); rows, ok = [], True

    def check(label, mine, stored, tol=1e-9):
        nonlocal ok
        good = abs(mine - stored) <= tol; ok &= good; rows.append(dict(check=label, mine=mine, stored=stored, passed=good))

    for L in "AB":
        v = V[L]; n = sum(map(len, v)); check(f"RF1b-e {L} words", n, WORDS[L], 0)
        native = float(np.mean([text_rate([[eva(w) for w in s] for s in p]) for p in pieces(v)]))
        check(f"RF1b-e {L} native", native, T["refs"][L]["native"]); check(f"RF1b-e {L} native vs Parisel", native, PUBLISHED[L], .1)
        check(f"RF1b-e {L} 1000", float(np.mean([text_rate([[eva(w) for w in s] for s in r]) for r in runs(v, 1000)])), T["refs"][L]["1000"])
        check(f"RF1b-e {L} one piece", text_rate([[eva(w) for w in s] for s in v]), T["one_piece"][f"Voynich {L}"])
        rnd = random.Random(458); sh = [rnd.sample(s, len(s)) for s in v]
        for sz in ("native", "1000"):
            parts = pieces(sh) if sz == "native" else runs(sh, 1000)
            check(f"RF1b-e {L} shuffled in lines {sz}", float(np.mean([text_rate([[eva(w) for w in s] for s in p]) for p in parts])), T["shuffled"][L][sz])
    for name, s in langs.items():
        check(f"{name} one piece", text_rate([[letters(w) for w in x] for x in s]), T["one_piece"][name])
        for L in "AB":
            base = head(s, WORDS[L])
            for sz, parts in (("native", pieces(base)), ("1000", runs(base, 1000))):
                check(f"{name} {L}-length {sz}", float(np.mean([text_rate([[letters(w) for w in x] for x in p]) for p in parts])), T["languages"][f"{name}|{L}"][sz])
    C1 = dict(passed=ok, rows=rows)

    lat, plants, ok2 = langs["Latin"], [], True
    base = {"one piece": score(lat, letters), "1000": sizes(lat, letters)["1000"]}
    for p in PLANT:
        for seed in SEEDS:
            s = sizes(plant(lat, p, seed), letters)
            for sz in ("one piece", "1000"):
                m, bound = s[sz], (1 - p) * base[sz]["text"] + 1
                fall, agree = m["text"] <= bound, abs(m["text"] - m["rate"]) <= 1
                ok2 &= fall and agree
                plants.append(dict(p=p, seed=seed, size=sz, base=base[sz]["text"], text=m["text"], table=m["rate"], bound=bound, fall=fall, agree=agree))
    C2 = dict(passed=ok2, rows=plants)
    R = dict(C1=C1, C2=C2); (out / "controls.json").write_text(json.dumps(R, indent=1, default=bool) + "\n")
    print("C1", "PASS" if C1["passed"] else "FAIL"); [print(" ", r) for r in rows if not r["passed"]]
    print("C2", "PASS" if C2["passed"] else "FAIL"); [print(" ", r) for r in plants]
    return R


def flips(E):
    """Units whose class differs between the text's counts and the junction table's margins."""
    first, last, row, col = Counter(a for s in E for a, _ in s), Counter(b for s in E for _, b in s), Counter(), Counter()
    for (a, b), k in junction(E).items(): row[a] += k; col[b] += k
    kt, kj = classes(first, last), classes(col, row)
    return {g: dict(text=kt[g] or "ambiguous", table=kj.get(g, "") or "ambiguous", starts=first[g], ends=last[g], table_starts=col[g], table_ends=row[g])
            for g in sorted(kt) if kt[g] != kj.get(g, "")}


def diagnose(out, langs):
    """Cause of C2's failed agreement: which letters change class in the planted Latin."""
    lat, R = langs["Latin"], {}
    for p, seed in ((0, None), *((.2, s) for s in SEEDS)):
        s = plant(lat, p, seed) if p else lat; E = [[letters(w) for w in x] for x in s]
        R[f"p {p}" + (f" seed {seed}" if seed else "")] = dict(text=text_rate(E), table=table_rate(junction(E))["rate"], lines=len(s), words=sum(map(len, s)), flips=flips(E))
    (out / "c2_diagnosis.json").write_text(json.dumps(R, indent=1) + "\n"); print(json.dumps(R, indent=1))


def step1(out, dl, langs):
    C = json.loads((out / "controls.json").read_text())
    if not (C["C1"]["passed"] and C["C2"]["passed"]): sys.exit("controls failed: step 1 is not scored")
    V, Z, R = manuscript(dl / "t458_currier_signatures/repo/RF1b-e.txt"), zl(), {}
    for L in "AB":
        R[f"Voynich {L}, RF1b-e"] = sizes(V[L], eva)
        R[f"Voynich {L}, ZL"] = sizes(Z[L], eva)
    for name, s in langs.items():
        for L in "AB":
            r = sizes(s, letters, WORDS[L]); r["one piece"] = score(s, letters); R[f"{name}, {L} length"] = r
    gaps = {k: {sz: abs(v[sz]["text"] - v[sz]["rate"]) for sz in ("one piece", "native", "1000")} for k, v in R.items()}
    abstain = {k: v["1000"]["samples"] < 3 for k, v in R.items()}
    agree = all(g <= 1 for k, gs in gaps.items() for sz, g in gs.items() if not (sz == "1000" and abstain[k]))
    edges = {}
    for L in "AB":
        for label, t in (("RF1b-e", V[L]), ("ZL", Z[L])):
            E = [[eva(w) for w in s] for s in t]; J = junction(E)
            first, last = Counter(a for s in E for a, _ in s), Counter(b for s in E for _, b in s)
            row, col = Counter(), Counter()
            for (a, b), k in J.items(): row[a] += k; col[b] += k
            kt, kj = classes(first, last), classes(col, row)
            edges[f"Voynich {L}, {label}"] = dict(start=sorted(g for g in kt if kt[g] == "s"), end=sorted(g for g in kt if kt[g] == "e"),
                                                  flips={g: [kt[g], kj.get(g, "")] for g in kt if kt[g] != kj.get(g, "")})
    S = dict(agree=agree, verdict="explained-by-control" if agree else "step 2 runs", gaps=gaps, abstain=abstain, texts=R, classes=edges)
    (out / "step1.json").write_text(json.dumps(S, indent=1, default=bool) + "\n")
    print("step 1:", S["verdict"])
    for k, v in R.items():
        print(k, " | ".join(f"{sz} {v[sz]['text']:.2f}/{v[sz]['rate']:.2f}/{v[sz]['indep']:.2f}" for sz in ("one piece", "native", "1000")), v["1000"]["samples"], f"{v['1000']['max_gap']:.2f}")
    return S


def counts(out, dl, langs):
    """Words and disjoint 1,000-word samples of each step 1 text; no rate is computed."""
    V, Z, R = manuscript(dl / "t458_currier_signatures/repo/RF1b-e.txt"), zl(), {}
    for L in "AB": R[f"Voynich {L}, RF1b-e"], R[f"Voynich {L}, ZL"] = V[L], Z[L]
    for name, s in langs.items():
        R[f"{name}, whole"] = s
        for L in "AB": R[f"{name}, {L} length"] = head(s, WORDS[L])
    C = {k: dict(lines=len(s), words=sum(map(len, s)), samples=len(runs(s, 1000))) for k, s in R.items()}
    (out / "samples.json").write_text(json.dumps(C, indent=1) + "\n"); print(json.dumps(C, indent=1))


def main():
    bib, dl, out, part = Path(sys.argv[2]), Path(sys.argv[4]), Path(sys.argv[5]), sys.argv[6]
    langs = bibles(bib)
    if part == "controls": controls(out, dl, langs)
    elif part == "diagnose": diagnose(out, langs)
    elif part == "counts": counts(out, dl, langs)
    elif part == "step1": step1(out, dl, langs)
    else: sys.exit("PART must be controls, diagnose, counts or step1")


if __name__ == "__main__": main()
