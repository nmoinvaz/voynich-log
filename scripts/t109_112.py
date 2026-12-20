"""T109 rhyme between line ends; T110 prose wrapped to Voynich line widths; T111 coupling across
punctuation in prose; T112 chant with recitation partly merged. Usage: t109_112.py REPO BIBLES WORK DL"""
import html, random, re, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import repeat_screen as rs  # noqa: E402
import vx  # noqa: E402
from t101_104 import edge_info  # noqa: E402
from t106_verse import dante, hymns, verse_pages  # noqa: E402

def rhyme(pages_lines, lag, k=2):
    def rate(pl):
        hit = tot = 0
        for ls in pl:
            ends = [tuple(l[-1][-k:]) for l in ls]
            for i in range(len(ends) - lag):
                tot += 1; hit += ends[i] == ends[i + lag]
        return hit / tot
    real = rate(pages_lines); rnd = random.Random(lag); sh = []
    for _ in range(200):
        sh.append(rate([rnd.sample(ls, len(ls)) for ls in pages_lines]))
    m = sum(sh) / len(sh)
    return real, m, real / m, (1 + sum(s >= real for s in sh)) / 201

def page_lines(pages, breaks=("line",)):
    return [ls for ls in (mx.lines([p], breaks) for p in pages) if len(ls) >= 4]

def wrap(words, widths, seed=1):
    rnd = random.Random(seed); pages, cur, line, w = [], [], 0, rnd.choice(widths)
    for x in words:
        if line and line + len(x) > w:
            line, w = 0, rnd.choice(widths)
            if len(cur) >= 30 * 7: pages.append(cur); cur = []
            cur.append(("line", tuple(x))) if cur else cur.append(("", tuple(x)))
        else:
            cur.append(("", tuple(x)))
        line += len(x)
    return pages + [cur]

