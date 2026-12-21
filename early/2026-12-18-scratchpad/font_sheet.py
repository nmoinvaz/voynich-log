import sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
path, out = sys.argv[1], sys.argv[2]
data = open(path, "rb").read(); face = hb.Face(data); font = hb.Font(face)
tt = TTFont(path); gs = tt.getGlyphSet(); order = tt.getGlyphOrder()
def shape(s):
    buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties(); hb.shape(font, buf, {"liga": True, "kern": True})
    return [(order[i.codepoint], p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]
items = "a o e i y d s l r n m g q k t p f ch sh cth ckh cph cfh in iin ir im dy ey ol or ar al aiin chedy qokeedy".split()
S, cols, cw, rh = 0.06, 6, 150, 150
parts = []
for j, s in enumerate(items):
    x0, y0 = 20 + (j % cols) * cw, 40 + (j // cols) * rh; x = 0; sh = shape(s)
    for g, adv, dx, dy in sh:
        pen = SVGPathPen(gs); gs[g].draw(TransformPen(pen, (S, 0, 0, -S, x0 + (x + dx) * S, y0 + 70 - dy * S))); parts.append(f'<path d="{pen.getCommands()}" fill="black"/>'); x += adv
    w = sum(a for _, a, _, _ in sh)
    parts.append(f'<line x1="{x0}" y1="{y0+70}" x2="{x0 + w*S}" y2="{y0+70}" stroke="red" stroke-width="0.7"/>')
    parts.append(f'<text x="{x0}" y="{y0+100}" font-size="13" font-family="Menlo">{s} {w}</text>')
    print(s, w, [g for g, *_ in sh])
H = 60 + (len(items) // cols + 1) * rh
open(out, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{20 + cols*cw}" height="{H}" viewBox="0 0 {20+cols*cw} {H}"><rect width="100%" height="100%" fill="white"/>' + "".join(parts) + "</svg>")
