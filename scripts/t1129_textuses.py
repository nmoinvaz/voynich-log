"""T1129: recount F491's text uses of ar, dy, al in ZL, which T435's script does not produce. Usage: t1129_textuses.py ZL OUT.md"""
import collections, re, sys

para, other = collections.Counter(), collections.Counter()
for raw in open(sys.argv[1], encoding="utf-8"):
    m = re.match(r"<f\d+[rv]\d?\.\d+,[@+*=~&]?([A-Z][a-z0-9]?)>\s*(.*)", raw)
    if not m or m[1] == "Lz": continue
    t = re.sub(r"<[^>]*>", "", m[2]); t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t); t = re.sub(r"\{([^}]*)\}", r"\1", t)
    ws = [w for w in re.split(r"[.,]", t) if re.fullmatch(r"[a-z]+", w)]
    other.update(ws)
    if m[1][0] == "P": para.update(ws)
md = ["| Word | F491 | Paragraph loci | All loci but Lz |", "|---|---:|---:|---:|"]
md += [f"| {w} | {n} | {para[w]} | {other[w]} |" for w, n in (("ar", 316), ("dy", 236), ("al", 212))]
open(sys.argv[2], "w").write("\n".join(md) + "\n"); print("\n".join(md))
