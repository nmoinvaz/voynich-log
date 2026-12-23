import hashlib, math, random, re, statistics, struct, sys
from collections import defaultdict
from pathlib import Path

LET = "abcdefghijklmnopqrstuvxyz"
IDX = {c: i for i, c in enumerate(LET)}
SPLIT = re.compile(r"^(.*?)([ao]?i*[nrlmsg]|y)$")
N = 1000


def font_widths(path):
    d = path.read_bytes()
    assert hashlib.sha256(d).hexdigest().startswith("80862a77")
    tabs = {}
    for i in range(struct.unpack(">H", d[4:6])[0]):
        tag, _, off, ln = struct.unpack(">4sIII", d[12 + 16 * i:28 + 16 * i])
        tabs[tag.decode()] = off
    nh = struct.unpack(">H", d[tabs["hhea"] + 34:tabs["hhea"] + 36])[0]
    adv = [struct.unpack(">H", d[tabs["hmtx"] + 4 * i:tabs["hmtx"] + 4 * i + 2])[0] for i in range(nh)]
    c = tabs["cmap"]
    maps = {}
    for i in range(struct.unpack(">H", d[c + 2:c + 4])[0]):
        pid, eid, off = struct.unpack(">HHI", d[c + 4 + 8 * i:c + 12 + 8 * i])
        s = c + off
        fmt = struct.unpack(">H", d[s:s + 2])[0]
        m = {}
        u = lambda o: struct.unpack(">H", d[o:o + 2])[0]
        if fmt == 0:
            m = {k: d[s + 6 + k] for k in range(256)}
        elif fmt == 6:
            first, cnt = u(s + 6), u(s + 8)
            m = {first + k: u(s + 10 + 2 * k) for k in range(cnt)}
        elif fmt == 4:
            sc = u(s + 6) // 2
            for j in range(sc):
                end, start = u(s + 14 + 2 * j), u(s + 16 + 2 * sc + 2 * j)
                delta, ro_at = u(s + 16 + 4 * sc + 2 * j), s + 16 + 6 * sc + 2 * j
                ro = u(ro_at)
                for k in range(start, min(end, 0xFFFE) + 1):
                    g = u(ro_at + ro + 2 * (k - start)) if ro else k
                    m[k] = (g + delta) & 0xFFFF if (not ro or g) else 0
        maps[fmt] = m
    m = next(maps[f] for f in (4, 6, 0) if f in maps)
    out = []
    for ch in LET:
        g = m.get(ord(ch)) or m.get(0xF000 + ord(ch))
        assert g, ch
        out.append(adv[min(g, nh - 1)])
    return out


def tokens(path, braces):
    page = None
    out = []
    for line in path.read_text(encoding="latin-1").splitlines():
        if line.startswith("#"):
            continue
        h = re.match(r"^<(f[^.>]+)>", line)
        if h:
            page = h.group(1)
            continue
        m = re.match(r"^<(f[^.>]+)\.[^,>]+,[@+*=&~/!]P[^>]*>\s*(.*)$", line)
        if not m:
            continue
        t = re.sub(r"<![^>]*>", "", m.group(2))
        t = re.sub(r"<[-~]>", ".", t)
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = re.sub(r"\{[^}]*\}", "", t) if braces == "delete" else t.replace("{", "").replace("}", "")
        for w in re.split(r"[.,\s]+", t):
            if not w or any(c not in IDX for c in w):
                continue
            s = SPLIT.match(w)
            if s and s.group(1):
                out.append((page, s.group(1), s.group(2)))
    return out


def vec(s):
    v = [0] * 25
    for c in s:
        v[IDX[c]] += 1
    return v


