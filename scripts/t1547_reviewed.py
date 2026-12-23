"""T1547: recount under the reviewed code's conventions (own port, read after the first counts were saved).
Usage: t1547_reviewed.py DL OUT   (standard library only)"""
import sys, re, random, math, json, html, unicodedata
from collections import Counter
from pathlib import Path
DL = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
ONSET = re.compile(r"^([bcdfgkpt][lr]|qu|ch|th|ph|gn|sc|sch|st|sp|pf|tz|gl)$")
VOW = "aeiouy"

def rank_ordinal(x):
    o = sorted(range(len(x)), key=lambda i: x[i]); r = [0] * len(x)
    for k, i in enumerate(o): r[i] = k
    return r

def rank_avg(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2
        i = j + 1
    return r

def spearman(a, b, rk):
    ra, rb = rk(a), rk(b); n = len(a); ma = mb = (n - 1) / 2
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    return num / math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))

TIES = [None]

def rho(lines, rk=rank_ordinal):
    ac = Counter(); wi = Counter()
    for ln in lines:
        for a, b in zip(ln, ln[1:]): ac[(a[-1], b[0])] += 1
        for w in ln:
            for x, y in zip(w, w[1:]): wi[(x, y)] += 1
    na = sum(ac.values()); ea = Counter(); sa = Counter()
    for (x, y), c in ac.items(): ea[x] += c; sa[y] += c
    nw = sum(wi.values()); fx = Counter(); fy = Counter()
    for (x, y), c in wi.items(): fx[x] += c; fy[y] += c
    xs, ys = [], []
    for (x, y), c in ac.items():
        e = ea[x] * sa[y] / na
        if e < 20 or fx[x] == 0 or fy[y] == 0: continue
        xs.append(c / e); ys.append(wi[(x, y)] / (fx[x] * fy[y] / nw))
    TIES[0] = (len(xs) - len(set(xs)), len(ys) - len(set(ys)))
    return spearman(xs, ys, rk), len(xs)

def bible_latin():
    raw = (DL / "bible" / "Latin.xml").read_text(encoding="utf-8"); words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        cur = []
        for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()):
            if unicodedata.category(ch)[0] in "LM": cur.append(ch)
            elif cur: words.append("".join(cur)); cur = []
        if cur: words.append("".join(cur))
        if len(words) >= 90000: break
    return words

def syllabify(w):
    parts = re.findall(rf"[^{VOW}]*[{VOW}]+", w)
    if not parts: return [w]
    parts[-1] += w[len("".join(parts)):]
    out = [parts[0]]
    for p in parts[1:]:
        m = re.match(rf"([^{VOW}]*)(.*)", p); cons, rest = m[1], m[2]
        if len(cons) <= 1: out.append(cons + rest)
        else:
            k = 2 if ONSET.match(cons[-2:]) else 1
            if len(cons) >= 3 and ONSET.match(cons[-3:]): k = 3
            out[-1] += cons[:-k]; out.append(cons[-k:] + rest)
    return out

def recut(words, seed):
    s = "".join(words); rnd = random.Random(seed); out, i = [], 0; lens = [len(w) for w in words]
    while i < len(s):
        k = rnd.choice(lens); out.append(s[i:i + k]); i += k
    return out

def cut8(ws): return [[list(w) for w in ws[i:i + 8]] for i in range(0, len(ws), 8)]

def zl(braces):
    lang = {}; out = {"A": [], "B": []}
    for raw in (DL / "ivtff" / "ZL3b-n.txt").read_text(encoding="utf-8").splitlines(True):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if braces == "keep" else "", t).replace(",", ".")
        words = [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
        if words and lang.get(m[1]): out[lang[m[1]]].append([TOK.findall(w) for w in words])
    return out

def f2(r): return f"{r:+.2f}"

def main():
    L = []; P = L.append; res = {}
    lat = bible_latin()[:30000]
    for rn, rk in (("ordinal ranks (reviewed convention)", rank_ordinal), ("average ranks (own)", rank_avg)):
        P(f"## {rn}")
        sy = [s for w in lat for s in syllabify(w)]
        blocks = "".join(lat); blocks = [blocks[i:i + 4] for i in range(0, len(blocks), 4)]
        for n, ws in (("Latin words", lat), ("Latin re-cut seed 1", recut(lat, 1)), ("Latin syllables", sy), ("Latin 4-letter blocks", blocks)):
            r, k = rho(cut8(ws), rk); res[rn + "|" + n] = (r, k, len(ws)); P(f"{n}: units {len(ws)} rho {f2(r)} ({r:.4f}) cells {k}; repeated values across/within: {TIES[0][0]}/{TIES[0][1]}")
        rs = []; ks = []
        for s in range(40):
            r, k = rho(cut8(recut(lat, s)), rk); rs.append(r); ks.append(k)
        m = sum(rs) / 40; sd = math.sqrt(sum((x - m) ** 2 for x in rs) / 39); mk = sum(ks) / 40; sk = math.sqrt(sum((x - mk) ** 2 for x in ks) / 39)
        P(f"re-cut seeds 0..39: rho mean {m:.4f} sd {sd:.4f} min {min(rs):.4f} max {max(rs):.4f}; cells mean {mk:.2f} sd {sk:.2f} min {min(ks)} max {max(ks)}; seed-1 rank among draws by rho: {sorted(rs).index(rs[1]) + 1}/40")
        res[rn + "|recut40"] = dict(m=m, sd=sd, mk=mk, sk=sk, min=min(rs), max=max(rs), kmin=min(ks), kmax=max(ks))
    P("\n## syllabifier port check: " + " ".join("-".join(syllabify(w)) for w in ("principio", "creavit", "terram", "spiritus")))
    P("\n## Voynich (paragraph loci, [a-z]+ words, lines as units; T097 units A 11,232 B 23,039; T104 lines A 1,514 B 2,439)")
    for braces in ("delete", "keep"):
        v = zl(braces)
        for LG in "AB":
            lines = v[LG]; nw = sum(map(len, lines))
            for rn, rk in (("ordinal", rank_ordinal), ("average", rank_avg)):
                r, k = rho(lines, rk); res[f"voy{LG} braces={braces} {rn}"] = (r, k, nw, len(lines))
                P(f"Voynich {LG} braces={braces} {rn}: words {nw} lines {len(lines)} rho {f2(r)} ({r:.4f}) cells {k}")
    (OUT / "reviewed.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (OUT / "reviewed.json").write_text(json.dumps(res, sort_keys=True, indent=1), encoding="utf-8")
    print("\n".join(L))
main()
