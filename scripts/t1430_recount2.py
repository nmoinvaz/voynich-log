#!/usr/bin/env python3
"""T1430 second pass after reading the reviewed loader's conventions.
usage: t1430_recount2.py ZL3b-n.txt OUTDIR"""
import sys, re, math, random

SC13 = (4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256)
SC7 = (4, 8, 16, 32, 64, 128, 256)
TOKRE = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def words(path, brace):
    lang = {}
    out = {"A": [], "B": []}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m or lang.get(m[1]) not in out:
            continue
        t = m[3]
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t).replace("<->", ".")
        if brace == "keep":
            t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        else:
            t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t)
        t = t.replace(",", ".")
        out[lang[m[1]]] += [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
    return out


def dfa(x, scales):
    m = sum(x) / len(x)
    y = []
    c = 0.0
    for v in x:
        c += v - m
        y.append(c)
    lx, ly = [], []
    for s in scales:
        tm = (s - 1) / 2
        stt = sum((t - tm) ** 2 for t in range(s))
        tot = 0.0
        nw = 0
        for i in range(0, len(y) - s + 1, s):
            seg = y[i:i + s]
            ym = sum(seg) / s
            b = sum((t - tm) * (v - ym) for t, v in enumerate(seg)) / stt
            tot += sum((v - ym - b * (t - tm)) ** 2 for t, v in enumerate(seg)) / s
            nw += 1
        lx.append(math.log(s))
        ly.append(0.5 * math.log(tot / nw))
    mx_, my = sum(lx) / len(lx), sum(ly) / len(ly)
    return sum((a - mx_) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx_) ** 2 for a in lx)


def glen(w):
    return len(TOKRE.findall(w))


def main():
    path, out = sys.argv[1], sys.argv[2]
    lines = ["brace,scales,nA,nB,alphaA,alphaB,shuf1_seed1,shuf_mean400,shuf_sd400"]
    for brace in ("delete", "keep"):
        w = words(path, brace)
        xa = [glen(v) for v in w["A"]]
        xb = [glen(v) for v in w["B"]]
        for name, sc in (("13", SC13), ("7", SC7)):
            s1 = xa[:]
            random.Random(1).shuffle(s1)
            rng = random.Random(1430)
            vals = []
            s2 = xa[:]
            for _ in range(400):
                rng.shuffle(s2)
                vals.append(dfa(s2, sc))
            mu = sum(vals) / 400
            sd = math.sqrt(sum((v - mu) ** 2 for v in vals) / 399)
            lines.append("%s,%s,%d,%d,%.4f,%.4f,%.4f,%.5f,%.5f" % (
                brace, name, len(xa), len(xb), dfa(xa, sc), dfa(xb, sc), dfa(s1, sc), mu, sd))
    open(out + "/pass2.csv", "w").write("\n".join(lines) + "\n")


main()
