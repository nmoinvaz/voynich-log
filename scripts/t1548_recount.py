"""T1548: independent recount of T058 (edge MI across verse ends). Usage: t1548_recount.py DL OUT"""
import csv, html, itertools, math, random, re, sys, unicodedata
from collections import Counter
from pathlib import Path

DL, OUT = Path(sys.argv[1]), Path(sys.argv[2])
R = 300
CAP = 6000
LANGS = ("Latin", "Italian", "Vietnamese", "German", "Finnish")
TARGET = {  # results/t058.md lines 3-7; results/t056.md lines 3-4
    "Latin": (0.020, 0.013, 64, 3), "Italian": (0.099, 0.034, 34, 4), "Vietnamese": (0.203, 0.040, 20, 5),
    "German": (0.086, 0.040, 47, 6), "Finnish": (0.017, 0.013, 79, 7)}
VTARGET = {"A": (0.119, -0.010, -9, 9675, 1443, 3), "B": (0.250, 0.016, 6, 20572, 2385, 4)}


def mi(pairs):
    n = len(pairs)
    cxy = Counter(pairs); cx = Counter(a for a, _ in pairs); cy = Counter(b for _, b in pairs)
    return sum(c / n * math.log2(c * n / (cx[x] * cy[y])) for (x, y), c in cxy.items())


def baseline(pairs, seeds):
    ends = [a for a, _ in pairs]; vals = []
    for s in seeds:
        starts = [b for _, b in pairs]; random.Random(s).shuffle(starts)
        vals.append(mi(list(zip(ends, starts))))
    return sum(vals) / len(vals)


def excess(pairs, seeds): return mi(pairs) - baseline(pairs, seeds)


def verses(name, cap=CAP, fname=None):
    raw = (DL / "bible" / (fname or f"{name}.xml")).read_text(encoding="utf-8"); out = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S)[:cap]:
        ws, cur = [], []
        for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()):
            if unicodedata.category(ch)[0] in "LM": cur.append(ch)
            elif cur: ws.append("".join(cur)); cur = []
        if cur: ws.append("".join(cur))
        if ws: out.append(ws)
    return out


def pairs_of_verses(vs):
    wi = [(a[-1], b[0]) for v in vs for a, b in zip(v, v[1:])]
    ac = [(a[-1][-1], b[0][0]) for a, b in zip(vs, vs[1:])]
    return wi, ac


def stats(vals):
    m = sum(vals) / len(vals); sd = math.sqrt(sum((v - m) ** 2 for v in vals) / (len(vals) - 1))
    return m, sd


def replicate(wi, ac):
    """R replicates: own subsample and own shuffle seeds. Returns lists (ew, ea, share)."""
    ew, ea, sh = [], [], []
    for r in range(R):
        sub = random.Random(10000 + r).sample(wi, len(ac)); seeds = range(500000 + 5 * r, 500005 + 5 * r)
        w, a = excess(sub, seeds), excess(ac, seeds)
        ew.append(w); ea.append(a); sh.append(100 * a / w)
    return ew, ea, sh


def convention(wi, ac):
    sub = random.Random(1).sample(wi, len(ac)); w, a = excess(sub, range(5)), excess(ac, range(5))
    return w, a, 100 * a / w


# ---- Voynich loader
MULTI3 = ("cth", "ckh", "cph", "cfh"); MULTI2 = ("ch", "sh")


def units(w):
    out, i = [], 0
    while i < len(w):
        if w[i:i + 3] in MULTI3: out.append(w[i:i + 3]); i += 3
        elif w[i:i + 2] in MULTI2: out.append(w[i:i + 2]); i += 2
        else: out.append(w[i]); i += 1
    return out


LOCUS = re.compile(r"^<(f\w+?)\.(\d+)[a-z]*,([@+=*&])([A-Z]\w*)>\s+(.*)$")
HEAD = re.compile(r"^<(f\w+)>\s+<!(.*)>")


