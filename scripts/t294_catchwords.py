"""T294: catchword scan. Do words at the foot of a page (last line, labels) match the first words of the next page or quire more than other pages' first words?
Usage: t294_catchwords.py REPO"""
import random, re, sys
from collections import defaultdict
from pathlib import Path

def loci(repo):
    out, hdr, order = defaultdict(list), {}, []
    for raw in open(repo / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h: hdr[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])); order.append(h[1]); continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[5]); t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        ws = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if ws: out[m[1]].append((m[4], ws))
    return out, hdr, order

def one_edit(a, b):
    if a == b: return True
    if abs(len(a) - len(b)) > 1: return False
    if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
    s, l = (a, b) if len(a) < len(b) else (b, a)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))

if __name__ == "__main__":
    repo = Path(sys.argv[1]); L, H, order = loci(repo); pages = [p for p in order if L.get(p)]
    first = {p: [w for t, ws in L[p] if t.startswith("P") for w in ws][:3] for p in pages}
    foot = {}
    for p in pages:
        par = [ws for t, ws in L[p] if t.startswith("P")]; lab = [w for t, ws in L[p] if t.startswith("L") for w in ws]
        foot[p] = (par[-1][-3:] if par else []) + lab
    nxt = {p: pages[i + 1] for i, p in enumerate(pages[:-1])}
    qend = {p for p in pages[:-1] if H[p].get("Q") != H[nxt[p]].get("Q")}
    def hits(p, q, f=one_edit, minlen=4): return [(a, b) for a in foot[p] for b in first[q] if len(a) >= minlen and len(b) >= minlen and f(a, b)]
    print("## T294: catchword scan (foot of page = last 3 words of the last paragraph line + all labels; first = first 3 paragraph words; words >= 4 glyph letters)\n")
    print("| Pair | Pages | Exact matches | Rate | One-edit matches | Rate |\n|---|---:|---:|---:|---:|---:|")
    rnd = random.Random(1); rows = {}
    for name, sel, tgt in (("page -> next page", [p for p in nxt], lambda p: nxt[p]), ("quire end -> next quire start", sorted(qend, key=pages.index), lambda p: nxt[p])):
        ex = [hits(p, tgt(p), lambda a, b: a == b) for p in sel]; oe = [hits(p, tgt(p)) for p in sel]
        rows[name] = (sum(bool(x) for x in ex), sum(bool(x) for x in oe), len(sel))
        print(f"| {name} | {len(sel)} | {rows[name][0]} | {rows[name][0] / len(sel):.1%} | {rows[name][1]} | {rows[name][1] / len(sel):.1%} |")
    ex = oe = n = 0
    for p in nxt:
        for _ in range(20):
            q = rnd.choice(pages)
            if q in (p, nxt[p]): continue
            ex += bool(hits(p, q, lambda a, b: a == b)); oe += bool(hits(p, q)); n += 1
    print(f"| page -> random other page (chance) | {n} | {ex} | {ex / n:.1%} | {oe} | {oe / n:.1%} |")
    print("\nQuire ends with any match:\n")
    for p in sorted(qend, key=pages.index):
        hm = hits(p, nxt[p])
        print(f"- {p} (quire {H[p].get('Q')}) -> {nxt[p]} (quire {H[nxt[p]].get('Q')}): foot {' '.join(foot[p][:8])} | first {' '.join(first[nxt[p]])}" + (f" | MATCH {hm}" if hm else ""))
