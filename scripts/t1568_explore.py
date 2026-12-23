"""T1568 exploratory, after the results were seen. Usage: t1568_explore.py DL REPO LOGREPO OUTDIR"""
import pathlib, sys

src = pathlib.Path(__file__).with_name("t1568_conv.py").read_text()
exec(src.split('res = {"texts": {}}')[0])

ch = sample(chant_rows(), 1)
parsed = [parse(v) for v in ch]
words = [len(p) for p in parsed]
out = {"sung words": sum(words), "chants under 8 sung words": sum(w < 8 for w in words),
       "fewest sung words": min(words), "pitch 8 in sample (dropped)": sum(v.count("8") for v in ch),
       "77 page breaks in sample (in neither break set)": sum(v.count("77") for v in ch)}
# keep pitch 8
src_parse = src[src.index("def parse(v):"):src.index("def chant_pages")].replace("WXYZ0128]", "WXYZ012]")
src_parse = src_parse.replace('r" [PSBG] |[9a-sA-S]+|-+"', 'r" [PSBG] |[89a-sA-S]+|-+"')
exec(src_parse)
parsed8 = [parse(v) for v in ch]
for lv in ("word", "syllable", "neume"):
    d = measure(chant_pages(parsed8, lv), False)
    out["pitch 8 kept, " + lv] = {"units": d["units"], "excess": round(d["excess_code"], 4),
                                  "R": round(d["R_code"], 4), "staff": round(d["staff"]["share_code"], 2),
                                  "bar": round(d["bar"]["share_code"], 2)}
json.dump(out, open(OUT + "/explore.json", "w"), indent=1)
print(json.dumps(out, indent=1))
