"""T966: two-pass letter scrambles of natural text against the 13-trait scorecard. See results/t966/plan.md.
Usage: t966_scramble.py REPO BIBLES WORK DL gate|arms|report OUTDIR"""
import csv, json, math, random, statistics, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import t177_183 as T177  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402
from t350_chunk_premise import h2  # noqa: E402


def js(a, b):
    na, nb = sum(a.values()), sum(b.values()); terms = []
    for k in set(a) | set(b):
        p, q = a[k] / na, b[k] / nb; m = (p + q) / 2
        terms += [p * math.log2(p / m) if p else 0, q * math.log2(q / m) if q else 0]
    return math.fsum(terms) / 2


def midranks(x):
    o = sorted(range(len(x)), key=x.__getitem__); r = [0.0] * len(x); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and x[o[j + 1]] == x[o[i]]: j += 1
        for k in o[i:j + 1]: r[k] = (i + j) / 2
        i = j + 1
    return r


spearman = T177.spearman
T177.js, T177.ranks = js, midranks
T177.spearman = lambda x, y: spearman(x, y) if len(set(x)) > 1 else 0.0

TEXTS, LAYOUTS, SEEDS = ("Latin", "Italian", "German"), "AB", range(10)
SINGLE = ["line disk", "line sort", "line turn", "line full", "page swap", "page disk", "page sort", "fixed sort"]
TWO = ["disk+swap", "disk+disk", "disk+sort", "sort+swap", "sort+disk", "turn+swap", "turn+disk"]
KEYS = SC.CORE + SC.LAYOUT
COLS = [k for k in KEYS if k != "drift"] + ["drift", "driftp", "MF", "h2", "words"]
HEAD = ["arm", "text", "layout", "seed"] + COLS + ["m_" + k for k in KEYS]


def parts(arm):
    a, b = arm.split("+"); return f"line {a}", f"page {b}"


# ---------- passes ----------

def keys(kind, rng, alpha):
    """Endless stream of a pass's keys, one per line or page."""
    perm = lambda: dict(zip(alpha, rng.sample(alpha, len(alpha))))
    if kind == "full":
        while True: yield perm()
    if kind == "disk":
        disk = [perm() for _ in range(4)]
        while True: yield rng.choice(disk)
    if kind == "swap":
        k = perm()
        while True:
            yield dict(k)
            a, b = rng.sample(alpha, 2); k[a], k[b] = k[b], k[a]
    if kind == "sort":
        while True: yield {c: i for i, c in enumerate(rng.sample(alpha, len(alpha)))}
    if kind == "turn":
        while True: yield rng.randint(1, 3)


def cipher(kind, key, w):
    if kind == "sort": return tuple(sorted(w, key=key.__getitem__))
    if kind == "turn":
        n = key % len(w); return w[n:] + w[:n]
    return tuple(key[c] for c in w)


def stream(level, kind, C, text, L, seed):
    return keys(kind, random.Random(f"966:{level}:{kind}:{text}:{L}:{seed}"), C["alpha"][text])


def apply_pass(T, level, kind, it):
    out = []
    for pg in T:
        k = next(it) if level == "page" else None
        newpg = []
        for para in pg:
            lines = []
            for ln in para:
                key = next(it) if level == "line" else k
                lines.append([cipher(kind, key, w) for w in ln])
            newpg.append(lines)
        out.append(newpg)
    return out


def build(arm, C, text, L, seed):
    T = C["T"][text, L]
    if arm == "plain" or text == "Timm": return T
    if arm in ("fixed key", "fixed sort"):
        kind = "full" if arm == "fixed key" else "sort"
        key = next(stream("fixed", kind, C, text, L, seed))
        return [[[[cipher(kind, key, w) for w in ln] for ln in para] for para in pg] for pg in T]
    steps = [p.split() for p in (parts(arm) if "+" in arm else (arm,))]
    for level, kind in steps:
        T = apply_pass(T, level, kind, stream(level, kind, C, text, L, seed))
    return T


