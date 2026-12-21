import sys, collections
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t418/scripts")
from pathlib import Path
from t328_gap_junction import lines
from t413d_page_head import heads
from anomaly_map import headers
repo = Path(".").resolve(); H = headers(repo)
for f in ("ZL3b-n.txt", "IT2a-n.txt"):
    L = lines(repo / "voynich_20261028/data" / f)
    for lg in "AB":
        LL = [l for l in L if l[0] == lg]
        Hd, body = heads(LL)
        # pages with a first paragraph of 2+ lines
        pages = sorted({l[1] for l in LL})
        sec = collections.Counter(H[p]["I"] for p in pages)
        sec2 = collections.Counter(H[p]["I"] for p in Hd)
        nheads = collections.Counter(H[p]["I"] for p in Hd for _ in Hd[p])
        print(f, lg, "pages", len(pages), dict(sec), "2+heads pages", dict(sec2), "heads", dict(nheads))
        # leaves with both sides
        leaf = collections.defaultdict(set)
        for p in pages:
            leaf[p.rstrip("0123456789")[:-1]].add(p.rstrip("0123456789")[-1])
        print("  leaves both sides", sum(len(v) == 2 for v in leaf.values()), "of", len(leaf))
