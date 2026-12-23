"""T1448: independent recount of T110 and T116 under the conventions adopted from the reviewed code.

Usage: python -I -B t1448_recount.py DL OUT [--set key=value ...]
DL = folder holding ivtff/ and bible/. Standard library only. Writes OUT/recount.json.
"""
import sys, os, re, math, random, json, ctypes, html, unicodedata
from collections import Counter

OPT = dict(brace="discard", scale="yes", pagebreak="yes", minw=4, words=30000, cap=60000,
           reps=5, perpage=210, minacross=200)

def lower_priority():
    try:
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass

TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")

# ---- Voynich ----
def zl_rows(path):
    lang, out = {}, []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        if OPT["brace"] == "discard":
            t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t)
        else:
            t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        t = t.replace(",", ".")
        words = [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
        if words:
            out.append((m[1], int(m[2]), lang.get(m[1]), words))
    return out

def voynich_pages(rows, L):
    """pages of (brk, glyph tuple); brk '' inside a line and for a page's first word, 'line' for other line starts"""
    pages, last = [], None
    for page, _, lg, words in rows:
        if lg != L:
            continue
        if page != last:
            pages.append([])
            last = page
        first_line = not pages[-1]
        for k, w in enumerate(words):
            pages[-1].append(("line" if (k == 0 and not first_line) else "", tuple(TOK.findall(w))))
    return pages

def lines_of(pages):
    out = []
    for p in pages:
        cur = []
        for b, u in p:
            if b == "line" and cur:
                out.append(cur)
                cur = []
            cur.append(u)
        if cur:
            out.append(cur)
    return out

# ---- measures ----
def H(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())

def edge_info(lines):
    fs, ls = Counter(), Counter()
    for ln in lines:
        if len(ln) < 3:
            continue
        for i, u in enumerate(ln):
            p = "first" if i == 0 else "last" if i == len(ln) - 1 else "mid"
            fs[p, u[0]] += 1
            ls[p, u[-1]] += 1
    out = []
    for j in (fs, ls):
        a, b = Counter(), Counter()
        for (p, s), c in j.items():
            a[p] += c
            b[s] += c
        out.append((H(a) + H(b) - H(j)) / H(b))
    return out  # first, last

def mi(pairs):
    n = len(pairs)
    a = Counter(x for x, _ in pairs)
    b = Counter(y for _, y in pairs)
    ab = Counter(pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())

def pair_excess(pairs):
    ends = [a for a, _ in pairs]
    base = 0
    for s in range(OPT["reps"]):
        st = [b for _, b in pairs]
        random.Random(s).shuffle(st)
        base += mi(list(zip(ends, st)))
    return mi(pairs) - base / OPT["reps"]

def retention(pages, seed):
    wi, ac = [], []
    for p in pages:
        for (b0, u0), (b1, u1) in zip(p, p[1:]):
            if b1 == "line":
                ac.append((u0[-1], u1[0]))
            elif b1 == "":
                wi.append((u0[-1], u1[0]))
    if len(ac) < OPT["minacross"]:
        return None, len(ac), None
    sub = random.Random(seed).sample(wi, min(len(ac), len(wi)))
    ea, ew = pair_excess(ac), pair_excess(sub)
    return ea / ew, len(ac), (ea, ew)

# ---- Bible and wrap ----
def bible(path):
    raw = open(path, encoding="utf-8").read()
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        cur = []
        for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()):
            if unicodedata.category(ch)[0] in "LM":
                cur.append(ch)
            elif cur:
                words.append("".join(cur))
                cur = []
        if cur:
            words.append("".join(cur))
        if len(words) >= OPT["cap"]:
            break
    return words[:OPT["words"]]

def wrap(words, widths, seed):
    rnd = random.Random(seed)
    pages, cur, line, w = [], [], 0, rnd.choice(widths)
    for x in words:
        if line and line + len(x) > w:
            line, w = 0, rnd.choice(widths)
            if OPT["pagebreak"] == "yes" and len(cur) >= OPT["perpage"]:
                pages.append(cur)
                cur = []
            cur.append(("line" if cur else "", tuple(x)))
        else:
            cur.append(("", tuple(x)))
        line += len(x)
    return pages + [cur]

def main():
    args = sys.argv[1:]
    DL, OUT = args[0], args[1]
    i = 2
    while i < len(args):
        if args[i] == "--set":
            k, v = args[i + 1].split("=", 1)
            OPT[k] = int(v) if v.isdigit() else v
            i += 2
        else:
            raise SystemExit("bad arg " + args[i])
    lower_priority()
    os.makedirs(OUT, exist_ok=True)
    rows = zl_rows(os.path.join(DL, "ivtff", "ZL3b-n.txt"))
    res = {"opt": dict(OPT), "voynich": {}, "t110": {}, "t116": {}}
    V = {}
    for L in "AB":
        V[L] = voynich_pages(rows, L)
        ln = lines_of(V[L])
        f, l = edge_info(ln)
        ret, k, ex = retention(V[L], 1)
        res["voynich"][L] = dict(lines=len(ln), words=sum(map(len, ln)), wpl=sum(map(len, ln)) / len(ln),
                                 first=f, last=l, kept=ret, pairs=k, ea=ex[0], ew=ex[1])
    for L in "AB":
        widths = [sum(len(u) for u in l) for l in lines_of(V[L])]
        vm = sum(len(u) for p in V[L] for _, u in p) / sum(len(p) for p in V[L])
        for name in ("Latin", "Italian"):
            ws = bible(os.path.join(DL, "bible", name + ".xml"))
            lm = sum(map(len, ws)) / len(ws)
            wd = [max(OPT["minw"], round(w * lm / vm)) if OPT["scale"] == "yes" else w for w in widths]
            key = f"{name} {L}"
            pg = wrap(ws, wd, 1)
            ln = lines_of(pg)
            f, l = edge_info(ln)
            ret, k, ex = retention(pg, 1)
            res["t110"][key] = dict(lines=len(ln), last=l, first=f, kept=ret, pairs=k, words=len(ws), lm=lm, vm=vm)
            seeds = []
            for s in range(20):
                pg = wrap(ws, wd, s)
                ln = lines_of(pg)
                f, l = edge_info(ln)
                ret, k, ex = retention(pg, s)
                seeds.append(dict(seed=s, lines=len(ln), pairs=k, first=f, last=l, kept=ret))
            res["t116"][key] = seeds
    with open(os.path.join(OUT, "recount.json"), "w", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    for key, r in res["t110"].items():
        ks = sorted(s["kept"] for s in res["t116"][key])
        print(key, "lines", r["lines"], "pairs", r["pairs"], "last %.1f%% first %.1f%% kept %.0f%%" % (100 * r["last"], 100 * r["first"], 100 * r["kept"]),
              "| 20: mean %.0f%% p10 %.0f%% p90 %.0f%%" % (100 * sum(ks) / 20, 100 * ks[2], 100 * ks[17]))
    for L, r in res["voynich"].items():
        print("Voynich", L, r["lines"], "%.1f" % r["wpl"], "first %.1f%% last %.1f%% kept %.0f%% (%d)" % (100 * r["first"], 100 * r["last"], 100 * r["kept"], r["pairs"]))

if __name__ == "__main__":
    main()
