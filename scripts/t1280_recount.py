"""T1280: independent recount of the rare-glyph loader shift audit (core units).
Usage: t1280_recount.py DL OUT   (DL holds ivtff/; OUT is a results folder). Standard library only."""
import csv, re, sys
from pathlib import Path

PLAIN = re.compile(r"[a-z]+")
RARE = re.compile(r"(?:[a-z]|@[0-9]{3};)+")


def read(path, rare, brace_keep=True, mark_start="any"):
    """Paragraph-locus lines: dict(key, page, lang, toks, words [(tokidx, text)], gapat [marker idxs], start, at, end)."""
    pat = RARE if rare else PLAIN
    lang, sect, out, seen = {}, {}, [], set()
    for n, raw in enumerate(open(path, encoding="utf-8")):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            si = re.search(r"\$I=(\w)", raw)
            sect[h[1]] = si[1] if si else "?"
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
        start = "<%>" in t
        end = "<$>" in t
        lead = t.startswith("<%>")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1", t) if brace_keep else re.sub(r"\{[^}]*\}", "", t)
        toks = t.replace(",", ".").split(".")
        words, gaps = [], []
        for i, x in enumerate(toks):
            if x == "GAP":
                gaps.append(i)
            elif pat.fullmatch(x):
                words.append((i, x))
        key = (m[1], int(m[2]))
        if key in seen:
            raise SystemExit(f"duplicate line key {key} at {path}:{n + 1}")
        seen.add(key)
        out.append(dict(key=key, page=m[1], lang=lang[m[1]], words=words, gaps=gaps, start=start, at=m[3] == "@",
                        end=end, lead=lead, sec=sect.get(m[1], "?"), src=f"{Path(path).name}:{n + 1}"))
    return out


def by_key(rows):
    return {r["key"]: r for r in rows if r["words"]}


def edge(r, which):
    if r is None or not r["words"]:
        return None
    return r["words"][0 if which == "first" else -1][0]


def gapwords(r):
    """{marker_idx: (left_tok, right_tok)} for flagged words: first accepted word after a marker run, not the line's first."""
    out = {}
    if r is None:
        return out
    idx = [i for i, _ in r["words"]]
    for g in r["gaps"]:
        nxt = [k for k, i in enumerate(idx) if i > g]
        if not nxt:
            continue
        k = nxt[0]
        if k == 0:
            continue
        if any(g2 > g and g2 < idx[k] for g2 in r["gaps"]):
            continue
        out[g] = (idx[k - 1], idx[k])
    return out


def share(shift, tot):
    return f"{shift}/{tot}"


def count_rows(o, a):
    """o, a: lists of line dicts (original / alternative). Returns {name: (shifted, union, [shifted keys])}."""
    O, A = by_key(o), by_key(a)
    keys = sorted(set(O) | set(A))
    res = {}
    for lg in ("A", "B", "All"):
        ks = [k for k in keys if lg == "All" or (O.get(k) or A.get(k))["lang"] == lg]
        def put(name, items):
            res[(name, lg)] = (sum(1 for _, s in items if s), len(items), [k for k, s in items if s])
        for w in ("first", "last"):
            put(w, [(k, edge(O.get(k), w) != edge(A.get(k), w)) for k in ks])
        # paragraph heads
        for nm, f in (("head-explicit", lambda r: r["start"]), ("head-t328", lambda r: r["start"] or r["at"])):
            put(nm, [(k, edge(O.get(k), "first") != edge(A.get(k), "first")) for k in ks if f(O.get(k) or A.get(k))])
        # word after gap and gap pair
        gi, pi = [], []
        for k in ks:
            go, ga = gapwords(O.get(k)), gapwords(A.get(k))
            for g in sorted(set(go) | set(ga)):
                gi.append(((k, g), go.get(g, (None, None))[1] != ga.get(g, (None, None))[1]))
                pi.append(((k, g), go.get(g) != ga.get(g)))
        put("after-gap", gi)
        put("gap-pair", pi)
        # page opener
        pages = {}
        for k in ks:
            pages.setdefault(k[0], []).append(k)
        po = []
        for p, kk in pages.items():
            def op(R):
                for k in kk:
                    r = R.get(k)
                    if r:
                        return (k, r["words"][0][0])
                return None
            x, y = op(O), op(A)
            if x or y:
                po.append((p, x != y))
        put("page-opener", po)
        # adjacent lines on a page: pairs of consecutive lines (same page) in each reader
        def adj(R):
            d = {}
            for p, kk in pages.items():
                L = [k for k in kk if k in R]
                for u, v in zip(L, L[1:]):
                    d[(u, v)] = (edge(R[u], "first"), edge(R[v], "first"), edge(R[u], "last"), edge(R[v], "last"))
            return d
        do, da = adj(O), adj(A)
        pk = sorted(set(do) | set(da))
        put("adj-first", [(k, (do.get(k) or (0, 0))[0:2] != (da.get(k) or (1, 1))[0:2]) for k in pk])
        put("adj-last", [(k, (do.get(k) or (0, 0, 0, 0))[2:4] != (da.get(k) or (1, 1, 1, 1))[2:4]) for k in pk])
    return res


