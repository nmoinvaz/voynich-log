"""T1448: independent recount of T110 and T116 (prose wrapped to Voynich line widths).

Usage: python -I -B t1448_recount.py DL OUT [--set key=value ...] [--seeds N]
DL = folder holding ivtff/ and bible/. Standard library only.
"""
import sys, os, re, math, random, json, ctypes, xml.etree.ElementTree as ET

OPT = dict(brace="delete", unit="glyph", classes="three", skip1="yes", words=30000, space="no",
           shuf=200, bible="verse", letters="az", paragraph="page", pages="rv1")
SEEDS = 20

def lower_priority():
    try:
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|[a-z]")

def clean_line(txt):
    txt = re.sub(r"<![^>]*>", "", txt)
    txt = re.sub(r"<[^>]*>", "", txt)
    txt = re.sub(r"\[([^\[\]:]*):[^\[\]]*\]", lambda m: m.group(1), txt)
    if OPT["brace"] == "delete":
        txt = re.sub(r"\{[^}]*\}", "", txt)
    else:
        txt = txt.replace("{", "").replace("}", "")
    return txt

def parse_zl(path):
    """returns {'A': [[(words...), para_id]...], 'B': ...} lines in file order"""
    out = {"A": [], "B": []}
    lang = None; page_ok = False; pid = 0; first_on_page = False
    for raw in open(path, encoding="latin-1"):
        raw = raw.rstrip("\n")
        if raw.startswith("<f") and re.match(r"<f\d+[rv]\d?>", raw):
            m = re.search(r"\$L=(\w)", raw)
            lang = m.group(1) if m else None
            pat = r"<f\d+[rv]>" if OPT["pages"] == "rv" else r"<f\d+[rv]\d?>"
            page_ok = bool(re.match(pat, raw)) and lang in ("A", "B")
            first_on_page = True
            continue
        if raw.startswith("<f") and "," not in raw.split(">")[0]:
            page_ok = False
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=])(P\w?)>\s*(.*)$", raw)
        if not m or not page_ok:
            continue
        marker, body = m.group(3), m.group(5)
        starts = "<%>" in re.sub(r"<![^>]*>", "", body) or first_on_page
        if OPT["paragraph"] == "para" and marker in "@*":
            pass
        first_on_page = False
        if starts:
            pid += 1
        txt = clean_line(body)
        words = []
        for w in re.split(r"[.,\s]+", txt):
            if not w:
                continue
            if re.fullmatch(r"(?:[a-z]|@\d+;)+", w):
                words.append(w)
        if words:
            out[lang].append((tuple(words), pid if OPT["paragraph"] == "para" else m.group(1)))
        else:
            pass
    return out

def glyphs(w):
    return GLYPH.findall(w) if OPT["unit"] == "glyph" else list(w)

def line_width(words):
    if OPT["unit"] == "glyph":
        return sum(len(glyphs(w)) for w in words)
    return sum(len(re.sub(r"@\d+;", "#", w)) for w in words)

# ---------- measures on a list of (words, para) lines ----------
def entropy(counter):
    n = sum(counter.values())
    return -sum(c / n * math.log2(c / n) for c in counter.values() if c)

def mi_pairs(pairs):
    n = len(pairs)
    ca = {}; cb = {}; cab = {}
    for a, b in pairs:
        ca[a] = ca.get(a, 0) + 1; cb[b] = cb.get(b, 0) + 1
        cab[(a, b)] = cab.get((a, b), 0) + 1
    s = 0.0
    for (a, b), c in cab.items():
        s += c / n * math.log2(c * n / (ca[a] * cb[b]))
    return s

def edge_info(lines):
    res = {}
    for which in ("first", "last"):
        obs = []
        for words, _ in lines:
            if OPT["skip1"] == "yes" and len(words) < 2:
                continue
            L = len(words)
            for i, w in enumerate(words):
                g = glyphs(w)
                sym = g[0] if which == "first" else g[-1]
                if OPT["classes"] == "three":
                    cls = 0 if i == 0 else (2 if i == L - 1 else 1)
                else:
                    cls = (i == 0) if which == "first" else (i == L - 1)
                obs.append((cls, sym))
        n = len(obs)
        cs = {}; ss = {}; css = {}
        for c, s in obs:
            cs[c] = cs.get(c, 0) + 1; ss[s] = ss.get(s, 0) + 1
            css[(c, s)] = css.get((c, s), 0) + 1
        mi = sum(v / n * math.log2(v * n / (cs[c] * ss[s])) for (c, s), v in css.items())
        res[which] = mi / entropy(ss)
    return res

