"""T827: does the page-turn echo have a direction? Plan: results/t827/plan.md.
Usage: t827_direction.py REPO DL OUTDIR STEP
STEP: reader | gates | controls | score
reader checks the forward-only counts against T294. gates and controls never print a manuscript D.
score refuses unless plan.sha256 matches plan.md and the gate and control files exist."""
import csv, gzip, hashlib, random, re, sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t294_catchwords import one_edit  # noqa: E402

SEED, DRAWS, COPIES = 827, 10000, 1000
ALPHA = {"ZL3b": .0125, "IT2a": .05}
READINGS = ("ZL3b", "IT2a")
KEEP = HERE.parent / "results/t827"


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


def parse(text):
    out, hdr, order = defaultdict(list), {}, []
    for raw in text.split("\n"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h: hdr[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])); order.append(h[1]); continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[5]); t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        ws = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if ws: out[m[1]].append((m[4], ws, m[3]))
    return out, hdr, order


class Corpus:
    def __init__(self, text):
        self.L, self.H, order = parse(text)
        self.pages = [p for p in order if self.L.get(p)]
        self.first, self.foot = {}, {}
        for p in self.pages:
            par = [ws for t, ws, _ in self.L[p] if t.startswith("P")]; lab = [w for t, ws, _ in self.L[p] if t.startswith("L") for w in ws]
            self.first[p] = [w for ws in par for w in ws][:3]
            self.foot[p] = (par[-1][-3:] if par else []) + lab

    def transitions(self, pages=None):
        pages = pages or self.pages
        return [(a, b) for a, b in zip(pages, pages[1:])]

    def join(self, a, b): return self.H[a].get("Q") != self.H[b].get("Q")


def hit(a, b, exact=False):
    return any(len(x) >= 4 and len(y) >= 4 and (x == y if exact else one_edit(x, y)) for x in a for y in b)


def stat(F, R, draws=DRAWS, rng=None):
    D = int(sum(F) - sum(R)); m = int(sum(f != r for f, r in zip(F, R)))
    null = 2 * rng.binomial(m, .5, draws) - m
    p = (1 + int(np.sum(null >= D))) / (draws + 1)
    k = (D + m) // 2
    from math import comb
    ex = sum(comb(m, i) for i in range(k, m + 1)) / 2 ** m if m else 1.0
    return {"n": len(F), "F": int(sum(F)), "R": int(sum(R)), "D": D, "m": m, "p": p, "p_exact": ex}


def fr(c, trans):
    return [int(hit(c.foot[a], c.first[b])) for a, b in trans], [int(hit(c.first[a], c.foot[b])) for a, b in trans]


def load(repo, dl):
    dat = Path(repo) / "voynich_20261028/data"
    out = {"ZL3b": (dat / "ZL3b-n.txt").read_bytes(), "IT2a": (dat / "IT2a-n.txt").read_bytes()}
    import t813_variants as V
    out["ZL3b-V1"] = V.transform(out["ZL3b"], True, None)[0]
    return {k: Corpus(v.decode("utf-8")) for k, v in out.items()}


def within(c):
    return [(a, b) for a, b in c.transitions() if not c.join(a, b)]


def cmd_reader(C, out):
    print("reader check (forward counts only)")
    for r in READINGS:
        c = C[r]; allt = c.transitions(); ex = sum(hit(c.foot[a], c.first[b], True) for a, b in allt)
        oe = sum(hit(c.foot[a], c.first[b]) for a, b in allt); js = [t for t in allt if c.join(*t)]
        jm = sum(hit(c.foot[a], c.first[b]) for a, b in js)
        print(f"{r}: transitions {len(allt)} exact {ex} one-edit {oe}; joins {len(js)} matches {jm}; within-quire {len(allt) - len(js)}")


def plant(c, trans, rnd):
    first = {p: list(v) for p, v in c.first.items()}
    elig = [(a, b) for a, b in trans if any(len(w) >= 4 for w in c.foot[a]) and first[b]]
    for a, b in rnd.sample(elig, min(len(elig), round(.05 * len(trans)))):
        first[b][rnd.randrange(len(first[b]))] = rnd.choice([w for w in c.foot[a] if len(w) >= 4])
    return first


def gate_plant(c, reading):
    trans, rnd, rng = within(c), prand(f"plant:{reading}"), nrng(f"plantnull:{reading}")
    calls = {.0125: 0, .05: 0}
    for _ in range(COPIES):
        first = plant(c, trans, rnd)
        F = [int(hit(c.foot[a], first[b])) for a, b in trans]; R = [int(hit(first[a], c.foot[b])) for a, b in trans]
        s = stat(F, R, rng=rng)
        for al in calls: calls[al] += s["D"] > 0 and s["p"] <= al
    return calls, len(trans)


