"""T855: independent recount of T848 cells (units, types, Spearman rho with mid-ranks).
Written from results/t848/plan.md and README.md only. Usage: t855_recount.py DL OUT"""
import csv, random, re, sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

LOC = re.compile(r"<(f\w+)\.(\d+),([@+*=~&]?)(P\w*)>\s*(.*)")
HEAD = re.compile(r"<(f\w+)>\s+<!(.*)>")


def glyph_len(w):
    n, i = 0, 0
    while i < len(w):
        i += 2 if w[i:i + 2] in ("ch", "sh") else 1
        n += 1
    return n


def clean(text, variant):
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    text = text.replace("<->", "" if variant.startswith("join") else ".")
    text = re.sub(r"<[^>]*>", "", text)
    if variant == "brace_drop":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = re.sub(r"\{([^}]*)\}", r"\1", text)
    seps = r"[.]" if variant == "comma_keep" else r"[.,]"
    return [w for w in re.split(seps, text) if re.fullmatch(r"[a-z]+", w)]


PAGE = re.compile(r"f\d+[rv]\d?")


def cells(path, variant="P"):
    lang, out = {}, {"A": Counter(), "B": Counter()}
    for raw in open(path, encoding="utf-8"):
        h = HEAD.match(raw)
        if h:
            v = dict(re.findall(r"\$(\w)=([^\s>]+)", h[2]))
            lang[h[1]] = v.get("L")
            continue
        m = LOC.match(raw)
        if not m:
            continue
        L = lang.get(m[1])
        if variant.endswith("_nofros") and not PAGE.fullmatch(m[1]):
            continue
        if L in out:
            out[L].update(clean(m[5], variant))
    return out


def midranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r, i = [0.0] * len(v), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(a, b):
    n = len(a); ma, mb = sum(a) / n, sum(b) / n
    sab = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    saa = sum((x - ma) ** 2 for x in a); sbb = sum((y - mb) ** 2 for y in b)
    return sab / (saa * sbb) ** 0.5


def rho(x, y):
    return pearson(midranks(x), midranks(y))


def rho_exact(x, y):
    """Rank by pairwise comparison: rank = 1 + #less + (#equal - 1) / 2, all in Fractions."""
    def rk(v):
        return [1 + sum(u < t for u in v) + Fraction(sum(u == t for u in v) - 1, 2) for t in v]
    a, b = rk(x), rk(y); n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    sab = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    saa = sum((p - ma) ** 2 for p in a); sbb = sum((q - mb) ** 2 for q in b)
    return float(sab) / float(saa * sbb) ** 0.5


def p_neg(x, y, obs, draws, seed):
    rx = midranks(x); rnd = random.Random(seed); y = list(y); k = 0
    for _ in range(draws):
        rnd.shuffle(y)
        if pearson(rx, midranks(y)) <= obs + 1e-12:
            k += 1
    return (1 + k) / (draws + 1)


def stats(counter):
    ty = {w: c for w, c in counter.items() if c >= 3}
    words = sorted(ty)
    x = [ty[w] for w in words]; y = [glyph_len(w) for w in words]
    return {"tokens": sum(counter.values()), "types_all": len(counter), "types": len(ty),
            "tokens_in_types": sum(x), "rho": rho(x, y), "rho_exact": rho_exact(x, y)}, x, y, words


if __name__ == "__main__":
    dl, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    rows = []
    for variant in ["P", "split_nofros", "join", "join_nofros", "brace_drop", "comma_keep"]:
        for tr in ["ZL3b", "IT2a"]:
            c = cells(dl / "ivtff" / f"{tr}-n.txt", variant)
            for L in "AB":
                s, x, y, _ = stats(c[L])
                rec = {"variant": variant, "cell": f"{tr}-{L}", **s}
                if variant in ("P", "join_nofros"):
                    rec["p_neg"] = p_neg(x, y, s["rho"], 10000, 855)
                rows.append(rec)
    keys = ["variant", "cell", "tokens", "types_all", "types", "tokens_in_types", "rho", "rho_exact", "p_neg"]
    with open(out / "recount.csv", "w", newline="") as f:
        w = csv.DictWriter(f, keys, extrasaction="ignore"); w.writeheader()
        for r in rows:
            w.writerow({k: (f"{r[k]:.6f}" if isinstance(r.get(k), float) else r.get(k, "")) for k in keys})
    for r in rows:
        print(r["variant"], r["cell"], r["tokens"], r["types"], f"{r['rho']:.4f}", f"{r['rho_exact']:.4f}", r.get("p_neg", ""))