def composed(C, text, L, seed, page_kind):
    """One line key per line: the page key of its page applied over its full line key."""
    line, page = stream("line", "full", C, text, L, seed), stream("page", page_kind, C, text, L, seed)
    out = []
    for pg in C["T"][text, L]:
        p = next(page)
        newpg = []
        for para in pg:
            lines = []
            for ln in para:
                k = next(line); both = {c: p[k[c]] for c in k}
                lines.append([tuple(both[c] for c in w) for w in ln])
            newpg.append(lines)
        out.append(newpg)
    return out


# ---------- data and scoring ----------

def context(repo, dl):
    mx.setup(repo, dl)
    C = {"T": {}, "alpha": {}, "target": json.load(open(HERE.parent / "results/scorecard_targets.json"))}
    words = {n: [tuple(w) for w in vx.bible(n)] for n in TEXTS}
    words["Timm"] = [tuple(vx.glyphs(w)) for w in vx.timm()]
    for L in LAYOUTS:
        V = SC.structure(L); sk = SC.skeleton(V); vm = SC.mean_len(SC.words(V))
        for n, s in words.items():
            C["alpha"][n] = sorted({c for w in s for c in w})
            s = s[30000:] if L == "B" and n != "Timm" else s
            C["T"][n, L] = SC.wrap_into(s, sk, SC.mean_len(s[:20000]) / vm)
    return C


def score(C, arm, text, L, seed):
    U = build(arm, C, text, L, seed)
    r = SC.traits(U, seed=seed); ws = SC.words(U); target = C["target"][L]
    hit = {k: int(SC.match(k, r[k], target[k]) and not (k in ("R", "reset") and r["edge"] < .02)) for k in KEYS}
    r["drift"], r["driftp"] = r["drift"]
    r.update(MF=T448.windows(ws, random.Random(seed)), h2=h2(ws), words=len(ws))
    return [arm, text, L, seed] + [r[k] for k in COLS] + [hit[k] for k in KEYS]


def write(path, head, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)


def read(path):
    return list(csv.DictReader(open(path)))


# ---------- calls ----------

def cells(rows):
    """(arm, text, layout, trait) -> seeds matching."""
    n = {}
    for r in rows:
        for k in KEYS:
            c = (r["arm"], r["text"], r["layout"], k); n[c] = n.get(c, 0) + int(r["m_" + k])
    return n


def match(n, arm, text, L, k): return n[arm, text, L, k] >= 8


def meets(n, arm, k, texts=TEXTS, need=2):
    return sum(all(match(n, arm, t, L, k) for L in LAYOUTS) for t in texts) >= need


# ---------- modes ----------

def gate(C, out):
    rows = [score(C, arm, t, L, s) for arm, ts in (("plain", TEXTS), ("fixed key", TEXTS), ("Timm", ("Timm",)))
            for t in ts for L in LAYOUTS for s in SEEDS]
    write(out / "gate.csv", HEAD, rows)
    R = read(out / "gate.csv"); n = cells(R)
    by = {(r["arm"], r["text"], r["layout"], r["seed"]): r for r in R}
    checks = []
    same = sum(all(by["plain", t, L, str(s)][k] == by["fixed key", t, L, str(s)][k] for k in KEYS + ["driftp"])
               for t in TEXTS for L in LAYOUTS for s in SEEDS)
    checks.append(("fixed key identical to plain", f"{same} of 60", same == 60))
    comp = turn = lay = tot_lay = 0
    for t in TEXTS:
        for L in LAYOUTS:
            T = C["T"][t, L]; base = [f(T) for f in (SC.firstline, SC.shorten, SC.fill)]
            for s in SEEDS:
                for p in ("disk", "swap"):
                    U = apply_pass(apply_pass(T, "line", "full", stream("line", "full", C, t, L, s)), "page", p, stream("page", p, C, t, L, s))
                    comp += U == composed(C, t, L, s, p)
                turn += apply_pass(apply_pass(T, "line", "turn", stream("line", "turn", C, t, L, s)), "page", "sort",
                                   stream("page", "sort", C, t, L, s)) == build("page sort", C, t, L, s)
                for arm in SINGLE + TWO:
                    U = build(arm, C, t, L, s); tot_lay += 1
                    lay += [f(U) for f in (SC.firstline, SC.shorten, SC.fill)] == base
    checks.append(("full line key plus page key is the composed line key", f"{comp} of 120", comp == 120))
    checks.append(("turn then sort is sort", f"{turn} of 60", turn == 60))
    checks.append(("layout traits equal to plain", f"{lay} of {tot_lay}", lay == tot_lay))
    plant = [k for k in KEYS if meets(n, "Timm", k, ("Timm",), 1) and not meets(n, "plain", k)]
    none = [k for k in KEYS if meets(n, "fixed key", k) and not meets(n, "plain", k)]
    checks.append(("Timm calls a new trait against plain", " ".join(plant) or "none", bool(plant)))
    checks.append(("fixed key calls no new trait", " ".join(none) or "none", not none))
    checks.append(("words per layout", " ".join(f"{t} {L} {len(SC.words(C['T'][t, L]))}" for t in TEXTS + ("Timm",) for L in LAYOUTS), True))
    write(out / "gate_checks.csv", ["check", "result", "pass"], [(a, b, int(c)) for a, b, c in checks])
    for a, b, c in checks: print("PASS" if c else "FAIL", a, "|", b)