def zl(path):
    pages, rows, order = {}, [], []
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.startswith("#"): continue
        m = HEAD.match(ln)
        if m:
            l = re.search(r"\$L=(\S)", m.group(2)); pages[m.group(1)] = l.group(1) if l else None; continue
        m = LOCUS.match(ln)
        if m: rows.append((m.group(1), m.group(4), m.group(5)))
    return pages, rows


def clean(text, comma, brace, qmark):
    t = text.replace("<->", ".").replace("<~>", ".")
    t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"@\d+;", "", t)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    t = re.sub(r"\{[^}]*\}", "" if brace == "discard" else lambda m: m.group(0)[1:-1], t)
    t = t.replace("'", "")
    t = t.replace(",", "." if comma == "break" else "")
    words = []
    for w in t.split("."):
        if not w: continue
        if "?" in w:
            if qmark == "drop": continue
            w = w.replace("?", "")
        w = "".join(c for c in w if "a" <= c <= "z")
        if w: words.append(w)
    return words


def voynich(pages, rows, cell):
    loci, comma, brace, qmark = cell
    out = {"A": [], "B": []}; cur = {"A": None, "B": None}; last = {"A": None, "B": None}
    for pg, code, text in rows:
        L = pages.get(pg)
        if L not in out: continue
        if loci == "P" and code[0] != "P": continue
        ws = clean(text, comma, brace, qmark)
        if not ws: continue
        if pg != last[L]:
            cur[L] = []; out[L].append(cur[L]); last[L] = pg
        cur[L].append(ws)
    res = {}
    for L, paras in out.items():
        wi, ac = [], []
        for lines in paras:
            for ln in lines: wi += [(units(a)[-1], units(b)[0]) for a, b in zip(ln, ln[1:])]
            ac += [(units(a[-1])[-1], units(b[0])[0]) for a, b in zip(lines, lines[1:])]
        res[L] = (wi, ac, paras)
    return res