def coupling(lines, seed):
    rng = random.Random(seed)
    within = []; across = []
    for i, (words, pid) in enumerate(lines):
        for a, b in zip(words, words[1:]):
            within.append((glyphs(a)[-1], glyphs(b)[0]))
        if i + 1 < len(lines) and lines[i + 1][1] == pid:
            across.append((glyphs(words[-1])[-1], glyphs(lines[i + 1][0][0])[0]))
    k = len(across)
    wsample = rng.sample(within, k) if len(within) > k else list(within)
    def excess(pairs):
        real = mi_pairs(pairs)
        seconds = [b for _, b in pairs]
        tot = 0.0
        for _ in range(OPT["shuf"]):
            rng.shuffle(seconds)
            tot += mi_pairs([(a, b) for (a, _), b in zip(pairs, seconds)])
        return real - tot / OPT["shuf"]
    ew = excess(wsample); ea = excess(across)
    return dict(within_all=len(within), across=k, ew=ew, ea=ea, kept=ea / ew if ew else float("nan"))

# ---------- Bible ----------
def load_bible(path):
    root = ET.parse(path).getroot()
    words = []
    for seg in root.iter("seg"):
        t = (seg.text or "").lower()
        if OPT["letters"] == "az":
            ws = re.findall(r"[a-z]+", t)
        else:
            ws = re.findall(r"[^\W\d_]+", t)
        words.extend(ws)
        if len(words) >= OPT["words"]:
            break
    return words[:OPT["words"]]

def wrap(words, widths, seed):
    rng = random.Random(seed)
    lines = []; i = 0; n = len(words)
    sp = 1 if OPT["space"] == "yes" else 0
    while i < n:
        W = rng.choice(widths)
        cur = [words[i]]; tot = len(words[i]); i += 1
        while i < n and tot + len(words[i]) + sp <= W:
            tot += len(words[i]) + sp; cur.append(words[i]); i += 1
        lines.append((tuple(cur), 0))
    return lines

def pct(x):
    return round(100 * x, 1)

def main():
    args = sys.argv[1:]
    DL, OUT = args[0], args[1]
    seeds = SEEDS
    i = 2
    while i < len(args):
        if args[i] == "--set":
            k, v = args[i + 1].split("=", 1)
            OPT[k] = int(v) if v.isdigit() else v; i += 2
        elif args[i] == "--seeds":
            seeds = int(args[i + 1]); i += 2
        else:
            raise SystemExit("bad arg " + args[i])
    lower_priority()
    os.makedirs(OUT, exist_ok=True)
    zl = parse_zl(os.path.join(DL, "ivtff", "ZL3b-n.txt"))
    res = {"opt": dict(OPT), "voynich": {}, "wrap": {}}
    for sec in ("A", "B"):
        lines = zl[sec]
        widths = [line_width(w) for w, _ in lines]
        ei = edge_info(lines)
        cp = coupling(lines, 1448)
        res["voynich"][sec] = dict(lines=len(lines), words=sum(len(w) for w, _ in lines),
                                   wpl=round(sum(len(w) for w, _ in lines) / len(lines), 2),
                                   across=cp["across"], first=pct(ei["first"]), last=pct(ei["last"]),
                                   kept=round(100 * cp["kept"], 1), ew=round(cp["ew"], 4), ea=round(cp["ea"], 4),
                                   w_mean=round(sum(widths) / len(widths), 2))
    for lang, fn in (("Latin", "Latin.xml"), ("Italian", "Italian.xml")):
        bw = load_bible(os.path.join(DL, "bible", fn))
        for sec in ("A", "B"):
            widths = [line_width(w) for w, _ in zl[sec]]
            rows = []
            for s in range(1, seeds + 1):
                lines = wrap(bw, widths, s)
                ei = edge_info(lines); cp = coupling(lines, 1000 + s)
                rows.append(dict(seed=s, lines=len(lines), across=cp["across"], first=ei["first"],
                                 last=ei["last"], kept=cp["kept"], ew=cp["ew"], ea=cp["ea"]))
            res["wrap"][f"{lang} {sec}"] = rows
    with open(os.path.join(OUT, "blind.json"), "w", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    def mean(x): return sum(x) / len(x)
    for k, rows in res["wrap"].items():
        print(k, "lines", rows[0]["lines"], "across", rows[0]["across"],
              "last %.2f first %.2f" % (100 * mean([r["last"] for r in rows]), 100 * mean([r["first"] for r in rows])),
              "kept(seed1) %.0f%%" % (100 * rows[0]["kept"]), "mean kept %.0f%%" % (100 * mean([r["kept"] for r in rows])))
    print(json.dumps(res["voynich"], sort_keys=True))

if __name__ == "__main__":
    main()