def gate_scramble(c, reading):
    trans, rnd, rng = within(c), prand(f"scramble:{reading}"), nrng(f"scramblenull:{reading}")
    strat = defaultdict(list)
    for p in c.pages: strat[(c.H[p].get("I"), c.H[p].get("H"))].append(p)
    calls = {.0125: 0, .05: 0}
    for _ in range(COPIES):
        F, R = [], []
        for a, b in trans:
            pool = [q for q in strat[(c.H[b].get("I"), c.H[b].get("H"))] if q not in (a, b)]
            if not pool: F.append(0); R.append(0); continue
            q = rnd.choice(pool); F.append(int(hit(c.foot[a], c.first[q]))); R.append(int(hit(c.first[a], c.foot[q])))
        s = stat(F, R, rng=rng)
        for al in calls: calls[al] += s["D"] > 0 and s["p"] <= al
    return calls


def gate_reverse(c):
    t = within(c); F, R = fr(c, t)
    rp = list(reversed(c.pages)); tr = [(a, b) for a, b in c.transitions(rp) if not c.join(a, b)]
    F2, R2 = fr(c, tr)
    return sum(F2) - sum(R2) == -(sum(F) - sum(R)) and len(tr) == len(t)


def cmd_gates(C, out):
    rows = []
    for r in READINGS:
        c = C[r]; pc, n = gate_plant(c, r); sc = gate_scramble(c, r); rev = gate_reverse(c)
        a = ALPHA[r]
        rows += [(r, "plant", n, a, pc[a], COPIES, 800, "pass" if pc[a] >= 800 else "FAIL"),
                 (r, "plant-other-alpha", n, .05 if a == .0125 else .0125, pc[.05 if a == .0125 else .0125], COPIES, "", "info"),
                 (r, "scramble", n, .0125, sc[.0125], COPIES, 30, "pass" if sc[.0125] <= 30 else "FAIL"),
                 (r, "scramble-info", n, .05, sc[.05], COPIES, "", "info"),
                 (r, "reversal", n, "", int(rev), 1, 1, "pass" if rev else "FAIL")]
        for row in rows[-5:]: print(*row)
    with open(out / "gates.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["reading", "gate", "transitions", "alpha", "calls", "copies", "bar", "result"]); w.writerows(rows)


def pages_of(words):
    return [words[i:i + 200] for i in range(0, len(words) - 199, 200)]


def latin_pages(bibles):
    import html
    raw = (Path(bibles) / "Latin.xml").read_text(encoding="utf-8"); book = defaultdict(list); seen = []
    for b, seg in re.findall(r"""<seg id=['"]b\.(\w+)\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        if b not in book: seen.append(b)
        book[b] += re.findall(r"[a-z]+", html.unescape(seg).lower())
    pages, n = [], 0
    for b in seen:
        ws = book[b]; paras = [ws[i:i + 40] for i in range(0, len(ws) - 39, 40)]
        for k in range(0, len(paras) - 4, 5):
            pages.append((b, [w for para in paras[k:k + 5] for w in para])); n += 1
        if n >= 400: break
    return pages


def cut_stat(seqs, label):
    F, R = [], []
    for pages in seqs:
        for a, b in zip(pages, pages[1:]):
            F.append(int(hit(a[-3:], b[:3]))); R.append(int(hit(a[:3], b[-3:])))
    return stat(F, R, rng=nrng(label))


def cmd_controls(C, out, repo, dl):
    import mx, vx
    mx.setup(str(repo), str(dl))
    rows = []
    tm = vx.timm(); s = cut_stat([pages_of(tm)], "ctl:timm"); rows.append(("timm-stored", s, "pass" if s["D"] > 0 and s["p"] <= .05 else "FAIL", "literal-pass" if s["D"] > 0 else "literal-fail"))
    lat = latin_pages(Path(dl) / "bible"); by = defaultdict(list)
    for b, ws in lat: by[b].append(ws)
    s = cut_stat(list(by.values()), "ctl:latin"); rows.append(("latin", s, "pass" if not (s["D"] > 0 and s["p"] <= .05) else "FAIL", ""))
    seqs = []
    for f in sorted((HERE.parent / "results/t795/texts").glob("seed*.txt.gz")):
        seqs.append(pages_of(gzip.open(f, "rt").read().split()))
    s = cut_stat(seqs, "ctl:timm795"); rows.append(("timm-t795-added", s, "info", ""))
    for r in READINGS:
        c = C[r]; F, R = [], []
        for p in c.pages:
            lines = c.L[p]; idx = [i for i, (t, ws, pre) in enumerate(lines) if t.startswith("P")]
            for i in idx:
                if i + 2 >= len(lines): continue
                x, y, z = lines[i], lines[i + 1], lines[i + 2]
                if not (z[0].startswith("P") and y[0].startswith("P")) or y[2] in ("@", "*") or z[2] in ("@", "*"): continue
                if len(x[1]) < 3 or len(z[1]) < 3: continue
                F.append(int(hit(x[1][-3:], z[1][:3]))); R.append(int(hit(x[1][:3], z[1][-3:])))
        s = stat(F, R, rng=nrng(f"ctl:within:{r}")); rows.append((f"within-page-{r}", s, "info", ""))
    ok = all(r[2] in ("pass", "info") for r in rows)
    with open(out / "controls.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["control", "pairs", "F", "R", "D", "discordant", "p", "p_exact", "result", "literal"])
        for name, s, res, lit in rows:
            w.writerow([name, s["n"], s["F"], s["R"], s["D"], s["m"], f"{s['p']:.4f}", f"{s['p_exact']:.4f}", res, lit])
            print(name, s, res, lit)
    print("controls", "pass" if ok else "FAIL")


def reorder(c, leaves):
    blk = [p for p in c.pages if re.fullmatch(r"f(\d+)[rv]", p) and 75 <= int(re.match(r"f(\d+)", p)[1]) <= 84]
    i0 = c.pages.index(blk[0]); assert c.pages[i0:i0 + len(blk)] == blk
    new = [p for lf in leaves for p in blk if re.match(r"f(\d+)", p)[1] == str(lf)]
    return c.pages[:i0] + new + c.pages[i0 + len(blk):]


T808 = {"table14": [77, 82, 78, 81, 75, 84, 76, 83, 79, 80], "table15": [76, 83, 77, 82, 79, 80, 75, 84, 78, 81]}


def cmd_score(C, out):
    need = HERE.parent / "results/t827"
    if (need / "plan.sha256").read_text().split()[0] != hashlib.sha256((need / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    gates = {(r["reading"], r["gate"]): r["result"] for r in csv.DictReader(open(out / "gates.csv"))}
    ctl = {r["control"]: r["result"] for r in csv.DictReader(open(out / "controls.csv"))}
    rows = []
    def add(label, c, pages=None, **kw):
        tr = [(a, b) for a, b in c.transitions(pages) if not c.join(a, b)]
        F, R = fr(c, tr); s = stat(F, R, rng=nrng(f"score:{label}")); rows.append({"set": label, **s, **kw}); return s
    s = {r: add(r, C[r]) for r in READINGS}
    add("ZL3b-V1", C["ZL3b-V1"])
    for name, lv in T808.items():
        for r in READINGS: add(f"{r}-{name}", C[r], reorder(C[r], lv))
    for r in READINGS:
        c = C[r]; js = [t for t in c.transitions() if c.join(*t)]; F, R = fr(c, js)
        rows.append({"set": f"{r}-joins", "n": len(js), "F": sum(F), "R": sum(R), "D": sum(F) - sum(R), "m": sum(f != x for f, x in zip(F, R)), "p": "", "p_exact": ""})
        for key, name in (("L", "lang"), ("I", "section")):
            grp = defaultdict(list)
            for t in within(c): grp[c.H[t[0]].get(key)].append(t)
            for g, t in sorted(grp.items(), key=lambda kv: str(kv[0])):
                F, R = fr(c, t); rows.append({"set": f"{r}-{name}-{g}", "n": len(t), "F": sum(F), "R": sum(R), "D": sum(F) - sum(R), "m": sum(f != x for f, x in zip(F, R)), "p": "", "p_exact": ""})
    with open(out / "scores.csv", "w", newline="") as f:
        w = csv.DictWriter(f, ["set", "n", "F", "R", "D", "m", "p", "p_exact"]); w.writeheader(); w.writerows(rows)
    gate_ok = all(v in ("pass", "info") for v in gates.values()); ctl_ok = all(v in ("pass", "info") for v in ctl.values())
    zl, it = s["ZL3b"], s["IT2a"]
    v = ("control-failed" if not ctl_ok else "untestable" if not gate_ok else
         "supported" if zl["D"] > 0 and zl["p"] <= .0125 and it["D"] > 0 and it["p"] <= .05 else
         "refuted" if zl["p"] > .10 else "undecided")
    with open(out / "verdicts.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["finding", "verdict", "zl_D", "zl_p", "it_D", "it_p", "gates", "controls"])
        w.writerow(["T827 direction", v, zl["D"], f"{zl['p']:.4f}", it["D"], f"{it['p']:.4f}", "pass" if gate_ok else "FAIL", "pass" if ctl_ok else "FAIL"])
    print(v); [print(r) for r in rows[:8]]


if __name__ == "__main__":
    repo, dl, out, step = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    out.mkdir(parents=True, exist_ok=True); C = load(repo, dl)
    {"reader": lambda: cmd_reader(C, out), "gates": lambda: cmd_gates(C, out), "controls": lambda: cmd_controls(C, out, repo, dl),
     "score": lambda: cmd_score(C, out)}[step]()