class Stats:
    """integer quadratic forms over letter counts, so each width table costs one 25x25 pass"""

    def __init__(self, toks):
        self.n = len(toks)
        cache = {}
        groups = defaultdict(list)
        for p, b, c in toks:
            for s in (b, c):
                if s not in cache:
                    cache[s] = [(i, v) for i, v in enumerate(vec(s)) if v]
            groups[(p, b[-1])].append((cache[b], cache[c]))
        z = lambda: [[0] * 25 for _ in range(25)]
        raw = [z(), z(), z()]
        tot = [[0] * 25, [0] * 25]
        within = [[0.0] * 25 for _ in range(25)]
        for g in groups.values():
            sb, sc, cross = [0] * 25, [0] * 25, defaultdict(int)
            for b, c in g:
                for i, v in b:
                    sb[i] += v
                    for j, u in b:
                        raw[0][i][j] += v * u
                    for j, u in c:
                        raw[2][i][j] += v * u
                        cross[(i, j)] += v * u
                for i, v in c:
                    sc[i] += v
                    for j, u in c:
                        raw[1][i][j] += v * u
            for (i, j), v in cross.items():
                within[i][j] += v
            m = len(g)
            for i in range(25):
                tot[0][i] += sb[i]
                tot[1][i] += sc[i]
                if sb[i]:
                    for j in range(25):
                        within[i][j] -= sb[i] * sc[j] / m
        n = self.n
        self.xx = [[n * raw[0][i][j] - tot[0][i] * tot[0][j] for j in range(25)] for i in range(25)]
        self.yy = [[n * raw[1][i][j] - tot[1][i] * tot[1][j] for j in range(25)] for i in range(25)]
        self.xy = [[n * raw[2][i][j] - tot[0][i] * tot[1][j] for j in range(25)] for i in range(25)]
        self.within = within

    def rd(self, w):
        q = lambda a, l, r: sum(l[i] * sum(x * y for x, y in zip(a[i], r)) for i in range(25))
        den = math.sqrt(q(self.xx, w, w) * q(self.yy, w, w))
        return q(self.xy, w, w) / den, self.n * q(self.within, w, w) / den


def tables(w, rng):
    for _ in range(N):
        t = w[:]
        rng.shuffle(t)
        yield t


def med_se(vals, rng):
    return statistics.pstdev([statistics.median(rng.choices(vals, k=len(vals))) for _ in range(500)])


def score(toks, w, tabs):
    s = Stats(toks)
    r, d = s.rd(w)
    null = [s.rd(t) for t in tabs]
    out = {"tokens": s.n, "r": r, "D": d, "r_count": s.rd([1] * 25)[0], "D_count": s.rd([1] * 25)[1]}
    for k, i, real in (("r", 0, r), ("D", 1, d)):
        vals = [x[i] for x in null]
        out[k + "_med"] = statistics.median(vals)
        out[k + "_med_se"] = med_se(vals, random.Random(7))
        out[k + "_p"] = sum(v <= real for v in vals) / len(vals)
    return out


def plant(toks, w, seed):
    rng = random.Random(seed)
    width = lambda s: sum(w[IDX[c]] for c in s)
    pages, strata = defaultdict(list), defaultdict(list)
    for i, (p, b, c) in enumerate(toks):
        pages[p].append(width(b) + width(c))
        strata[(p, b[-1])].append(i)
    mean = {p: sum(v) / len(v) for p, v in pages.items()}
    out = list(toks)
    for key, ids in strata.items():
        pool = [toks[i][2] for i in ids]
        rng.shuffle(pool)
        for i in ids:
            p, b, _ = toks[i]
            cands = [rng.choice(pool), rng.choice(pool)]
            out[i] = (p, b, min(cands, key=lambda c: abs(width(b) + width(c) - mean[p])))
    return out


def main(dl, outpath):
    dl = Path(dl)
    w = font_widths(dl / "fonts" / "EVA2.ttf")
    lines = ["width\t" + " ".join(f"{c}={v}" for c, v in zip(LET, w)),
             f"qokeedy\t{sum(w[IDX[c]] for c in 'qokeedy')}",
             f"in_520_610\t{sum(520 <= v <= 610 for v in w)}"]
    keys = ("tokens", "r", "r_med", "r_med_se", "r_p", "r_count", "D", "D_med", "D_med_se", "D_p", "D_count")
    lines.append("\t".join(("variant", "text") + keys))
    for braces in ("keep", "delete"):
        rng = random.Random(1483)
        tabs = list(tables(w, rng))
        zl = tokens(dl / "ivtff" / "ZL3b-n.txt", braces)
        texts = [("ZL", zl, tabs), ("IT2a", tokens(dl / "ivtff" / "IT2a-n.txt", braces), tabs)]
        texts += [(f"plant{s}", plant(zl, w, s), list(tables(w, random.Random(1000 + s)))) for s in range(10)]
        for name, toks, tb in texts:
            res = score(toks, w, tb)
            lines.append("\t".join([braces, name] + [f"{res[k]:.6f}" if k != "tokens" else str(res[k]) for k in keys]))
    Path(outpath).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
