"""T058: edge MI excess within verses vs across verse boundaries. Usage: t058_edge_verses.py REPO BIBLES WORK DL"""
import html, random, re, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx, repeat_screen as rs  # noqa: E401,E402
from t045_separators import mi  # noqa: E402
from t056_edge_lines import excess  # noqa: E402

def verses(name, cap=6000):
    raw = (rs.BIBLES / f"{name}.xml").read_text(encoding="utf-8"); out = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S)[:cap]:
        ws, cur = [], []
        for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()):
            if unicodedata.category(ch)[0] in "LM": cur.append(ch)
            elif cur: ws.append("".join(cur)); cur = []
        if cur: ws.append("".join(cur))
        if ws: out.append(ws)
    return out

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    print("| Text | Excess within verses | Excess across verse ends | Across / within |\n|---|---:|---:|---:|")
    for n in ("Latin", "Italian", "Vietnamese", "German", "Finnish"):
        vs = verses(n)
        wi = [(a[-1], b[0]) for v in vs for a, b in zip(v, v[1:])]
        ac = [(a[-1][-1], b[0][0]) for a, b in zip(vs, vs[1:])]
        sub = random.Random(1).sample(wi, len(ac)); ew, ea = excess(sub, wi), excess(ac, wi)
        print(f"| {n} ({len(ac):,} verse ends) | {ew:+.3f} | {ea:+.3f} | {ea / ew:.0%} |")
