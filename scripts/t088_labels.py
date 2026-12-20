"""T088: share of label tokens whose word occurs in paragraph text vs the same share for paragraph tokens (leave-one-page-out).
Usage: t088_labels.py REPO BIBLES WORK DL"""
import random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); labels = []
    for raw in open(vx.REPO / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?L\w?>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
        t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t).replace(",", ".")
        labels += [(m[1], w) for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
    bypage = defaultdict(Counter); tot = Counter()
    for r in vx.lines():
        for w in r["words"]: bypage[r["page"]][w] += 1; tot[w] += 1
    def elsewhere(page, w): return tot[w] - bypage[page][w] > 0
    lab = sum(elsewhere(p, w) for p, w in labels) / len(labels)
    para = [(r["page"], w) for r in vx.lines() for w in r["words"]]; samp = random.Random(0).sample(para, 5000)
    pr = sum(elsewhere(p, w) for p, w in samp) / len(samp)
    sing = sum(1 for p, w in labels if len(w) <= 3) / len(labels)
    print(f"| Tokens | Count | Found in paragraph text of other pages |\n|---|---:|---:|\n| Label words | {len(labels):,} | {lab:.1%} |\n| Paragraph words (sample) | {len(samp):,} | {pr:.1%} |")
    print(f"label tokens of 1-3 glyph letters: {sing:.0%}; commonest labels: " + ", ".join(f"{w} {c}" for w, c in Counter(w for _, w in labels).most_common(8)))
