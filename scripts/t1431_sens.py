"""T1431: move one unstated step at a time from the reviewed convention (logged-era reading)."""
import sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1431_final as F


def load(path, gap="split", comma="split", strict=True, para=False, cut_lines=None):
    lang, rows = {}, []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4])
        if gap == "split":
            t = t.replace("<->", ".")
        t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t)
        t = t.replace(",", "." if comma == "split" else "")
        ws = t.split(".")
        ws = [w for w in ws if (re.fullmatch(r"[a-z]+", w) if strict else w)]
        words = [tuple(re.findall(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.", w)) for w in ws]
        if words:
            rows.append((m[1], lang.get(m[1]), m[3], words))
    out = {"A": [], "B": []}
    for page, lg, mark, words in rows:
        if lg not in out:
            continue
        if para:
            new = mark in ("@", "*") or not out[lg] or out[lg][-1][0] != page
        else:
            new = not out[lg] or out[lg][-1][0] != page
        if new:
            out[lg].append((page, []))
        out[lg][-1][1].append(words)
    return {k: [p for _, p in v] for k, v in out.items()}


if __name__ == "__main__":
    path, outdir = sys.argv[1], sys.argv[2]
    variants = [("baseline (reviewed convention)", {}),
                ("paragraph instead of page for across pairs", dict(para=True)),
                ("<-> joins instead of splitting", dict(gap="join")),
                ("comma joins instead of splitting", dict(comma="join")),
                ("keep words with ? ' @ marks", dict(strict=False))]
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "unstated_sensitivity.csv"), "w") as fh:
        fh.write("variant,lang,lines,words_per_line,across_pairs,first_info,last_info,kept_seed1\n")
        for name, kw in variants:
            d = load(path, **kw)
            for L in "AB":
                pages = d[L]
                lines = [ln for pg in pages for ln in pg]
                fi, la = F.edge_info(lines)
                wi, ac = F.pair_sets(pages)
                k1 = F.kept_seed1(wi, ac)[0]
                fh.write("%s,%s,%d,%.1f,%d,%.1f%%,%.1f%%,%.0f%%\n" % (name, L, len(lines), sum(map(len, lines)) / len(lines), len(ac), 100 * fi, 100 * la, 100 * k1))
    print(open(os.path.join(outdir, "unstated_sensitivity.csv")).read())
