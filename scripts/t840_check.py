"""Cross-check word counts one locus at a time with the original reader."""
from collections import Counter
import csv
from io import StringIO
from pathlib import Path
import re
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t409_label_closers as original
from t840_gate import OUT, require, save


def separate(path):
    result = {}
    for line in path.read_text().splitlines():
        m = original.LOC.match(line)
        if not m or m[3] != "L":
            continue
        key = m[1], int(m[2])
        require(key not in result, "duplicate")
        with patch.object(original, "open", return_value=StringIO(line), create=True):
            n = len(original.words("one locus"))
        # Strip markup and boundaries without imposing the word length filter.
        clean = re.sub(r"<!.*?>", "", m[4])
        clean = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", clean)
        stream = re.sub(r"<[^>]*>|[.,{}]", "", clean)
        result[key] = n, stream
    return result


def verify(repo):
    z, t = [separate(repo / "voynich_20261028/data" / (rd+"-n.txt"))
            for rd in ("ZL3b", "IT2a")]
    with (OUT / "loci.csv").open() as f:
        rows = {(r["page"], int(r["number"])):r for r in csv.DictReader(f) if r["scope"]=="T409"}
    require(rows.keys() == z.keys() | t.keys(), "key set")
    pages = Counter()
    for k, r in rows.items():
        a, s = z.get(k, (0, None))
        b, u = t.get(k, (0, None))
        require((a, b) == (int(r["ZL_kept"]), int(r["IT_kept"])), "locus counts")
        if None in (s, u):
            expected = "missing"
            pages[k[0], "ZL" if s is not None else "IT"] += 1
        elif not all(v.isascii() and v.isalpha() and v.islower() for v in (s, u)):
            expected = "unreadable"
        else:
            expected = "identical" if s == u else "different"
        require(expected == r["class"], "stream class")
    data = []
    for (page, side), keys in sorted(pages.items()):
        present = z if side == "ZL" else t
        words = sum(present[k][0] for k in z.keys() ^ t.keys() if k[0] == page and k in present)
        data.append([page, side, keys, words])
    save("missing", "page present_in keys eligible", data)
    print(len(rows), "loci checked", data)


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