def arms(C, out):
    rows = []
    for arm in SINGLE + TWO:
        rows += [score(C, arm, t, L, s) for t in TEXTS for L in LAYOUTS for s in SEEDS]
        write(out / "arms.csv", HEAD, rows)
        print(arm, "done", flush=True)


def report(C, out):
    G, A = read(out / "gate.csv"), read(out / "arms.csv"); n = cells(G + A)
    ok = all(r["pass"] == "1" for r in read(out / "gate_checks.csv"))
    new = [(arm, k) for arm in TWO for k in KEYS if meets(n, arm, k) and not any(meets(n, x, k) for x in parts(arm) + ("plain",))]
    excl = [(arm, t, L, k) for arm in TWO for t in TEXTS for L in LAYOUTS for k in KEYS
            if match(n, arm, t, L, k) and not any(match(n, x, t, L, k) for x in parts(arm) + ("plain",))]
    verdict = "control-failed" if not ok else "supported" if new else "undecided" if excl else "refuted"
    everyone = ["plain"] + SINGLE + TWO
    write(out / "cells.csv", ["arm", "text", "layout", "trait", "seeds_matching"],
          [(a, t, L, k, n[a, t, L, k]) for a in everyone for t in TEXTS for L in LAYOUTS for k in KEYS])
    write(out / "new_traits.csv", ["arm", "trait"], new)
    write(out / "exclusive_cells.csv", ["arm", "text", "layout", "trait", "seeds_matching"], [c + (n[c],) for c in excl])
    lines = [f"verdict: {verdict}", f"new traits: {len(new)}", f"exclusive cells: {len(excl)}"]
    (out / "verdict.txt").write_text("\n".join(lines) + "\n")
    med = lambda rs, f: statistics.median(f(r) for r in rs)
    summary = []
    for arm in everyone + ["Timm"]:
        for L in LAYOUTS:
            rs = [r for r in G + A if r["arm"] == arm and r["layout"] == L]
            summary.append([arm, L, med(rs, lambda r: sum(not int(r["m_" + k]) for k in SC.CORE)), round(med(rs, lambda r: float(r["MF"])), 3),
                            round(med(rs, lambda r: float(r["h2"])), 3), " ".join(k for k in KEYS if meets(n, arm, k, ("Timm",), 1))
                            if arm == "Timm" else " ".join(k for k in KEYS if meets(n, arm, k))])
    write(out / "summary.csv", ["arm", "layout", "median_core_missed", "median_end_lock", "median_h2", "traits_met"], summary)
    print("\n".join(lines))
    for row in summary: print(*row, sep=" | ")


if __name__ == "__main__":
    repo, _, _, dl, mode, outdir = sys.argv[1:7]
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    {"gate": gate, "arms": arms, "report": report}[mode](context(repo, dl), out)
