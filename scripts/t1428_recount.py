"""T1428: independent recount of T049 (one-off change types, adjacent vs 10-50 apart).

usage: python3 -I -B t1428_recount.py DL_DIR OUT_DIR VARIANT [VARIANT ...]
Standard library only. Reads DL_DIR/ivtff/ZL3b-n.txt and results/t049.md (path via T049_MD env or OUT_DIR/../t049.md).
"""
import os
import re
import sys
from fractions import Fraction
from decimal import Decimal, ROUND_HALF_UP

TYPES = ["sub at start", "sub at mid", "sub at end", "indel at start", "indel at mid", "indel at end"]

BASE = dict(brace="keep", comma="split", gap="split", units="glyph", lines="all",
            cross=True, indel="left", apos="drop", nolang="skip", rev=False, keymin=0)
VARIANTS = {
    "P0": {},
    "P0_bracedrop": dict(brace="drop"),
    # reviewed code's conventions (read after pass 1); exploratory ladder below
    "R": dict(rev=True, lines="P", indel="prefix", keymin=10),
    "R_bracedrop": dict(rev=True, lines="P", indel="prefix", keymin=10, brace="drop"),
    "X1_prefix": dict(indel="prefix"),
    "X2_prefix_Plines": dict(indel="prefix", lines="P"),
    "X3_prefix_Plines_az": dict(indel="prefix", lines="P", rev=True),
}

HDR = re.compile(r"^<(f\d+[rv]\d*)>\s*<!(.*)>\s*$")
LOC = re.compile(r"^<(f\d+[rv]\d*)\.([^,>]+),([^>]*)>\s*(.*)$")
BRK = re.compile(r"\[((?:[^\[\]:{}]|\{[^}]*\})*):(?:[^\[\]{}]|\{[^}]*\})*\]")
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")


def clean_rev(text, cv):
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    if cv["brace"] == "drop":
        t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t).replace(",", ".")
    else:
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
    return [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]


def clean(text, cv, codes):
    if cv["rev"]:
        return clean_rev(text, cv)
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<%>", "").replace("<$>", "")
    text = BRK.sub(lambda m: m.group(1), text)
    if cv["brace"] == "drop":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = text.replace("{", "").replace("}", "")
    text = re.sub(r"@\d+;", lambda m: codes.setdefault(m.group(0), chr(0xE000 + len(codes))), text)
    if cv["apos"] == "drop":
        text = text.replace("'", "")
    if cv["gap"] == "split":
        text = text.replace("<->", ".").replace("<~>", ".")
    else:
        text = text.replace("<->", "").replace("<~>", "")
    text = text.replace(",", "." if cv["comma"] == "split" else "")
    out = []
    for w in text.split("."):
        w = w.strip()
        if w:
            out.append(w)
    return out


def load(path, cv):
    pages = {}
    order = []
    cur = None
    codes = {}
    stray = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for ln, raw in enumerate(f, 1):
            line = raw.rstrip("\n")
            if not line.startswith("<f"):
                continue
            m = HDR.match(line)
            if cv["rev"]:
                h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", line)
                if h:
                    pages[h[1]] = dict(lang=h[2], lines=[]); order.append(h[1]); cur = h[1]
                    continue
                m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", line)
                if not m:
                    continue
                if m[1] not in pages:
                    continue
                ws = clean(m[3], cv, codes)
                if ws:
                    pages[m[1]]["lines"].append([tuple(UNIT.findall(w)) for w in ws])
                continue
            if m:
                tags = dict(t[1:].split("=", 1) for t in m.group(2).split() if t.startswith("$") and "=" in t)
                cur = m.group(1)
                pages[cur] = dict(lang=tags.get("L"), lines=[])
                order.append(cur)
                continue
            m = LOC.match(line)
            if not m:
                continue
            page, num, flags, text = m.groups()
            if page != cur:
                continue
            if cv["lines"] == "P" and not re.fullmatch(r"[@+*=~&]?P\w?", flags):
                continue
            ws = clean(text, cv, codes)
            for w in ws:
                for ch in w:
                    if not ("a" <= ch <= "z" or ch == "?" or ord(ch) >= 0xE000):
                        stray[ch] = stray.get(ch, 0) + 1
            pages[cur]["lines"].append([tuple(UNIT.findall(w)) if cv["units"] == "glyph" else tuple(w) for w in ws])
    return pages, order, stray


