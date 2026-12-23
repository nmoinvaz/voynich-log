"""T1465 ZL/IT2a line parser and gap builder (standard library only)."""
import re, itertools

GL = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")
HDR = re.compile(r"<(f[0-9a-z]+)>\s+<!(.*)>")
LOC = re.compile(r"<(f[0-9a-z]+)\.(\d+)([a-z]*),([^>]*)>\s+(.*)")
LOC2 = re.compile(r"<(f[0-9a-z]+)\.(\d+)([a-z]*)(?:,([^>]*))?>\s+(.*)")


def split_line(text, opt):
    """Return list of words (glyph lists) and list of separators between them."""
    t = re.sub(r"<%>|<\$>", "", text)
    t = re.sub(r"<![^>]*>", "", t)
    # alternatives: first (or second) alternative
    pick = 1 if opt.get("alt2") else 0
    def alt(m):
        parts = m.group(1).split(":")
        return parts[min(pick, len(parts) - 1)]
    for _ in range(3):
        t = re.sub(r"\[([^\[\]]*)\]", alt, t)
    if opt.get("keep_braces"):
        t = t.replace("{", "").replace("}", "")
    else:
        t = re.sub(r"\{[^}]*\}", "", t)
    t = t.replace("<~>", "<->")
    toks = re.split(r"(<->|\.|,)", t)
    words, seps, cur, pend = [], [], None, []
    # build words separated by separators; empty words are skipped and separators merge
    cur_sep = []
    first = True
    for tok in toks:
        if tok in ("<->", ".", ","):
            cur_sep.append(tok)
            continue
        w = tok
        if opt.get("apos_glyph"):
            g = GL.findall(w)
        else:
            g = GL.findall(w.replace("'", ""))
        if not g:
            continue
        if "?" in g and opt.get("drop_q"):
            # unreadable word: kept as a barrier token
            g = ["?"] + [x for x in g if x != "?"]
        if words:
            s = merge(cur_sep)
            seps.append(s)
        words.append(g)
        cur_sep = []
    return words, seps


def merge(cs):
    if "<->" in cs:
        return "D"
    if "," in cs:
        return ","
    return "."


def load(path, opt):
    pages = {}  # id -> dict(L, lines)
    order = []
    cur = None
    for raw in open(path, encoding="latin-1"):
        raw = raw.rstrip("\n")
        if raw.startswith("#"):
            continue
        m = HDR.match(raw)
        if m:
            cur = m.group(1)
            attrs = dict(re.findall(r"\$(\w)=(\S+)", m.group(2)))
            pages[cur] = {"attrs": attrs, "lines": []}
            order.append(cur)
            continue
        m = LOC2.match(raw)
        if m and cur:
            pid, num, sub, tag, text = m.groups()
            tag = tag or ""
            pages[cur]["lines"].append({"tag": tag, "text": text, "num": int(num)})
    return pages, order


def paragraph_lines(pages, order, opt):
    """Yield dict per P line: page, lang, words, seps, final flag, idx."""
    out = []
    for pid in order:
        pg = pages[pid]
        L = pg["attrs"].get("L")
        for ln in pg["lines"]:
            tag = ln["tag"]
            if len(tag) < 2 or tag[1] != "P":
                continue
            words, seps = split_line(ln["text"], opt)
            final = ln["text"].rstrip().endswith("<$>")
            if opt.get("final_by_marker"):
                final = tag[0] == "="
            out.append({"page": pid, "lang": L, "words": words, "seps": seps,
                        "final": final, "num": ln["num"], "tag": tag})
    return out


def build_gaps(lines, opt):
    """Gap records for lines of >= minw words.  pos in first/mid/k2/k1."""
    minw = opt.get("minw", 5)
    cap = opt.get("cap", 8)
    gaps = []
    for ln in lines:
        w, s = ln["words"], ln["seps"]
        n = len(w)
        if n < minw:
            continue
        if opt.get("lang_ab", True) and ln["lang"] not in ("A", "B"):
            continue
        glen = sum(len(x) for x in w) + n - 1
        for i, sep in enumerate(s):  # gap i is between word i and word i+1
            if sep == "D" and not opt.get("D_space"):
                continue
            nxt = i + 1
            if nxt == n - 1:
                pos = "k1"
            elif nxt == n - 2:
                pos = "k2"
            elif i == 0:
                pos = "first"
            else:
                pos = "mid"
            lw = len(w[nxt])
            if opt.get("bins"):
                lenc = 0 if lw <= 2 else 1 if lw <= 4 else 2 if lw <= 6 else 3
            else:
                lenc = min(lw, cap)
            gaps.append({"page": ln["page"], "lang": ln["lang"], "line": (ln["page"], ln["num"]),
                         "pos": pos, "u": sep == ",", "L": w[i][-1], "R": w[nxt][0],
                         "len": lenc, "glen": glen, "final": ln["final"]})
    return gaps


# ---------------- second pass: conventions read from the reviewed code (own implementation)
import statistics, collections
LOCC = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
TOKC = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def code_lines(path, keep_braces=True):
    lang, out = {}, []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = LOCC.match(raw)
        if not m or not lang.get(m[1]):
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1", t) if keep_braces else re.sub(r"\{[^}]*\}", "", t)
        toks, sep, gap = [], "", False
        for x in re.split(r"([.,])", t):
            if x in (".", ","):
                if not (x == "," and sep in ("gap", ".")):
                    sep = "gap" if sep == "gap" else x
                continue
            if not x:
                continue
            if x == "GAP":
                sep = "gap" if toks else ""
                gap = gap or bool(toks)
                continue
            toks.append((sep if toks else "", TOKC.findall(x) if re.fullmatch(r"[a-z]+", x) else None))
            sep = ""
        if toks:
            chars = sum(len(re.sub(r"[^a-z?]", "", x)) for x in re.split(r"[.,]", t) if x != "GAP") + len(toks) - 1
            out.append(dict(lg=lang[m[1]], page=m[1], toks=toks, chars=chars, start=start, end=end, gap=gap))
    for i, l in enumerate(out):
        l["pfirst"] = l["start"] or i == 0 or out[i - 1]["page"] != l["page"] or out[i - 1]["end"]
        l["plast"] = l["end"] or i == len(out) - 1 or out[i + 1]["page"] != l["page"] or out[i + 1]["start"]
    return out


def code_gaps(L, lgs=("A", "B"), short=False):
    by = collections.defaultdict(list)
    for l in L:
        if l["lg"] in lgs and not l["plast"]:
            by[l["page"]].append(l["chars"])
    med = {p: statistics.median(v) for p, v in by.items()}
    out = []
    for l in L:
        if l["lg"] not in lgs or l["gap"] or l["page"] not in med:
            continue
        fill = l["chars"] / med[l["page"]]
        if short:
            if not (l["plast"] and not l["pfirst"] and fill <= .6):
                continue
        elif l["plast"]:
            continue
        t = l["toks"]
        n = len(t)
        for j in range(2, n):
            (_, a), (s, b) = t[j - 1], t[j]
            if a is None or b is None or s not in (".", ","):
                continue
            pos = "k1" if j == n - 1 else "k2" if j == n - 2 else "mid"
            lb = 0 if len(b) <= 2 else 1 if len(b) <= 4 else 2
            out.append({"page": l["page"], "lang": l["lg"], "pos": pos, "hi": fill >= 1,
                        "L": a[-1], "R": b[0], "len": lb, "u": s == ","})
    return out
