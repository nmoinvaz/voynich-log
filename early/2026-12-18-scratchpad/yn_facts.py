import sys, re, collections
from pathlib import Path
L = sys.argv[1]; sys.argv = ['x', '.', f'{L}/dl/bible', f'{L}/scripts', f'{L}/dl']; sys.path.insert(0, f'{L}/scripts')
from t328_gap_junction import lines
from t227_228 import bible_u
G = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
CLOSE = set("ynrlmsg")
for src in ("ZL3b-n", "IT2a-n"):
    LL = lines(Path(f"voynich_20261028/data/{src}.txt"))
    for lg in "AB":
        Ls = [l for l in LL if l[0] == lg]; ws = [tuple(w) for l in Ls for w in l[2]]; w2 = [w for w in ws if len(w) >= 2]
        print(f"===== {src} {lg}: {len(ws)} words")
        if src == "ZL3b-n":
            for g in ("i", "a", "o", "e", "d"):
                nx = collections.Counter(w[k + 1] for w in w2 for k in range(len(w) - 1) if w[k] == g); t = sum(nx.values())
                print(f"  after {g}:", ", ".join(f"{x} {c/t:.0%}" for x, c in nx.most_common(7)))
        tot = collections.Counter(g for w in w2 for g in w); fin = collections.Counter(w[-1] for w in w2)
        print("  final share of glyph:", ", ".join(f"{g} {fin[g]/tot[g]:.0%}" for g in ("y", "n", "m", "g", "s", "r", "l", "o", "a", "i", "e", "d") if tot[g]))
        print(f"  words ending in y/n/r/l/m/s/g: {sum(fin[g] for g in CLOSE)/len(w2):.1%}")
        # line position
        pos = {k: collections.Counter() for k in ("first", "middle", "last")}
        for l in Ls:
            W = l[2]
            for k, w in enumerate(W):
                p = "first" if k == 0 else "last" if k == len(W) - 1 else "middle"; pos[p][w[-1] if w[-1] in "ynlrm" else "other"] += 1
        print("  ending by place in line:", " | ".join(p + " " + ", ".join(f"{g} {c[g]/sum(c.values()):.0%}" for g in "ynlrm") for p, c in pos.items()))
        # initial y
        yi = [(k, l) for l in Ls for k, w in enumerate(l[2]) if w[0] == "y" and len(w) >= 2]
        allfirst = sum(1 for l in Ls for k, w in enumerate(l[2]) if k == 0) / len(ws)
        print(f"  y-first words: {len(yi)}; line-first share {sum(k == 0 for k, _ in yi)/len(yi):.0%} (all words {allfirst:.0%}); paragraph-first-line share {sum(l[4] for _, l in yi)/len(yi):.0%} (all {sum(l[4]*len(l[2]) for l in Ls)/len(ws):.0%})")
        for st in ("y", "o", "qo"):
            nx = collections.Counter(w[len(st)] for w in ws if "".join(w[:len(st)]) == st and len(w) > len(st)); t = sum(nx.values())
            print(f"  after word-first {st}:", ", ".join(f"{x} {c/t:.0%}" for x, c in nx.most_common(6)))
# uncertain spaces (raw ZL, paragraph lines)
txt = Path("voynich_20261028/data/ZL3b-n.txt").read_text(errors="replace"); cnt = collections.Counter()
lang = None
for raw in txt.splitlines():
    m = re.match(r"<(f\w+)>\s+<!.*?\$L=(\w)", raw)
    if raw.startswith("<f") and "$L=" in raw: lang = re.search(r"\$L=(\w)", raw).group(1)
    m = re.match(r"<f\w+\.\d+,[@+=*]P\w*>\s*(.*)", raw)
    if not m: continue
    s = re.sub(r"<!.*?>", "", m.group(1)); s = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", s); s = s.replace("<->", ".").replace("{", "").replace("}", ""); s = re.sub(r"<[^>]*>", "", s)
    toks = re.split(r"([.,])", s)
    for k in range(0, len(toks) - 2, 2):
        a, sep, b = toks[k], toks[k + 1], toks[k + 2]
        if not re.fullmatch(r"[a-z]+", a) or not re.fullmatch(r"[a-z]+", b): continue
        last = G.findall(a)[-1]; cls = "closer" if last in CLOSE else "o" if last == "o" else "other"
        cnt[(cls, sep)] += 1
print("===== ZL paragraph text, uncertain space (,) after a word, by its last glyph")
for cls in ("closer", "o", "other"):
    t = cnt[(cls, ".")] + cnt[(cls, ",")]; print(f"  {cls}: {cnt[(cls, ',')]}/{t} = {cnt[(cls, ',')]/max(t,1):.1%}")
lat = [w.lower() for w in bible_u(Path(f"{L}/dl/bible"), "Latin")]; lat = [re.sub(r"[^a-z]", "", w) for w in lat]; lat = [w for w in lat if len(w) >= 2]
us = sum(w.endswith("us") for w in lat); con = sum(w.startswith(("con", "com", "cum")) for w in lat)
print(f"===== Latin Bible: ends -us {us/len(lat):.1%}, starts con-/com-/cum- {con/len(lat):.1%}; con share of the two {con/(con+us):.0%}")
