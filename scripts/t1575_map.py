"""T1575: serve FG2a or CD2a in EVA from T442b's table, and recount T742's values on it.
Usage: t1575_map.py DL OUTDIR SERVEDDIR"""
import hashlib, json, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NATIVE = {"FG": "FG2a-n.txt", "CD": "CD2a-n.txt"}
DIGRAPHS = {"FG": "DZ|HZ|PZ|FZ|", "CD": ""}
LOCUS = re.compile(r"<(f\w+)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")
HEAD = re.compile(r"<(f\w+)>\s*<!(.*)>")
PAIRS = [("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")]


def table(src): return json.loads((ROOT / "results/t442/t442b_tables.json").read_text())[src]


def unit_re(src): return re.compile(DIGRAPHS[src] + r"@\d{3};|.")


def plain(piece):
    piece = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", piece)
    return re.sub(r"\{([^}]*)\}", r"\1", piece)


def locus_lines(path):
    for raw in open(path, encoding="utf-8"):
        m = LOCUS.match(raw.rstrip("\n"))
        if m: yield m


def languages(path):
    out = {}
    for raw in open(path, encoding="utf-8"):
        h = HEAD.match(raw)
        if h:
            lang = re.search(r"\$L=([AB])", h[2])
            if lang: out[h[1]] = lang[1]
    return out


def gap_loci(dl):
    return {(m[1], int(m[2])) for f in ("ZL3b-n.txt", "IT2a-n.txt") for m in locus_lines(Path(dl) / "ivtff" / f)
            if m[4].startswith("P") and ("<->" in m[5] or "<~>" in m[5])}


def serve(dl, src, out, inside=False):
    """Write the EVA rendering with gap flags; return the number of flags added."""
    T, units, gaps = table(src), unit_re(src), gap_loci(dl)
    lines, n = [], 0
    for raw in open(Path(dl) / "ivtff" / NATIVE[src], encoding="utf-8"):
        raw = raw.rstrip("\n")
        m = LOCUS.match(raw)
        if m:
            text = "".join(p if not p or p.startswith("<") or p in ".," else
                           "".join(T.get(u, "?") for u in units.findall(plain(p)) if not u.isspace())
                           for p in re.split(r"(<[^>]*>|[.,])", m[5]))
            if m[4].startswith("P") and (m[1], int(m[2])) in gaps:
                k = text.rfind(".")
                text = text[:k] + "<->" + text[k + 1:] if inside and k > 0 else text + "<->"
                n += 1
            raw = raw[:m.start(5)] + text
        lines.append(raw)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return n


def tokens(text):
    text = re.sub(r"<!.*?>|<@[^>]*>", "", text).replace("<%>", "").replace("<$>", "")
    text = text.replace("<->", ".").replace("<~>", "")
    text = plain(re.sub(r"<[^>]*>", "", text))
    return [t for t in (re.sub(r"\s", "", x) for x in re.split(r"[.,]", text)) if t]


def paragraph_loci(path, lang):
    for m in locus_lines(path):
        if m[4].startswith("P") and (lang is None or m[1] in lang):
            yield dict(page=m[1], num=int(m[2]), toks=tokens(m[5]),
                       start="<%>" in m[5] or m[3] == "@", end="<$>" in m[5])


def klass(eva):
    bench = {"ckh": "k", "cth": "t", "cph": "p", "cfh": "f"}
    for k, v in bench.items():
        if eva.startswith(k): return v
    if eva[:2] in ("ch", "sh"): return eva[:2]
    return eva[0] if eva[0] in "yodsqktpf" else "other"


def fold(c): return "other" if c in ("t", "k", "p", "f") else c


def native_class(token, src, T):
    eva = T.get(unit_re(src).match(token)[0], "?")
    return None if eva.startswith("?") else klass(eva)


def served_class(token): return None if token.startswith("?") else klass(token)


def openers(loci, cls):
    """Add each line's opener class; return the lines that have one and the skip tallies."""
    kept, skipped, none = [], 0, 0
    for line in loci:
        got = [c for c in map(cls, line["toks"]) if c]
        if not got:
            none += 1
            continue
        skipped += cls(line["toks"][0]) is None
        kept.append(dict(line, cls=got[0]))
    return kept, skipped, none


