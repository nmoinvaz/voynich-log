"""Independent recount of T1686 on IT2a. Usage: t1706_recount.py <dl> <outdir>"""
import csv, math, random, re, sys
from collections import Counter, defaultdict
from fractions import Fraction
from operator import mul
from pathlib import Path

E_TWINS = [("cheedy","chedy",54,436),("cheey","chey",157,298),("keedy","kedy",49,42),
    ("okeedy","okedy",90,103),("okeey","okey",140,49),("oteedy","otedy",83,128),
    ("oteey","otey",96,39),("qokeedy","qokedy",267,240),("qokeey","qokey",258,91),
    ("qoteedy","qotedy",59,83),("sheedy","shedy",80,381),("sheey","shey",133,251)]
I_TWINS = [("aiin","ain",391,74),("daiin","dain",531,124),("kaiin","kain",57,44),
    ("lkaiin","lkain",43,30),("okaiin","okain",172,122),("otaiin","otain",125,85),
    ("qokaiin","qokain",219,241),("qotaiin","qotain",65,57)]
PERMS = 10000

def read(path):
    """pages in file order: (id, language, section, [(flag, type, raw)])"""
    pages = {}
    for line in Path(path).read_text(encoding="latin-1").splitlines():
        if not line.startswith("<"):
            continue
        m = re.match(r"<([^.>]+)\.\d+,(.)([A-Za-z])[^>]*>\s*(.*)$", line)
        if m:
            pages[m[1]][2].append((m[2], m[3], m[4]))
            continue
        m = re.match(r"<([^.>]+)>\s*(.*)$", line)
        if m:
            v = dict(re.findall(r"\$(\w)=(\w+)", m[2]))
            pages[m[1]] = [v.get("L"), v.get("I"), []]
    return pages

def kept_lines(lines):
    for flag, typ, raw in lines:
        if typ != "P" or flag not in "@+":
            continue
        s = re.sub(r"<[^>]*>", "", raw.replace("<->", ".").replace("<~>", "."))
        words = [w for w in re.split(r"[.,\s]+", s) if w and "?" not in w and "!" not in w]
        if len(words) >= 4:
            yield words

def full_line_words(lines):
    out = []
    for flag, typ, raw in lines:
        if typ != "P" or "<$>" in raw or "<->" in raw or "<~>" in raw:
            continue
        s = re.sub(r"<[^>]*>", "", raw)
        out.append(sum(1 for w in re.split(r"[.,]", s) if re.search(r"[a-z?]", w)))
    return out