def classify(a, b, indel="left"):
    la, lb = len(a), len(b)
    if la == lb:
        if a == b:
            return None
        idx = [i for i in range(la) if a[i] != b[i]]
        if len(idx) != 1:
            return None
        i = idx[0]
        pos = "start" if i == 0 else ("end" if i == la - 1 else "mid")
        return "sub at " + pos
    if abs(la - lb) != 1:
        return None
    L, S = (a, b) if la > lb else (b, a)
    m = len(L)
    if indel == "prefix":
        i = 0
        while i < len(S) and S[i] == L[i]:
            i += 1
        if S[i:] != L[i + 1:]:
            return None
        pos = "start" if i == 0 else ("end" if i == m - 1 else "mid")
        return "indel at " + pos
    rng = range(m) if indel == "left" else range(m - 1, -1, -1)
    for i in rng:
        if L[:i] + L[i + 1:] == S:
            pos = "start" if i == 0 else ("end" if i == m - 1 else "mid")
            return "indel at " + pos
    return None


def count(pages, order, lang, cv):
    adj = dict.fromkeys(TYPES, 0)
    far = dict.fromkeys(TYPES, 0)
    npages = nwords = 0
    for p in order:
        pg = pages[p]
        if pg["lang"] != lang:
            continue
        npages += 1
        if cv["cross"]:
            seqs = [[w for ln in pg["lines"] for w in ln]]
        else:
            seqs = pg["lines"]
        for seq in seqs:
            n = len(seq)
            nwords += n
            for i in range(n - 1):
                c = classify(seq[i], seq[i + 1], cv["indel"])
                if c:
                    adj[c] += 1
        # far pairs always on the page's flowing sequence (or per line if cross False)
        for seq in seqs:
            n = len(seq)
            for i in range(n):
                a = seq[i]
                la = len(a)
                for j in range(i + 10, min(n, i + 51)):
                    b = seq[j]
                    if abs(len(b) - la) > 1:
                        continue
                    c = classify(a, b, cv["indel"])
                    if c:
                        far[c] += 1
    return adj, far, npages, nwords


def chi2(adj, far, keymin=0):
    ta, tf = sum(adj.values()), sum(far.values())
    tot = ta + tf
    x = 0.0
    for t in TYPES:
        col = adj[t] + far[t]
        if col == 0 or col < keymin:
            continue
        ea, ef = ta * col / tot, tf * col / tot
        x += (adj[t] - ea) ** 2 / ea + (far[t] - ef) ** 2 / ef
    return x


def rnd(fr, nd):
    q = Decimal(1).scaleb(-nd)
    return Decimal(fr.numerator) / Decimal(fr.denominator)  # placeholder, replaced below


def r(fr, nd):
    q = Decimal(1).scaleb(-nd)
    d = (Decimal(fr.numerator) / Decimal(fr.denominator))
    return d.quantize(q, rounding=ROUND_HALF_UP)


def table(adj, far):
    ta, tf = sum(adj.values()), sum(far.values())
    rows = []
    for t in TYPES:
        sa = Fraction(adj[t], ta) if ta else Fraction(0)
        sf = Fraction(far[t], tf) if tf else Fraction(0)
        ratio = (sa / sf) if sf else None
        ratio_r = (Fraction(r(sa * 100, 1)) / Fraction(r(sf * 100, 1))) if sf and r(sf * 100, 1) != 0 else None
        rows.append((t, adj[t], far[t], sa, sf, ratio, ratio_r))
    rows.sort(key=lambda x: (-x[3], TYPES.index(x[0])))
    return rows


def main():
    dl, out = sys.argv[1], sys.argv[2]
    names = sys.argv[3:] or ["P0"]
    os.makedirs(out, exist_ok=True)
    path = os.path.join(dl, "ivtff", "ZL3b-n.txt")
    for name in names:
        cv = dict(BASE)
        cv.update(VARIANTS[name])
        pages, order, stray = load(path, cv)
        lines = ["variant," + name + "," + repr(sorted(cv.items())).replace(",", ";"),
                 "stray_chars," + repr(sorted(stray.items())).replace(",", ";")]
        for lang in "AB":
            adj, far, npg, nw = count(pages, order, lang, cv)
            x = chi2(adj, far, cv['keymin'])
            lines.append(f"lang,{lang},pages,{npg},words,{nw},adj_pairs,{sum(adj.values())},far_pairs,{sum(far.values())},chi2,{x:.4f}")
            for t, a, f, sa, sf, ra, rr in table(adj, far):
                rs = "" if ra is None else f"{float(ra):.6f}"
                rrs = "" if rr is None else f"{float(rr):.6f}"
                lines.append(f"row,{lang},{t},{a},{f},{float(sa*100):.6f},{float(sf*100):.6f},{rs},{rrs}")
        with open(os.path.join(out, f"{PREFIX}{name}.csv"), "w") as fh:
            fh.write("\n".join(lines) + "\n")
        print("\n".join(lines))


PREFIX = os.environ.get("T1428_PREFIX", "pass1_")

if __name__ == "__main__":
    main()
