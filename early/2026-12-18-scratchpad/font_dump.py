import sys
from fontTools.ttLib import TTFont
f = TTFont(sys.argv[1]); cmap = f.getBestCmap(); hm = f["hmtx"].metrics; upm = f["head"].unitsPerEm
print("unitsPerEm", upm, "glyphs", len(f.getGlyphOrder()), "kern" in f, "GPOS" in f, "GSUB" in f)
for ch in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ":
    g = cmap.get(ord(ch)); 
    if g: print(ch, g, hm[g][0], hm[g][1])
