"""T1685 exploratory: CREMMA Latin calibration as described in T1630's plan.
Usage: t1685_cremma.py CREMMA_DATA_DIR OUT_DIR"""
import importlib.util, os, sys, unicodedata
import xml.etree.ElementTree as ET

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("rc", os.path.join(here, "t1685_recount.py"))
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)

data, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
ALTO = "{http://www.loc.gov/standards/alto/ns-v4#}"
pages = []
for ms in sorted(os.listdir(data)):
    d = os.path.join(data, ms)
    if not os.path.isdir(d):
        continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".xml") or fn.endswith(".chocomufin.xml"):
            continue
        root = ET.parse(os.path.join(d, fn)).getroot()
        tags = {t.get("ID"): t.get("LABEL") for t in root.iter(ALTO + "OtherTag")}
        full, n_lines = [], 0
        for tb in root.iter(ALTO + "TextBlock"):
            if tags.get(tb.get("TAGREFS")) != "MainZone":
                continue
            ls = []
            for tl in tb.iter(ALTO + "TextLine"):
                if tags.get(tl.get("TAGREFS")) != "DefaultLine":
                    continue
                cs = [s.get("CONTENT") or "" for s in tl.iter(ALTO + "String")]
                txt = unicodedata.normalize("NFC", " ".join(cs))
                ls.append({"g": sum(1 for c in txt if not c.isspace()), "w": len(txt.split()), "u": 0})
            n_lines += len(ls)
            full.extend(ls[:-1])
        pages.append({"id": ms + "/" + fn, "ms": ms, "par": [None] * n_lines, "full": full})
elig = [p for p in pages if len(p["par"]) >= 10 and len(p["full"]) >= 6]
obs = {}
rows = ["pages\t%d\nmanuscripts\t%d\nlines\t%d" % (len(elig), len({p['ms'] for p in elig}), sum(len(p['full']) for p in elig))]
for k in "gw":
    obs[k] = rc.obs_means(elig, k)[:2]
cnt = rc.null_counts(elig, "gw", obs, 1630)
for k, nm in (("g", "glyphs"), ("w", "words")):
    c = cnt[k]
    rows.append("%s\tlast3 %+.2f p_hi %.4f\tfirst3 %+.2f p_hi %.4f" % (nm, obs[k][0], (1 + c[0]) / 10001, obs[k][1], (1 + c[2]) / 10001))
ms_rows = []
for ms in sorted({p["ms"] for p in elig}):
    ps = [p for p in elig if p["ms"] == ms]
    ms_rows.append((ms, len(ps), rc.obs_means(ps, "g")[0]))
rows.append("per-manuscript last3 glyphs: min %+.2f (%s) max %+.2f (%s)" % (min(r[2] for r in ms_rows), min(ms_rows, key=lambda r: r[2])[0], max(r[2] for r in ms_rows), max(ms_rows, key=lambda r: r[2])[0]))
rows += ["%s\t%d\t%+.2f" % r for r in ms_rows]
with open(os.path.join(out, "cremma.tsv"), "w") as f:
    f.write("\n".join(rows) + "\n")
print("\n".join(rows))