def voynich_reviewed(path, brace):
    """Convention read from the reviewed loader after the grid counts were saved: loci `[@+*=~&]?P\\w?`,
    page header `<f\\d+[rv]\\d?>` with `$L=[AB]`, `[a:b]` -> a, `<->` and `,` break words, `<...>` removed,
    words kept only if all of [a-z]+ (so words with ? ' @ or stray marks are dropped)."""
    lang, out, cur, last = {}, {"A": [], "B": []}, {}, {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", "" if brace == "discard" else r"\1", t).replace(",", ".")
        ws = [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
        L = lang.get(m[1])
        if not ws or L not in out: continue
        if last.get(L) != m[1]: cur[L] = []; out[L].append(cur[L]); last[L] = m[1]
        cur[L].append(ws)
    res = {}
    for L, paras in out.items():
        wi, ac = [], []
        for lines in paras:
            for ln in lines: wi += [(units(a)[-1], units(b)[0]) for a, b in zip(ln, ln[1:])]
            ac += [(units(a[-1])[-1], units(b[0])[0]) for a, b in zip(lines, lines[1:])]
        res[L] = (wi, ac, paras)
    return res


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    log = []
    def P(s=""): log.append(s); print(s)
    checks = []
    def chk(cid, text, q, target, own, tol, ok, tref, oref): checks.append([cid, text, q, target, own, tol, "pass" if ok else ("info" if "keep" in cid else "FAIL"), tref, oref])

    # ---- controls
    P("## Controls (run first)\n")
    P("| Text | Verses kept | Verse ends | Across excess, verse order shuffled (R=20 mean) |\n|---|---:|---:|---:|")
    V = {}
    ctrl_rows = []
    for n in LANGS:
        vs = verses(n); V[n] = vs
        wi, ac = pairs_of_verses(vs)
        c = []
        for r in range(20):
            sv = vs[:]; random.Random(77 + r).shuffle(sv)
            _, acs = pairs_of_verses(sv); c.append(excess(acs, range(r * 5, r * 5 + 5)))
        m, sd = stats(c); ctrl_rows.append((n, m, sd))
        P(f"| {n} | {len(vs):,} | {len(ac):,} | {m:+.4f} (SD {sd:.4f}) |")
        ok = abs(m) <= 4 * sd / math.sqrt(20) + 0.0005 + 0.002
        chk(f"C1-{n}", n, "shuffled-verse across excess ~ 0", 0, round(m, 4), round(4 * sd / math.sqrt(20) + 0.0025, 4), ok, "results/t1548/plan.md:Controls", "results/t1548/controls.md")
    vt = len(verses("Vietnamese", fname="Vietnamese-tok.xml"))
    P(f"\nVietnamese-tok.xml verses kept in the first {CAP} segs: {vt:,} (Vietnamese.xml: {len(V['Vietnamese']):,}).")
    (OUT / "controls.md").write_text("\n".join(log) + "\n")
    log.clear()

    # ---- Bible
    P("## Verse ends and excess (R=%d replicates; convention seeds beside)\n" % R)
    P("| Text | Verse ends | Within pairs | Within excess (mean, SD) | Across excess (mean, SD) | Share % (mean, SD) | Convention seeds: within / across / share |\n|---|---:|---:|---:|---:|---:|---|")
    vrows = []; shares = {}; below = {}
    for n in LANGS:
        vs = V[n]; wi, ac = pairs_of_verses(vs)
        ew, ea, sh = replicate(wi, ac); cw, ca, cs = convention(wi, ac)
        (mw, sw), (ma, sa), (ms, ss) = stats(ew), stats(ea), stats(sh)
        shares[n] = ms; below[n] = sum(x < 30 for x in sh) / R
        P(f"| {n} | {len(ac):,} | {len(wi):,} | {mw:+.4f} ({sw:.4f}) | {ma:+.4f} ({sa:.4f}) | {ms:.1f} ({ss:.1f}) | {cw:+.3f} / {ca:+.3f} / {cs:.0f}% |")
        tw, ta, ts, tl = TARGET[n]
        tref = f"results/t058.md:{tl}"
        chk(f"V-{n}-count", n, "verse ends", 5999, len(ac), 0, len(ac) == 5999, tref, "results/t1548/values.md")
        for q, tv, m, sd, half in (("within excess", tw, mw, sw, 0.0005), ("across excess", ta, ma, sa, 0.0005), ("share %", ts, ms, ss, 0.5)):
            tol = 4 * math.sqrt(sd ** 2 + sd ** 2 / R) + half
            chk(f"V-{n}-{q.split()[0]}", n, q, tv, round(m, 4 if half < 1 else 1), round(tol, 4), abs(m - tv) <= tol, tref, "results/t1548/values.md")
    P("\nShare of replicates with share below 30%: " + ", ".join(f"{n} {100 * below[n]:.0f}%" for n in LANGS))
    only_viet = [n for n in LANGS if shares[n] < 30] == ["Vietnamese"]
    chk("CALL-1", "all", "only Vietnamese mean share < 30%", "True", str(only_viet), "", only_viet, "results/t058.md:3-7", "results/t1548/values.md")
    chk("CALL-2", "all", "T058 rule (languages below 30% explain the Voynich) not met", "refuted", "refuted" if only_viet else "met", "", only_viet, "tasks.csv:59", "results/t1548/values.md")
    (OUT / "values.md").write_text("\n".join(log) + "\n"); vlog = log[:]; log.clear()

    # ---- Voynich: loader grid
    pages, rows = zl(DL / "ivtff" / "ZL3b-n.txt")
    P("## Voynich loader grid: pair counts (target A 9,675 / 1,443; B 20,572 / 2,385)\n")
    P("| loci | comma | braces | `?` | A within | A across | B within | B across | match |\n|---|---|---|---|---:|---:|---:|---:|---|")
    hits = []; cache = {}
    for cell in itertools.product(("all", "P"), ("break", "delete"), ("discard", "keep"), ("delete", "drop")):
        res = voynich(pages, rows, cell); cache[cell] = res
        a, b = res["A"], res["B"]
        ok = (len(a[0]), len(a[1]), len(b[0]), len(b[1])) == (9675, 1443, 20572, 2385)
        if ok: hits.append(cell)
        P(f"| {cell[0]} | {cell[1]} | {cell[2]} | {cell[3]} | {len(a[0]):,} | {len(a[1]):,} | {len(b[0]):,} | {len(b[1]):,} | {'MATCH' if ok else ''} |")
    P(f"\nCells matching all four counts: {len(hits)}")
    grid_log = log[:]; log.clear()
    P("\n## Reviewed convention (read from the reviewed loader after the grid was saved)\n")
    P("| braces | A within | A across | B within | B across | match |\n|---|---:|---:|---:|---:|---|")
    rev = {}
    for brace in ("discard", "keep"):
        rev[brace] = voynich_reviewed(DL / "ivtff" / "ZL3b-n.txt", brace); a, b = rev[brace]["A"], rev[brace]["B"]
        ok = (len(a[0]), len(a[1]), len(b[0]), len(b[1])) == (9675, 1443, 20572, 2385)
        P(f"| {brace} | {len(a[0]):,} | {len(a[1]):,} | {len(b[0]):,} | {len(b[1]):,} | {'MATCH' if ok else ''} |")
    P("\n## Voynich edge MI excess under the reviewed convention (R=%d)\n" % R)
    P("| braces | Text | Within pairs | Across pairs | Within excess | Across excess | Share % | Convention seeds |\n|---|---|---:|---:|---:|---:|---:|---|")
    for brace in ("discard", "keep"):
        for L in "AB":
            wi, ac, _ = rev[brace][L]
            ew, ea, sh = replicate(wi, ac); cw, ca, cs = convention(wi, ac)
            (mw, sw), (ma, sa), (ms, ss) = stats(ew), stats(ea), stats(sh)
            P(f"| {brace} | {L} | {len(wi):,} | {len(ac):,} | {mw:+.4f} ({sw:.4f}) | {ma:+.4f} ({sa:.4f}) | {ms:.1f} ({ss:.1f}) | {cw:+.3f} / {ca:+.3f} / {cs:.0f}% |")
            tw, ta, ts, twc, tac, tl = VTARGET[L]; tref = f"results/t056.md:{tl}"; tag = f"{L}[rev,{brace}]"
            chk(f"Y-{tag}-wcount", L, "within pairs", twc, len(wi), 0, len(wi) == twc, tref, "results/t1548/grid.md")
            chk(f"Y-{tag}-acount", L, "across pairs", tac, len(ac), 0, len(ac) == tac, tref, "results/t1548/grid.md")
            for q, tv, m, sd, half in (("within excess", tw, mw, sw, 0.0005), ("across excess", ta, ma, sa, 0.0005), ("share %", ts, ms, ss, 0.5)):
                tol = 4 * math.sqrt(sd ** 2 + sd ** 2 / R) + half
                chk(f"Y-{tag}-{q.split()[0]}", L, q, tv, round(m, 4 if half < 1 else 1), round(tol, 4), abs(m - tv) <= tol, tref, "results/t1548/grid.md")
    (OUT / "grid.md").write_text("\n".join(grid_log + [""] + log) + "\n")
    with open(OUT / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["id", "text", "quantity", "target", "own", "tolerance", "result", "target_ref", "own_ref"]); w.writerows(checks)
    P("\nchecks: %d, failing: %d" % (len(checks), sum(c[6] == "FAIL" for c in checks)))
    P("info rows (committed loader, not deciding): %d" % sum(c[6] == "info" for c in checks))
    (OUT / "run.log").write_text("\n".join(log) + "\n")


if __name__ == "__main__":
    main()