def load(dl):
    pages = read(Path(dl) / "ivtff" / "IT2a-n.txt")
    side = {}
    for cls, twins in (("e", E_TWINS), ("i", I_TWINS)):
        for a, b, _, _ in twins:
            side[a] = (cls, (a, b), 1)
            side[b] = (cls, (a, b), 0)
    strata = defaultdict(list)          # key -> [(page, class, label)]
    nlines = nmid = 0
    words = Counter()
    for pid, (lang, sec, lines) in pages.items():
        for ws in kept_lines(lines):
            nlines += 1
            n = len(ws)
            for i in range(1, n - 1):
                nmid += 1
                words[ws[i]] += 1
                if ws[i] in side:
                    cls, tw, a = side[ws[i]]
                    strata[(lang or "?", cls, tw, 5 * i // (n - 1))].append((pid, cls, a))
    bad = [(w, words[w], c) for t in (E_TWINS, I_TWINS) for a, b, ca, cb in t
           for w, c in ((a, ca), (b, cb)) if words[w] != c]
    return pages, strata, nlines, nmid, bad

def build_cells(strata):
    E, V, O = defaultdict(Fraction), defaultdict(Fraction), Counter()
    for key, toks in strata.items():
        N, K = len(toks), sum(t[2] for t in toks)
        per = Counter((t[0], t[1]) for t in toks)
        for cell, n in per.items():
            E[cell] += Fraction(n * K, N)
            V[cell] += Fraction(n * (N - n) * K * (N - K), N * N * (N - 1)) if N > 1 else 0
        for p, c, a in toks:
            O[(p, c)] += a
    cells = {c for c in V if V[c] >= 1}
    return cells, E, V, O

def ranks(v):
    order = sorted(range(len(v)), key=v.__getitem__)
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    mean = (len(v) + 1) / 2
    c = [x - mean for x in r]
    norm = math.sqrt(math.sumprod(c, c))
    return [x / norm for x in c]

class Test:
    """pooled within-language Spearman with a within language x section permutation of size"""
    def __init__(self, ids, pages, size, seed=1686):
        langs = defaultdict(list)
        for p in ids:
            langs[pages[p][0]].append(p)
        self.langs = [(l, m) for l, m in sorted(langs.items()) if len(m) >= 3]
        self.n = sum(len(m) for _, m in self.langs)
        x = [ranks([size[p] for p in m]) for _, m in self.langs]
        groups = []
        for li, (_, m) in enumerate(self.langs):
            by = defaultdict(list)
            for i, p in enumerate(m):
                by[pages[p][1] or "?"].append(i)
            groups += [(li, idx) for _, idx in sorted(by.items())]
        rng = random.Random(seed)
        self.x = x
        self.perms = [[] for _ in self.langs]
        cur = [list(v) for v in x]
        for _ in range(PERMS):
            new = [list(v) for v in x]
            for li, idx in groups:
                vals = [x[li][i] for i in idx]
                rng.shuffle(vals)
                for i, v in zip(idx, vals):
                    new[li][i] = v
            for li in range(len(x)):
                self.perms[li].append(new[li])

    def run(self, score):
        ys = [ranks([score[p] for p in m]) for _, m in self.langs]
        ws = [len(m) / self.n for _, m in self.langs]
        def pooled(xs):
            return math.tanh(sum(w * math.atanh(max(-1 + 1e-16, min(1 - 1e-16, math.sumprod(a, b))))
                                 for w, a, b in zip(ws, xs, ys)))
        obs = pooled(self.x)
        if len(ys) == 1:
            y = ys[0]
            null = [math.sumprod(a, y) for a in self.perms[0]]
        else:
            null = [pooled([pm[k] for pm in self.perms]) for k in range(PERMS)]
        up = sum(v >= obs - 1e-9 for v in null)
        lo = sum(v <= obs + 1e-9 for v in null)
        q = (1 + min(up, lo)) / (PERMS + 1)
        return obs, null, min(1.0, 2 * q), q

def scores(ids, cells, O, E, V, classes=("e", "i")):
    out = {}
    for p in ids:
        cs = [(p, c) for c in classes if (p, c) in cells]
        if cs:
            out[p] = sum(O[c] - float(E[c]) for c in cs) / math.sqrt(float(sum(V[c] for c in cs)))
    return out

def redeal(strata, shift, rng):
    O = Counter()
    for key in sorted(strata):
        toks = strata[key]
        N, K = len(toks), sum(t[2] for t in toks)
        if K == 0 or K == N:
            lab = [int(K == N)] * N
        else:
            base = K / (N - K)
            pr = []
            for p, _, _ in toks:
                o = base * math.exp(shift.get(p, 0.0))
                pr.append(o / (1 + o))
            rnd = rng.random
            while True:
                lab = [rnd() < q for q in pr]
                if sum(lab) == K:
                    break
        for (p, c, _), a in zip(toks, lab):
            if a:
                O[(p, c)] += 1
    return O

def pooled_tol(ht, nt, ho, no):
    pb = (ht + ho + 1) / (nt + no + 2)
    return 4 * math.sqrt(pb * (1 - pb) / nt + pb * (1 - pb) / no)

def main(dl, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    pages, strata, nlines, nmid, bad = load(dl)
    cells, E, V, O = build_cells(strata)
    cellpages = [p for p in pages if (p, "e") in cells or (p, "i") in cells]
    sumv = {p: sum(V[(p, c)] for c in ("e", "i") if (p, c) in cells) for p in cellpages}
    full = {p: full_line_words(pages[p][2]) for p in pages}
    lowv = [p for p in cellpages if sumv[p] < 4]
    fewf = [p for p in cellpages if sumv[p] >= 4 and len(full[p]) < 4]
    scored = [p for p in cellpages if sumv[p] >= 4 and len(full[p]) >= 4 and pages[p][0]]
    size = {p: sum(full[p]) / len(full[p]) for p in scored}
    log = []
    def say(*a):
        log.append(" ".join(str(v) for v in a))
        print(log[-1], flush=True)
    say("kept lines", nlines, "mid-line tokens", nmid, "twin count mismatches", bad)
    say("cells", len(cells), "cell pages", len(cellpages), "sumV<4", len(lowv),
        "few full", len(fewf), "scored", len(scored), "by language",
        dict(sorted(Counter(pages[p][0] for p in scored).items())))

    score = scores(scored, cells, O, E, V)
    test = Test(scored, pages, size)
    obs, null, p, q = test.run(score)
    nmean = sum(null) / PERMS
    nsd = math.sqrt(sum((v - nmean) ** 2 for v in null) / PERMS)
    s = sorted(null)
    pabs = (1 + sum(abs(v) >= abs(obs) - 1e-9 for v in null)) / (PERMS + 1)
    say(f"rho {obs:.6f} n {test.n} null mean {nmean:.6f} sd {nsd:.6f} 2.5% {s[249]:.4f} "
        f"97.5% {s[9749]:.4f} p {p:.6f} p_abs {pabs:.6f}")
    for sec in ("B", "S"):
        ids = [i for i in scored if pages[i][0] == "B" and pages[i][1] == sec]
        say(f"section {sec}: pages {len(ids)} mean words {sum(size[i] for i in ids)/len(ids):.3f} "
            f"mean score {sum(score[i] for i in ids)/len(ids):.3f}")

    sub = {}
    for cls in ("e", "i"):
        sc = scores(scored, cells, O, E, V, (cls,))
        t = Test(list(sc), pages, size)
        o, nl, pp, qq = t.run(sc)
        sl = sorted(nl)
        sub[cls] = (pp, qq)
        say(f"{cls}: pages {t.n} rho {o:.6f} null mean {sum(nl)/PERMS:.6f} 2.5% {sl[249]:.4f} "
            f"97.5% {sl[9749]:.4f} p {pp:.6f}")

    mean = sum(size.values()) / len(size)
    sd = math.sqrt(sum((v - mean) ** 2 for v in size.values()) / len(size))
    link = {p: .6 * (size[p] - mean) / sd for p in scored}
    res = {}
    for name, seed, copies, shift in (("forecast", 16861, 1000, link), ("control", 16862, 20, link),
                                      ("null arm", 16863, 20, {})):
        rng = random.Random(seed)
        ps, rhos = [], []
        for _ in range(copies):
            o2 = redeal(strata, shift, rng)
            r, _, pp, _ = test.run(scores(scored, cells, o2, E, V))
            ps.append(pp)
            rhos.append(r)
        res[name] = (sum(v < .01 for v in ps), sum(v < .05 for v in ps))
        rhos.sort()
        say(f"{name}: {res[name][0]} of {copies} p<.01, {res[name][1]} p<.05, largest p {max(ps):.4f}, "
            f"median rho {(rhos[(copies-1)//2] + rhos[copies//2]) / 2:.4f}")

    rows = []
    def row(n, name, target, own, tol, ok):
        rows.append((n, name, target, own, tol, "pass" if ok else "fail"))
    def near(n, name, target, own, tol, fmt="{:.4f}"):
        row(n, name, target, fmt.format(own), fmt.format(tol), abs(float(target) - own) <= tol)
    row(1, "pages in pooled rho", 53, test.n, "exact", test.n == 53)
    near(2, "pooled rho", ".239", obs, .0005)
    near(3, "null mean", ".282", nmean, 4 * math.sqrt(2) * nsd / 100 + .0005)
    def ptol(qq):
        return 4 * math.sqrt(2) * 2 * math.sqrt(qq * (1 - qq) / PERMS) + .0005
    near(4, "two-sided p", ".614", p, ptol(q))
    for n, name, key, target, copies, bar in ((5, "forecast copies p<.01", "forecast", 1000, 1000, 970),
                                             (7, "control copies p<.01", "control", 20, 20, 18),
                                             (9, "null arm copies p<.01", "null arm", 0, 20, None)):
        h = res[key][0]
        tol = pooled_tol(target, copies, h, copies) * copies + .5
        row(n, name, target, h, f"{tol:.2f}", abs(target - h) <= tol)
        if bar:
            row(n + 1, key + " gate", "pass", "pass" if h >= bar else "fail", "outcome", h >= bar)
    near(10, "e score p", ".650", sub["e"][0], ptol(sub["e"][1]))
    near(11, "i score p", ".252", sub["i"][0], ptol(sub["i"][1]))
    call = "control-failed" if res["forecast"][0] < 970 or res["control"][0] < 18 else \
        "supported" if p < .01 else "refuted" if p > .05 else "mixed"
    row(13, "call", "refuted", call, "same", call == "refuted")
    rows.sort()
    with open(out / "blind.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("row", "value", "target", "own", "tolerance", "result"))
        w.writerows(rows)
    for r in rows:
        say(*r)
    (out / "blind_log.txt").write_text("\n".join(log) + "\n")

if __name__ == "__main__":
    main(*sys.argv[1:])
