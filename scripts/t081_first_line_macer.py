"""T081: first-line page-unique share: Macer control, Voynich herbal vs non-herbal pages. Usage: t081_first_line_macer.py REPO BIBLES WORK DL"""
import re, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t078_first_line import ratio  # noqa: E402

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); mac = defaultdict(list)
    for i, line in enumerate(open(vx.REPO / "research/2026-11-18-opcheor-paralleles/latin/vers.tsv", encoding="utf-8")):
        if i:
            f = line.rstrip("\n").split("\t"); mac[f[0]].append(re.findall(r"[a-z]+", f[-1].casefold().replace("j", "i").replace("v", "u")))
    macer = [v for v in mac.values() if len(v) >= 2]
    allpg = defaultdict(list)
    for r in vx.lines(): allpg[r["page"]].append(r["words"])
    num = lambda k: int(re.match(r"f(\d+)", k)[1])
    herbal = [v for k, v in allpg.items() if num(k) <= 57 and len(v) >= 2]; other = [v for k, v in allpg.items() if num(k) > 57 and len(v) >= 2]
    print("| Text | Pages | First line: page-unique share | Later lines | Ratio |\n|---|---:|---:|---:|---:|")
    for name, p in (("Macer notices (control)", macer), ("Voynich herbal pages f1-f57", herbal), ("Voynich pages f58+", other), ("Voynich, all pages together", herbal + other)):
        a, b = ratio(p); print(f"| {name} | {len(p)} | {a:.1%} | {b:.1%} | {a / b:.2f} |")