def seven(lines):
    pages = {}
    for above, below in zip(lines, lines[1:]):
        if above["page"] == below["page"] and not above["end"] and not below["start"]:
            pages.setdefault(above["page"], []).append((above["cls"], below["cls"]))
    obs, exp = Counter(), Counter()
    for rows in pages.values():
        upper, lower = Counter(a for a, _ in rows), Counter(b for _, b in rows)
        for a, b in PAIRS:
            obs[a, b] += rows.count((a, b))
            exp[a, b] += upper[a] * lower[b] / len(rows)
    total, expected = sum(obs.values()), sum(exp.values())
    return dict(rows=sum(map(len, pages.values())), pages=len(pages), total=total, expected=expected,
                oe=total / expected, counts=[obs[p] for p in PAIRS], exp_by_pair=[exp[p] for p in PAIRS])


def map_check(dl, src):
    T = table(src)
    zl = {(l["page"], l["num"]): l for l in paragraph_loci(Path(dl) / "ivtff/ZL3b-n.txt", None)}
    aligned = unmapped = agree8 = agree12 = 0
    confusion = Counter()
    for l in paragraph_loci(Path(dl) / "ivtff" / NATIVE[src], None):
        ref = zl.get((l["page"], l["num"]))
        if not ref or not l["toks"] or len(ref["toks"]) != len(l["toks"]) or not re.fullmatch("[a-z]+", ref["toks"][0]):
            continue
        a, b = klass(ref["toks"][0]), native_class(l["toks"][0], src, T)
        aligned += 1
        unmapped += b is None
        agree12 += a == b
        agree8 += b is not None and fold(a) == fold(b)
        confusion[f"{fold(a)}|{'unmapped' if b is None else fold(b)}"] += 1
    return dict(aligned=aligned, unmapped=unmapped, agree8=agree8, agree12=agree12,
                confusion=dict(sorted(confusion.items())))


def recount(dl, src, served):
    T = table(src)
    nat_path = Path(dl) / "ivtff" / NATIVE[src]
    lang, zl_lang = languages(nat_path), languages(Path(dl) / "ivtff/ZL3b-n.txt")
    flags = serve(dl, src, served)
    sha = hashlib.sha256(Path(served).read_bytes()).hexdigest()
    nat_loci = list(paragraph_loci(nat_path, lang))
    nat, _, _ = openers(nat_loci, lambda t: native_class(t, src, T))
    srv, skipped, none = openers(list(paragraph_loci(served, lang)), served_class)
    words = [t for m in locus_lines(served) for t in tokens(m[5])]
    para = [t for l in paragraph_loci(served, None) if re.fullmatch(r"f\d+[rv]\d?", l["page"]) for t in l["toks"]]
    readable = [dict(l, toks=[t for t in l["toks"] if "?" not in t]) for l in paragraph_loci(served, lang)]
    return dict(seven_native=seven(nat), seven_served=seven(srv), map_check=map_check(dl, src),
                openers=dict(lines=len(nat_loci), first_token_skipped=skipped, no_opener=none,
                             classes=dict(sorted(Counter(l["cls"] for l in srv).items()))),
                loaders=seven(openers(readable, served_class)[0]),
                para_tokens=len(para), para_unreadable=sum("?" in t for t in para),
                tokens=len(words), unreadable=sum("?" in t for t in words), gap_flags=flags, sha256=sha,
                pages_tagged_in_zl_not_here=len(set(zl_lang) - set(lang)))


if __name__ == "__main__":
    dl, outdir, servedir = sys.argv[1:4]
    res = {src: recount(dl, src, Path(servedir) / f"{src}-eva.txt") for src in ("FG", "CD")}
    Path(outdir).mkdir(parents=True, exist_ok=True)
    (Path(outdir) / "mapcheck.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    for src, r in res.items():
        s, c = r["seven_served"], r["map_check"]
        print(src, "rows", s["rows"], "pages", s["pages"], "total", s["total"], f"expected {s['expected']:.4f}",
              "agree", c["agree8"], "of", c["aligned"], "sha", r["sha256"][:12])