def miniature():
    """Hand-checked controls on synthetic lines."""
    import io, tempfile, os
    txt = """<f1r>      <! $L=A>
<f1r.1,@P0>       <%>@200;aa.bb.cc
<f1r.2,+P0>       aa.bb.@201;
<f1r.3,+P0>       aa<->@202;.bb
<f1r.4,+P0>       aa.<->@203;.bb.aa
<f1r.5,+P0>       @204;.cc.aa
<f1r.6,+P0>       q?x.@205;
<f1r.7,+P0>       aa.aa.aa
"""
    d = tempfile.mkdtemp()
    p = os.path.join(d, "m.txt")
    open(p, "w").write(txt)
    return p


def run_controls(out):
    p = miniature()
    o, a = read(p, False), read(p, True)
    r = count_rows(o, a)
    g = lambda n: r[(n, "All")][:2]
    exp = {"first": (2, 6), "last": (3, 6), "head-explicit": (1, 1), "page-opener": (1, 1)}
    # lines: 1 first moves(@200 enters); 5 first moves; 6 line exists only in alt (q?x rejects but @205 accepted) => lost/added.
    # last: line2 (@201 enters), 3 (aa<->@202;: tokens aa, GAP, @202; , bb -> last same), 5 same, 6 added; lines 1,7 same.
    lines = []
    for n, v in sorted(r.items()):
        lines.append(f"{n[0]},{n[1]},{v[0]},{v[1]}")
    broken = count_rows(o, o)
    assert all(v[0] == 0 for v in broken.values()), "control failed: same reader twice must shift nothing"
    want = {("first", "All"): (3, 7), ("last", "All"): (2, 7), ("head-explicit", "All"): (1, 1), ("page-opener", "All"): (1, 1),
            ("after-gap", "All"): (2, 2), ("gap-pair", "All"): (2, 2), ("adj-first", "All"): (5, 7), ("adj-last", "All"): (5, 7)}
    for k, v in want.items():
        assert r[k][:2] == v, f"control failed: {k} {r[k][:2]} != {v}"
    lines.append("hand-computed expectations met; identical readers shift 0")
    Path(out, "controls.txt").write_text("\n".join(lines) + "\n")
    return r


if __name__ == "__main__":
    dl, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    cr = run_controls(out)
    rows = []
    for name, f in (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")):
        o, a = read(dl / "ivtff" / f, False), read(dl / "ivtff" / f, True)
        for (u, lg), (s, n, ks) in sorted(count_rows(o, a).items()):
            rows.append((name, u, lg, s, n, f"{s / n:.5f}" if n else "", "|".join(f"{k[0]}.{k[1]}" if len(k) == 2 and isinstance(k[1], int) else str(k) for k in ks)))
    with open(out / "core_counts.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["reading", "unit", "scope", "shifted", "union", "share", "shifted_keys"])
        w.writerows(rows)
    for r in rows:
        if r[2] != "All" or True:
            print(*r[:6])
