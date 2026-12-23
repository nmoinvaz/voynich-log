"""T957: independent recount of T942's line-edge one-off statistic.

usage: python3 -I -B t957_recount.py IVTFF_DIR OUT_DIR CONVENTION
CONVENTION: guess (a-priori reading of the plan) or rev (conventions of the reviewed code).
"""
import csv
import random
import re
import sys
from collections import Counter, defaultdict

IVTFF, OUT, CONV = sys.argv[1], sys.argv[2], sys.argv[3]

CONVENTIONS = {
    # comma: 'space' splits a word, 'drop' deletes it, 'keep' leaves it in the word
    # alt: first alternative of [a:b]; brace: 'strip' removes {} only, 'drop' removes {} with content
    # apos: 'keep' | 'drop'; ext: letters counted for @NNN; (1) ; qmark: keep words with ?
    "guess": dict(comma="space", alt="first", brace="strip", apos="keep", ext=1, legible=False, numpages=False),
}
CONVENTIONS["rev"] = dict(CONVENTIONS["guess"], legible=True, numpages=True)
CONVENTIONS["v_comma_drop"] = dict(CONVENTIONS["rev"], comma="drop")
CONVENTIONS["v_no_legible_filter"] = dict(CONVENTIONS["rev"], legible=False)
CONVENTIONS["v_no_page_filter"] = dict(CONVENTIONS["rev"], numpages=False)


def parse_line(text, cv):
    t = text
    t = t.replace("<->", ".").replace("<~>", ".")
    t = re.sub(r"<[^>]*>", "", t)
    if cv["alt"] == "first":
        t = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", t)
    t = t.replace("{", "").replace("}", "") if cv["brace"] == "strip" else re.sub(r"\{[^}]*\}", "", t)
    if cv["comma"] == "space":
        t = t.replace(",", ".")
    elif cv["comma"] == "drop":
        t = t.replace(",", "")
    if cv["apos"] == "drop":
        t = t.replace("'", "")
    ws = [w for w in t.split(".") if w]
    if cv["legible"]:
        ws = [w for w in ws if re.fullmatch(r"[a-z]+", w)]
    return ws


def wlen(w, cv):
    return len(re.sub(r"@\d+;", "x" * cv["ext"] if cv["ext"] else "", w))


def read(path, cv):
    pages = []  # (page_id, lang, [lines as word lists], [file:line numbers])
    cur = None
    for n, raw in enumerate(open(path, encoding="latin-1"), 1):
        raw = raw.rstrip("\n")
        if raw.startswith("#") or not raw.strip():
            continue
        m = re.match(r"<(f[^>.,]*)>\s+<!(.*)>", raw)
        if m and cv["numpages"] and not re.fullmatch(r"f\d+[rv]\d?", m.group(1)):
            cur = None
            continue
        if m:
            lang = re.search(r"\$L=(\S)", m.group(2))
            cur = (m.group(1), lang.group(1) if lang else "?", [], [])
            pages.append(cur)
            continue
        m = re.match(r"<([^>,]+),([^>]*)>\s+(.*)", raw)
        if not m or cur is None:
            continue
        if not m.group(2)[1:2] == "P":
            continue
        words = parse_line(m.group(3), cv)
        if cv["legible"] and not words:
            continue
        cur[2].append(words)
        cur[3].append(n)
    return pages


def exact_sd(pages, d, edge_pos, mode):
    """sd of E under a within-page (or within-line) shuffle, exact."""
    var = 0.0
    M = 0
    for lines, ds in pages:
        elig = [i for i, ln in enumerate(lines) if len(ln) >= 3]
        M += len(elig)
        if mode == "page":
            N = sum(len(ln) for ln in lines)
            allv = [d[w] for ln in lines for w in ln]
            mu = sum(allv) / N
            s2 = sum((v - mu) ** 2 for v in allv) / N
            m = len(elig)
            if N > 1 and m:
                var += m * s2 * (N - m) / (N - 1)
        else:
            for i in elig:
                v = [d[w] for w in lines[i]]
                mu = sum(v) / len(v)
                var += sum((x - mu) ** 2 for x in v) / len(v)
    return (var ** 0.5) / M


def exact_mean_page(pages, d):
    tot = 0.0
    M = 0
    for lines, _ in pages:
        elig = sum(1 for ln in lines if len(ln) >= 3)
        allv = [d[w] for ln in lines for w in ln]
        tot += elig * sum(allv) / len(allv)
        M += elig
    return tot / M


def main():
    cv = CONVENTIONS[CONV]
    rows, detail = [], []
    for fname, tag in (("IT2a-n.txt", "IT2a"), ("ZL3b-n.txt", "ZL3b")):
        allp = read(f"{IVTFF}/{fname}", cv)
        for lang in "AB":
            pg = [p for p in allp if p[1] == lang]
            toks = [w for p in pg for ln in p[2] for w in ln]
            cnt = Counter(toks)
            lenh, lenn = Counter(), Counter()
            for w in toks:
                L = wlen(w, cv)
                lenn[L] += 1
                lenh[L] += cnt[w] == 1
            # d is per word type: h(w) - e(len w); first/last use the same function
            e = {L: lenh[L] / lenn[L] for L in lenn}
            dd = {w: (cnt[w] == 1) - e[wlen(w, cv)] for w in cnt}
            lines = [(ln, f"{fname}:{p[3][i]}") for p in pg for i, ln in enumerate(p[2])]
            elig = [(ln, loc) for ln, loc in lines if len(ln) >= 3]
            M = len(elig)
            cell = f"{tag}-{lang}"
            pgs = [(p[2], p[0]) for p in pg]
            for stat, pos in (("first", 0), ("last", -1)):
                E = sum(dd[ln[pos]] for ln, _ in elig) / M
                sd_page = exact_sd(pgs, dd, pos, "page")
                sd_line = exact_sd(pgs, dd, pos, "line")
                mu_page = exact_mean_page(pgs, dd)
                # monte carlo cross-check, seeded, 1000 within-page shuffles
                rng = random.Random(f"957:{cell}:{stat}")
                vals = []
                for _ in range(1000):
                    s = 0.0
                    for lines_p, _pid in pgs:
                        flat = [w for ln in lines_p for w in ln]
                        rng.shuffle(flat)
                        k = 0
                        for ln in lines_p:
                            n = len(ln)
                            if n >= 3:
                                s += dd[flat[k if pos == 0 else k + n - 1]]
                            k += n
                    vals.append(s / M)
                mm = sum(vals) / 1000
                sd_mc = (sum((v - mm) ** 2 for v in vals) / 999) ** 0.5
                rows.append(dict(cell=cell, stat=stat, pages=len(pg), lines=len(lines), eligible=M,
                                 tokens=len(toks), types=len(cnt), hapax_tokens=sum(1 for w in toks if cnt[w] == 1),
                                 E=f"{E:.9f}", null_mean_exact=f"{mu_page:.9f}", sd_page_exact=f"{sd_page:.9f}",
                                 sd_page_mc=f"{sd_mc:.9f}", sd_within_line_exact=f"{sd_line:.9f}"))
            for ln, loc in lines:
                detail.append((cell, loc, len(ln)))
    with open(f"{OUT}/recount_{CONV}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with open(f"{OUT}/lines_{CONV}.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["cell", "file:line", "words"])
        w.writerows(detail)
    for r in rows:
        print(r["cell"], r["stat"], r["lines"], r["eligible"], r["tokens"], r["E"], r["sd_page_exact"], r["sd_page_mc"], r["sd_within_line_exact"], flush=True)


main()
