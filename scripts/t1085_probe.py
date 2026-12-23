import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1085_recount as R
DL, TAB = sys.argv[1], sys.argv[2]
for rd in ("FG2a", "CD2a"):
    for pages, types, unread, flags in itertools.product(("rvk", "rv", "all"), ("P", "all"), ("keep", "drop"), ("text", "locus")):
        o = R.opts(pages=pages, types=types, unread=unread, flags=flags)
        lines, paras = R.pipeline(DL, TAB, rd, o)
        s1 = R.summary(paras, o)
        s2 = R.summary(paras, R.opts(npage="any"))
        print(rd, pages, types, unread, flags, len(lines), s1, "any:", s2["paragraphs"], s2["pages"])
