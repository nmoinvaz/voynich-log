"""T463b (exploratory, chosen after seeing t463_slots results): does Zattera's reading filter explain the gap?
Keep only tokens that ZL3b, GC2a (rendered to EVA, T442b pooled table) and IT2a read identically, on loci where all three
have the same token count. A concordance keeps tokens every reader agrees on. Score them with the T463 classifier,
against the same loci's tokens in each file unfiltered. GC's table was learned on ZL and IT2a, so agreement with them
is inflated by construction; the IT2a-ZL pair alone is the cleaner row.
Usage: t463b_agree.py REPO BIBLES WORK DL OUT
"""
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t463_slots as T  # noqa: E402


def loci_tokens(path):
    out = {}
    import re
    for raw in open(path, encoding="utf-8"):
        m = T.LOCUS.match(raw.rstrip("\n"))
        if m: out[(m[1], m[2])] = [w for w in T.locus_tokens(m[5]) if w]
    return out


def main():
    dl, out = Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    L = {"ZL3b": loci_tokens(dl / "ivtff/ZL3b-n.txt"), "IT2a": loci_tokens(dl / "ivtff/IT2a-n.txt"),
         "GC2a": loci_tokens(Path("/tmp/t463_gc_eva.txt"))}
    md = ["# T463b (exploratory): tokens every reader agrees on\n", T.HEAD.replace("| Text", "| Set")]
    def row(name, toks):
        c = Counter(s for s in map(T.eva_to_slot, toks) if s); md.append(T.fmt_row(name, T.stats(c)))
    for names in (("ZL3b", "IT2a"), ("ZL3b", "IT2a", "GC2a")):
        keys = [k for k in L[names[0]] if all(k in L[n] and len(L[n][k]) == len(L[names[0]][k]) for n in names)]
        allt = {n: [w for k in keys for w in L[n][k]] for n in names}
        agree = [w for k in keys for i, w in enumerate(L[names[0]][k]) if all(L[n][k][i] == w for n in names)]
        tag = "+".join(names)
        md.append(f"| (loci with equal token count in {tag}: {len(keys):,}; tokens {len(allt[names[0]]):,}; all read alike {len(agree):,}) | | | | | | | | | |")
        for n in names: row(f"{n}, those loci, unfiltered", allt[n])
        row(f"{tag}, agreed tokens only", agree)
    (out / "t463b_agree.md").write_text("\n".join(md) + "\n"); print("\n".join(md))


if __name__ == "__main__":
    main()
