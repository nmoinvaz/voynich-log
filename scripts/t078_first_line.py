"""T078: page-unique word share in first line vs later lines: Voynich herbal pages vs Dioscorides chapters.
Usage: t078_first_line.py REPO BIBLES WORK DL"""
import html, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def ratio(pages):
    where = defaultdict(set)
    for i, p in enumerate(pages):
        for l in p:
            for w in l: where[w].add(i)
    f = [0, 0]; o = [0, 0]
    for i, p in enumerate(pages):
        for j, l in enumerate(p):
            u = sum(1 for w in l if where[w] == {i}); t = f if j == 0 else o; t[0] += u; t[1] += len(l)
    return f[0] / f[1], o[0] / o[1]

def dioscorides(dl):
    t = (dl / "dioscorides/dioscorides.xml").read_text(encoding="utf-8").split("<body", 1)[1]
    pages = []
    for ch in re.split(r'<div type="textpart" subtype="chapter"', t)[1:]:
        s = html.unescape(re.sub(r"<[^>]*>", " ", ch.split(">", 1)[1]))
        s = "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")
        w = re.findall(r"[α-ως]+", s)
        if len(w) >= 20: pages.append([w[i:i + 10] for i in range(0, len(w), 10)])
    return pages

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); pg = defaultdict(list)
    for r in vx.lines():
        if int(re.match(r"f(\d+)", r["page"])[1]) <= 57: pg[r["page"]].append(r["words"])
    allpg = defaultdict(list)
    for r in vx.lines(): allpg[r["page"]].append(r["words"])
    herbal = [v for k, v in allpg.items() if int(re.match(r"f(\d+)", k)[1]) <= 57 and len(v) >= 2]
    others = [v for k, v in allpg.items() if int(re.match(r"f(\d+)", k)[1]) > 57]
    d = dioscorides(Path(sys.argv[4]))
    print("| Text | Pages | First line: page-unique share | Later lines | Ratio |\n|---|---:|---:|---:|---:|")
    a, b = ratio(d); print(f"| Dioscorides chapters (control) | {len(d)} | {a:.1%} | {b:.1%} | {a / b:.2f} |")
    # uniqueness judged against all pages, herbal pages scored
    allp = herbal + others; where_ratio = ratio(allp)
    hr = ratio(herbal); print(f"| Voynich herbal pages (vs herbal pages only) | {len(herbal)} | {hr[0]:.1%} | {hr[1]:.1%} | {hr[0] / hr[1]:.2f} |")
