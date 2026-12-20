"""E2: confirm the B hapax post-hoc-insertion signature on the IT2a transcription and on ZL page halves. Rules: results/nulls/RULES.md (E2).
Usage: nulls_hapax_confirm.py REPO BIBLES WORK DL OUT.md"""
import random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import nulls_screen as NS  # noqa: E402
import nulls_class as NC  # noqa: E402
import nulls_hapax_explore as E  # noqa: E402
import vx  # noqa: E402

T = NS.T


def lines_from(path):
    """t130_133.zl_lines with the transcription file as a parameter."""
    lang, out = {}, []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        w = [vx.glyphs(x) for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if w: out.append((lang.get(m[1]), m[1], w, start, end))
    return out


def run(lg, name, P):
    cl, _, _ = NC.classes(P); L = E.token_sides(P); r = random.Random(81); rows = []
    for kn, kf in (("F,L", lambda w, pg: (w[0], w[-1])), ("F,L,page", lambda w, pg: (w[0], w[-1], pg))):
        cells = [E.shift(L, cl["C3 hapax"], kf, s, r) for s in range(3)]
        rows.append((lg, name, kn, cells))
    return rows


if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); hdr = T.headers(repo)
    it = lines_from(repo / "voynich_20261028/data/IT2a-n.txt"); zl = T.zl_lines(repo); out = []
    ITB = T.build(it, "B", hdr); ITA = T.build(it, "A", hdr); ZB = T.build(zl, "B", hdr)
    pages = list(dict.fromkeys(p["page"] for p in ZB)); half = {pg: i % 2 for i, pg in enumerate(pages)}
    for lg, name, P in (("B", "IT2a", ITB), ("B", "IT2a+gibberish 3% s91", NC.gibberish(ITB, .03, 91)), ("A", "IT2a", ITA),
                        ("B", "ZL even pages", [p for p in ZB if half[p["page"]] == 0]), ("B", "ZL odd pages", [p for p in ZB if half[p["page"]] == 1])):
        out += run(lg, name, P); print(out[-2:], file=sys.stderr, flush=True)
    md = ["## E2: confirmation of the B hapax post-hoc-insertion signature\n", "Rules fixed in RULES.md (E2) before running. Class C3 hapax; z (mean shift in nats per token).\n",
          "| Layout | Text | Matching | Class tokens | Left unlinked | Bridge linked | Right unlinked |", "|---|---|---|---:|---:|---:|---:|"]
    md += [f"| {lg} | {name} | {kn} | {c[0][2]} | " + " | ".join(f"{z:.1f} ({m:+.3f})" for z, m, _ in c) + " |" for lg, name, kn, c in out]
    Path(sys.argv[5]).write_text("\n".join(md) + "\n")
