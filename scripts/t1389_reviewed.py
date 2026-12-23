import re, sys, random, math, csv, os
from collections import Counter

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")

# flags: tie (first|alpha), strict (drop words not [a-z]+, else keep any), endpar (<$> ends paragraph),
# braces (keep|delete), tilde (join|space), hdr (strict page-id regex or any), newpar (@ starts too)
BLIND = dict(tie="first", strict=False, endpar=True, braces="keep", tilde="space", hdr="any", at=False)
REV = dict(tie="alpha", strict=True, endpar=False, braces="keep", tilde="join", hdr="strict", at=True)

def load(f):
    lang, paras, cur, last_pg = {}, [], None, None
    def close():
        nonlocal cur
        if cur:
            paras.append(cur)
        cur = None
    for raw in open(SRC, encoding="latin-1"):
        raw = raw.rstrip("\n")
        if f["hdr"] == "strict":
            h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        else:
            h = re.match(r"<(f[^>.]*)>\s.*\$L=(\S)", raw)
        if h:
            lang[h[1]] = h[2]; close(); continue
        if f["hdr"] == "strict":
            m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        else:
            m = re.match(r"<(f[^>.]*)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        pg, t = m[1], m[4]
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
        t = t.replace("<->", ".")
        start, end = "<%>" in t, "<$>" in t
        if f["at"] and m[3] == "@":
            start = True
        if f["tilde"] == "space":
            t = t.replace("<~>", ".")
        t = re.sub(r"<[^>]*>", "", t)
        if f["braces"] == "keep":
            t = re.sub(r"\{([^}]*)\}", r"\1", t)
        else:
            t = re.sub(r"\{[^}]*\}", "", t)
        t = t.replace(",", ".")
        if f["strict"]:
            ws = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        else:
            ws = [x for x in t.split(".") if x]
        if not ws and not (start or end):
            pass
        if start or (cur and cur[1] != pg):
            close()
        if ws:
            if cur is None:
                cur = (lang.get(pg), pg, [])
            g = TOK.findall(ws[-1]) if f["strict"] else None
            if g is None:
                g = re.findall(r"@\d+;|cth|ckh|cph|cfh|ch|sh|.", ws[-1])
            if g:
                cur[2].append(g[-1])
        if end and f["endpar"]:
            close()
    close()
    return paras

def modal(ls, tie):
    c = Counter(ls); top = max(c.values())
    tied = [k for k in c if c[k] == top]
    return min(tied) if tie == "alpha" else tied[0]

def units(paras, L, tie):
    rows = []
    for lg, pg, ls in paras:
        if lg != L or len(ls) < 4:
            continue
        rows.append((ls[-1], modal(ls[:-1], tie)))
    return rows

def stat(rows, seed, draws=1000):
    n = len(rows)
    obs = sum(a == b for a, b in rows) / n
    fins = [a for a, _ in rows]
    rnd = random.Random(seed); sh = []
    for _ in range(draws):
        rnd.shuffle(fins)
        sh.append(sum(a == b for a, (_, b) in zip(fins, rows)) / n)
    m = sum(sh) / draws
    sd = math.sqrt(sum((x - m) ** 2 for x in sh) / (draws - 1))
    ge = sum(s >= obs - 1e-12 for s in sh)
    F = Counter(a for a, _ in rows); M = Counter(b for _, b in rows)
    exact = sum(F[g] * M[g] for g in F) / n / n
    return dict(n=n, count=round(obs * n), obs=obs, mean=m, sd=sd, se=sd / math.sqrt(draws),
                ratio=obs / m, p=(1 + ge) / (draws + 1), ge=ge, exact=exact)

# T141 printed values
TARGET = {"A": dict(n=207, obs=.285, mean=.234, ratio=1.22, p=.032),
          "B": dict(n=285, obs=.267, mean=.282, ratio=0.95, p=.801)}

cols = ["step", "lang", "n", "count", "obs", "mean", "se", "sd", "ratio", "p", "exact"]
out = []
steps = [("blind", {}),
         ("+tie alpha", dict(tie="alpha")),
         ("+words [a-z]+ only", dict(tie="alpha", strict=True)),
         ("+<$> no longer ends", dict(tie="alpha", strict=True, endpar=False)),
         ("+@ starts, page change starts", dict(tie="alpha", strict=True, endpar=False, at=True)),
         ("+<~> joins (=reviewed)", dict(tie="alpha", strict=True, endpar=False, at=True, tilde="join", hdr="strict")),
         ("reviewed, braces deleted", dict(REV, braces="delete")),
         ("blind with only strict words", dict(strict=True)),
         ("blind with only <$> ignored", dict(endpar=False)),
         ("blind with only @ starts", dict(at=True)),
         ("blind with only <~> joins", dict(tilde="join")),
         ("blind with only strict header", dict(hdr="strict"))]
for name, ch in steps:
    f = dict(BLIND, **ch)
    paras = load(f)
    for L in "AB":
        rows = units(paras, L, f["tie"])
        r = stat(rows, 1389 if L == "A" else 1390)
        out.append(dict(step=name, lang=L, **r))
paras = load(REV)
for L in "AB":
    r = stat(units(paras, L, "alpha"), 6)
    out.append(dict(step="reviewed, seed 6 (T141's seed)", lang=L, **r))
with open(os.path.join(OUT, "ablation.csv"), "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow(cols)
    for r in out:
        w.writerow([r[c] if not isinstance(r[c], float) else f"{r[c]:.6f}" for c in cols])

# checks under reviewed convention, committed and deleted braces
def tol_se(own_se): return own_se
checks = []
def add(variant, lang, row, tgt, mine, tol, ok):
    checks.append([variant, lang, row, tgt, f"{mine:.6g}", f"{tol:.6g}", "pass" if ok else "FAIL"])
for variant, fl in (("committed", REV), ("deleted", dict(REV, braces="delete"))):
    paras = load(fl)
    for L in "AB":
        r = stat(units(paras, L, "alpha"), 1389 if L == "A" else 1390)
        t = TARGET[L]
        add(variant, L, "units", t["n"], r["n"], 0, r["n"] == t["n"])
        add(variant, L, "match share %", t["obs"] * 100, r["obs"] * 100, 0.05,
            round(r["obs"], 3) == t["obs"])
        se = r["se"] * 100
        tol = 4 * math.sqrt(2) * se + 0.05
        add(variant, L, "re-paired %", t["mean"] * 100, r["mean"] * 100, tol,
            abs(t["mean"] * 100 - r["mean"] * 100) <= tol)
        tol = 4 * r["ratio"] * math.sqrt(2) * r["se"] / r["mean"] + 0.005
        add(variant, L, "ratio", t["ratio"], r["ratio"], tol, abs(t["ratio"] - r["ratio"]) <= tol)
        pse = math.sqrt(r["p"] * (1 - r["p"]) / 1000)
        tse = math.sqrt(t["p"] * (1 - t["p"]) / 1000)
        tol = 4 * math.sqrt(pse ** 2 + tse ** 2) + 0.0005
        add(variant, L, "p", t["p"], r["p"], tol, abs(t["p"] - r["p"]) <= tol)
with open(os.path.join(OUT, "checks_raw.csv"), "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["variant", "lang", "row", "target", "mine", "tolerance", "result"])
    w.writerows(checks)
