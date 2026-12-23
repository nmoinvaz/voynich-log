"""T1685 exploratory: which ZL3b glyph-unit reading gives T1630's logged -3.27 on the other-pages set.
Usage: t1685_zlunits.py DL"""
import os, re, sys
sys.argv = [sys.argv[0], sys.argv[1], "/dev/null", "none"]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "t1685_recount.py")).read()
src = src.replace("\nmain()\n", "\n")
ns = {}
exec(compile(src, "t1685_recount", "exec"), ns)
load, sets, GLYPH = ns["load"], ns["sets"], ns["GLYPH"]
DL = sys.argv[1]
pages = load(os.path.join(DL, "ivtff", "ZL3b-n.txt"), True)
raw = {}
with open(os.path.join(DL, "ivtff", "ZL3b-n.txt"), encoding="utf-8") as f:
    for ln, line in enumerate(f, 1):
        m = ns["LOCUS"].match(line.rstrip("\n"))
        if m:
            raw[ln] = m.group(5)

def units_gen(t, skip_nonglyph_breaks):
    n = i = 0
    t = t.replace(".", " ")
    while i < len(t):
        if t[i : i + 3] in ("cth", "ckh", "cph", "cfh"):
            i += 3; n += 1
        elif t[i : i + 2] in ("ch", "sh"):
            i += 2; n += 1
        elif t[i] in GLYPH:
            i += 1; n += 1
        else:
            i += 1
    return n

def variant(name, f):
    dec, oth = sets(pages)
    out = []
    for ps in (dec, oth):
        s = 0
        for p in ps:
            v = [f(x) for x in p["full"]]
            n = len(v); l = sum(v[-3:])
            s += l / 3 - (sum(v) - l) / (n - 3)
        out.append(s / len(ps))
    print("%-34s recipe %.2f other %.2f" % (name, *out))

variant("as run (word split, braces off)", lambda x: x["u"])
variant("braces kept in text", lambda x: units_gen(re.sub(r"<[^>]*>", "", re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", raw[x["ln"]])).replace(",", "."), 0))
variant("apostrophes kept as blockers", lambda x: units_gen(x["text"].replace("'", "'"), 0))
variant("units across word breaks", lambda x: units_gen(x["text"].replace(".", ""), 0))
variant("comma not a break (joined)", lambda x: units_gen(re.sub(r"<[^>]*>", "", re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", raw[x["ln"]])).replace("{", "").replace("}", "").replace(",", ""), 0))
