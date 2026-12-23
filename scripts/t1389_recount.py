import re, sys, random, math, csv, os
from collections import Counter

SRC = sys.argv[1]
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)

MULTI = ("cth", "ckh", "cph", "cfh", "ch", "sh")

def clean(t, keep_braces):
    t = t.replace("<->", " ").replace("<~>", " ")
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    if keep_braces:
        t = t.replace("{", "").replace("}", "")
    else:
        t = re.sub(r"\{[^}]*\}", "", t)
    return t

def glyphs(w):
    out, i = [], 0
    while i < len(w):
        if w[i] == "@":
            j = w.find(";", i)
            if j > 0:
                out.append(w[i:j + 1]); i = j + 1; continue
        for m in MULTI:
            if w.startswith(m, i):
                out.append(m); i += len(m); break
        else:
            out.append(w[i]); i += 1
    return out

def load(keep_braces):
    """returns list of (lang, [last glyph per nonempty line]) paragraphs"""
    paras = []
    lang = None
    cur = None
    def close():
        nonlocal cur
        if cur is not None and cur[1] is not None:
            paras.append((cur[0], cur[1]))
        cur = None
    for raw in open(SRC, encoding="latin-1"):
        raw = raw.rstrip("\n")
        if raw.startswith("#"):
            continue
        m = re.match(r"<(f[^>.]*)>\s+<!(.*)>", raw)
        if m:
            close()
            l = re.search(r"\$L=(\S)", m.group(2))
            lang = l.group(1) if l else None
            continue
        m = re.match(r"<(f[^>,]*)\.[^>,]*,([^>]*)>\s*(.*)$", raw)
        if not m:
            continue
        typ = m.group(2)
        txt = m.group(3)
        if len(typ) < 2 or typ[1] != "P":
            continue
        if "<%>" in txt:
            close()
            cur = (lang, [])
        if cur is None:
            continue
        words = [w for w in re.split(r"[.,\s]+", clean(txt, keep_braces)) if w]
        if words:
            g = glyphs(words[-1])
            if g:
                cur[1].append(g[-1])
        if "<$>" in txt:
            close()
    close()
    return paras

def modal(lasts, rule):
    c = Counter(lasts)
    top = max(c.values())
    tied = [g for g in c if c[g] == top]  # insertion order = first met
    if rule == "first":
        return tied[0]
    if rule == "alpha":
        return sorted(tied)[0]
    if rule == "last":
        return tied[-1]
    return tied  # 'frac'

def units(paras, lang, rule="first", minlines=4):
    fin, mod = [], []
    for l, ls in paras:
        if l != lang or len(ls) < minlines:
            continue
        fin.append(ls[-1]); mod.append(modal(ls[:-1], rule))
    return fin, mod

def hits(fin, mod):
    s = 0.0
    for f, m in zip(fin, mod):
        if isinstance(m, list):
            s += (f in m) / len(m)
        else:
            s += (f == m)
    return s

def run(fin, mod, rng, draws=1000):
    n = len(fin)
    obs = hits(fin, mod) / n
    rates = []
    mm = mod[:]
    for _ in range(draws):
        rng.shuffle(mm)
        rates.append(hits(fin, mm) / n)
    mean = sum(rates) / draws
    sd = math.sqrt(sum((r - mean) ** 2 for r in rates) / (draws - 1))
    ge = sum(1 for r in rates if r >= obs - 1e-12)
    p = (1 + ge) / (draws + 1)
    # exact null mean over uniform permutations
    F = Counter(fin)
    M = Counter()
    for m in mod:
        if isinstance(m, list):
            for x in m: M[x] += 1 / len(m)
        else:
            M[m] += 1
    exact = sum(F[g] * M[g] for g in F) / n / n
    return dict(n=n, obs=obs, count=obs * n, mean=mean, sd=sd, se=sd / math.sqrt(draws),
                ratio=obs / mean, p=p, ge=ge, exact=exact, exact_ratio=obs / exact)

rows = []
for variant, keep in (("committed", True), ("deleted", False)):
    paras = load(keep)
    for rule in ("first", "alpha", "last", "frac"):
        for lang in ("A", "B"):
            fin, mod = units(paras, lang, rule)
            rng = random.Random(1389 if lang == "A" else 1390)
            r = run(fin, mod, rng)
            r.update(variant=variant, rule=rule, lang=lang,
                     npara_all=sum(1 for l, _ in paras if l == lang))
            rows.append(r)
cols = ["variant", "rule", "lang", "n", "count", "obs", "mean", "se", "sd", "ratio", "p", "ge",
        "exact", "exact_ratio", "npara_all"]
with open(os.path.join(OUT, "first_pass.csv"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(cols)
    for r in rows:
        w.writerow([r[c] if not isinstance(r[c], float) else f"{r[c]:.6f}" for c in cols])
