"""Effect of each unstated line rule on the Voynich F. Usage: t1737_unstated.py IVTFF_DIR"""
import random, re, sys
from pathlib import Path
import t1737_count as C


def variant(path, p_all=False, keep_gap=False, keep_odd=False, least=3):
    L = C.load(path)
    gaps = set()
    if keep_gap or keep_odd or p_all:
        raws = [r for r in open(path, encoding="utf-8") if re.match(r"<f\d+[rv]\d?\.\d+,[@+*=~&/!]?P", r)]
        i = 0
        for raw in raws:
            t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", raw.split(None, 1)[1] if len(raw.split(None, 1)) > 1 else "")
            gap = "<->" in t
            t = re.sub(r"<[^>]*>", "", t.replace("<->", "."))
            toks = [x for x in re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".").split() for x in x.split(".") if x]
            words = [x for x in toks if re.fullmatch("[a-z]+", x)]
            if not words:
                continue
            line = L[i]
            i += 1
            assert line["w"] == words
            odd = len(words) != len(toks)
            line["plain"] = (line["p0"] or p_all) and (keep_gap or not gap) and (keep_odd or not odd)
        assert i == len(L)
    tg = []
    for i, line in enumerate(L):
        if not C.full(line) or len(line["w"]) < least:
            continue
        near = [j for j, s in ((i - 1, line), (i + 1, L[i + 1] if i + 1 < len(L) else None))
                if s is not None and 0 <= j < len(L) and L[j]["page"] == line["page"] and not s["start"] and C.full(L[j])]
        if near:
            tg.append((i, near))
    words, pages = [l["w"] for l in L], [l["page"] for l in L]
    rs = [(pages[i], len(words[i][-1]), C.width(words[i]) - len(words[i][-1]),
           sum(C.width(words[j]) for j in near) / len(near)) for i, near in tg]
    F = C.boot(rs, 2, lambda b: -b[0], random.Random(0))[0]
    return len(rs), F


if __name__ == "__main__":
    for ed, f in C.FILES.items():
        for name, kw in (("reviewed", {}), ("all P loci, not P0 only", {"p_all": True}),
                         ("keep lines with a drawing gap", {"keep_gap": True}),
                         ("keep lines with a token outside a-z", {"keep_odd": True}),
                         ("shorter lines allowed (1 word)", {"least": 1})):
            n, F = variant(Path(sys.argv[1]) / f, **kw)
            print(f"{ed}\t{name}\t{n}\t{F:+.3f}")