def prose(path, n=60000):
    """Body text of a TEI or HTML file with its punctuation."""
    raw = open(path, encoding="utf-8", errors="replace").read()
    raw = raw[raw.find("<body"):] if "<body" in raw else raw
    raw = re.sub(r"<note.*?</note>", " ", raw, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return re.findall(r"[^\W\d_]+|[.;:?!,\u00b7\u0387\u037e]", unicodedata.normalize("NFC", t.lower()))[:n]

def punct_text(toks):
    page, brk = [], ""
    for t in toks:
        if t in ".;:?!\u00b7\u0387\u037e": brk = "sent"
        elif t == ",": brk = brk or "bar"
        else: page.append((brk, tuple(t))); brk = ""
    return [page[i:i + 300] for i in range(0, len(page), 300)]

def merged(rows, level, q, seed=3):
    rnd = random.Random(seed); out = []
    for r in rows:
        prev = None
        for _, word in mx.parse(r["v"]):
            units = [list(neu) for syl in word for neu in syl] if level == "neume" else [mx.notes(word)]
            for u in units:
                o = []
                for n in u:
                    if not (n == prev and rnd.random() < q): o.append(n)
                    prev = n
                if o: out.append("".join(o))
        if len(out) >= 600000: break
    return out[:600000]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); dl = Path(sys.argv[4]); rs.PAGE = 300
    V = {L: mx.voynich_text(L) for L in "AB"}
    print("## T109: line ends sharing their last 2 symbols, real vs line-order shuffle within page\n")
    print("| Text | Lag | Real | Shuffled | Ratio | p |\n|---|---:|---:|---:|---:|---:|")
    sets = {"Dante (control)": page_lines(verse_pages(dante(dl))), "Voynich A": page_lines(V["A"]), "Voynich B": page_lines(V["B"])}
    for n, pl in sets.items():
        for lag in (1, 2, 3):
            r, m, q, p = rhyme(pl, lag); print(f"| {n} | {lag} | {r:.1%} | {m:.1%} | {q:.2f} | {p:.3f} |")

    print("\n## T110: prose wrapped to Voynich line widths\n")
    print("| Text | Lines | Last-symbol info | First-symbol info | Coupling kept across lines |\n|---|---:|---:|---:|---:|")
    for L in "AB":
        widths = [sum(len(u) for u in l) for l in mx.lines(V[L])]; vm = sum(len(u) for p in V[L] for _, u in p) / sum(len(p) for p in V[L])
        for name in ("Latin", "Italian"):
            ws = vx.bible(name)[:30000]; lm = sum(map(len, ws)) / len(ws)
            pg = wrap(ws, [max(4, round(w * lm / vm)) for w in widths])
            f, l = edge_info(mx.lines(pg)); ret, k = mx.retention(pg, {"line"})
            print(f"| {name} wrapped to Voynich {L} widths | {len(mx.lines(pg)):,} | {l:.1%} | {f:.1%} | {ret:.0%} ({k:,}) |")

    print("\n## T111: coupling kept across punctuation in prose\n")
    print("| Text | Across . ; : ? ! | Across , |\n|---|---:|---:|")
    src = {"Apicius (Latin)": prose(dl / "apicius/apicius1.shtml") + sum((prose(dl / f"apicius/apicius{i}.shtml") for i in range(2, 6)), []),
           "Herodotus (Greek)": prose(dl / "herodotus/herodotus.xml"), "Dioscorides (Greek)": prose(dl / "dioscorides/dioscorides.xml")}
    dt = open(dl / "verse/dante.txt", encoding="utf-8").read(); dt = dt[dt.index("Nel mezzo del cammin"):dt.index("*** END OF")]
    src["Dante, inside verse lines"] = re.findall(r"[^\W\d_]+|[.;:?!,]", " ".join(l for l in dt.lower().replace("'", " ").replace("\u2019", " ").splitlines() if l.startswith("  ")))
    for name, toks in src.items():
        pg = punct_text(toks); s, ks = mx.retention(pg, {"sent"}); c, kc = mx.retention(pg, {"bar"})
        f = lambda x: "n/a" if x is None else f"{x:.0%}"
        print(f"| {name} ({sum(map(len, pg)):,} words) | {f(s)} ({ks:,}) | {f(c)} ({kc:,}) |", flush=True)

    print("\n## T112: chant with each repeated note merged with probability q\n")
    rows = mx.load()
    vy = rs.voynich_by_language(); VA, VB = (rs.ratios(vy[L], range(1, 11)) for L in "AB")
    lo2, hi2 = min(VA[1], VB[1]), max(VA[1], VB[1]); lo3, hi3 = sorted((sum(VA[2:]) / 8, sum(VB[2:]) / 8))
    print(f"Voynich lag 2 {lo2:.2f}-{hi2:.2f}, mean 3-10 {lo3:.2f}-{hi3:.2f}\n")
    print("| Coding | q | Lag 1 | Lag 2 | Mean 3-10 |\n|---|---:|---:|---:|---:|")
    for lvl in ("word", "neume"):
        grid = {}
        for q in [i / 10 for i in range(11)]:
            p = rs.ratios(merged(rows, lvl, q), range(1, 11)); grid[q] = p
            print(f"| {lvl} | {q:.1f} | {p[0]:.2f} | {p[1]:.2f} | {sum(p[2:]) / 8:.2f} |", flush=True)
        qs = sorted(grid)
        for a, b in zip(qs, qs[1:]):
            if (grid[a][0] - 1.25) * (grid[b][0] - 1.25) <= 0:
                lo, hi = a, b
                for _ in range(6):
                    mid = (lo + hi) / 2; pm = rs.ratios(merged(rows, lvl, mid), range(1, 11))
                    if (grid[lo][0] - 1.25) * (pm[0] - 1.25) <= 0: hi = mid
                    else: lo, grid[lo] = mid, pm
                    grid[mid] = pm
                p = grid[mid]
                print(f"| {lvl}, matched | {mid:.3f} | {p[0]:.2f} | {p[1]:.2f} | {sum(p[2:]) / 8:.2f} |", flush=True)
                break
