"""T1512: independent recount of T055 (neighbor-relative excess in list-like genres, T054 measure).
Usage: t1512_recount.py DL SRC OUT [--set key=value ...]
DL = dl folder (bible, ivtff); SRC = folder holding apicius/, dioscorides/, magic/; OUT = new output folder.
Standard library only. Nothing from the reviewed scripts is imported."""
import csv, html, math, os, random, re, sys, unicodedata
import xml.etree.ElementTree as ET

SET = dict(brace="delete", loci="P", notes="keep", window="page", lastpage="keep",
           narrative="gen", voy_q="keep", edit="char", extra="100", skipjur="0", script="any", dtok="reviewed",
           gnorm="nfc", glower="1", granges="all", voy_at="keep", lat="jv", jur="reviewed", voyl="reviewed", shuf="own")
RESEARCH = "../../voynich-research/research/2026-11-18-opcheor-paralleles/latin/vers.tsv"
PAGE = 300
THORN = chr(0xfe)
WIN = 10


def lower_priority():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


LET = re.compile(r"[^\W\d_][\u0300-\u036f]*")


def words(text):
    text = unicodedata.normalize("NFC", text).lower()
    out, cur = [], []
    for ch in text:
        cat = unicodedata.category(ch)
        if cat[0] == "L" or (cat == "Mn" and cur):
            cur.append(ch)
        else:
            if cur:
                out.append("".join(cur)); cur = []
    if cur:
        out.append("".join(cur))
    return out


def strip_html(s):
    return html.unescape(re.sub(r"<[^>]+>", " ", s))


def rd(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def load_bible(dl):
    s = rd(os.path.join(dl, "bible", "Latin.xml"))
    return [(b, int(c), int(v), html.unescape(t)) for b, c, v, t in
            re.findall(r"<seg id='b\.(\w+)\.(\d+)\.(\d+)' type='verse'>(.*?)</seg>", s, flags=re.S)]


def bible_words(verses, sel):
    out = []
    for b, c, v, t in verses:
        if sel(b, c):
            out += words(t)
    return out


def load_dioscorides(src, notes):
    if SET["dtok"] == "reviewed":
        t = rd(os.path.join(src, "dioscorides", "dioscorides.xml"))
        if notes == "drop":
            t = re.sub(r"<note[^>]*>.*?</note>", " ", t, flags=re.S)
        t = html.unescape(re.sub(r"<[^>]*>", " ", t.split("<text", 1)[1]))
        t = "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")
        return re.findall(r"[α-ως]+", t)
    if SET["dtok"].startswith("file"):
        raw = rd(os.path.join(src, "dioscorides", "dioscorides.xml"))
        if notes == "drop":
            raw = re.sub(r"<note[^>]*>.*?</note>", " ", raw, flags=re.S)
        t = html.unescape(re.sub(r"<[^>]+>", "" if SET["dtok"].endswith("0") else " ", raw))
        if "greek" in SET["dtok"]:
            t = unicodedata.normalize("NFC", t).lower()
            return re.findall(r"[Ͱ-Ͽἀ-῿̀-ͯ]+", t)
        return words(t)
    root = ET.fromstring(rd(os.path.join(src, "dioscorides", "dioscorides.xml")).encode("utf-8"))
    body = None
    for el in root.iter():
        if el.tag.split("}")[-1] == "body":
            body = el
            break
    out = []

    def walk(el):
        tag = el.tag.split("}")[-1]
        if tag == "note" and notes == "drop":
            if el.tail:
                out.append(el.tail)
            return
        if el.text:
            out.append(el.text)
        for ch in el:
            walk(ch)
            # tail belongs to the parent flow
        if el.tail:
            out.append(el.tail)
    # iterate children of body, body text first
    if body.text:
        out.append(body.text)
    for ch in body:
        walk(ch)
    txt = " ".join(out)
    if SET["dtok"] == "greekx":
        t = unicodedata.normalize("NFD" if SET["gnorm"] in ("nfd", "strip") else "NFC", txt)
        if SET["gnorm"] == "strip":
            t = "".join(c for c in t if unicodedata.category(c) != "Mn")
        if SET["glower"] == "1":
            t = t.lower()
        rng = r"Ͱ-Ͽἀ-῿̀-ͯ" if SET["granges"] == "all" else r"Ͱ-Ͽ̀-ͯ"
        return re.findall("[" + rng + "]+", t)
    if SET["dtok"] == "ws":
        return [w for w in unicodedata.normalize("NFC", txt).lower().split()]
    if SET["dtok"] == "alnum":
        return re.findall(r"[^\W_]+", unicodedata.normalize("NFC", txt).lower())
    if SET["dtok"] == "wsgreek":
        return [w for w in unicodedata.normalize("NFC", txt).lower().split()
                if re.search(r"[Ͱ-Ͽἀ-῿]", w)]
    if SET["script"] == "greek":
        txt = unicodedata.normalize("NFC", txt).lower()
        return re.findall(r"[Ͱ-Ͽἀ-῿̀-ͯ]+", txt)
    return words(txt)


def az(text):
    return re.findall(r"[a-z]+", text.casefold().replace("j", "i").replace("v", "u"))


def jur_words(path):
    with open(path, "rb") as f:
        t = f.read().decode("latin-1")
    t = re.sub(r"\[[^\]]*\]|<[^>]*>", " ", t.replace("-|", "").replace("-\n", ""))
    t = html.unescape(t).casefold().replace(THORN + " e", "the")
    return re.findall("[a-z" + THORN + "]+", t)


def load_texts(dl, src):
    T = {}
    raw = [rd(os.path.join(src, "apicius", "apicius%d.shtml" % i)) for i in range(1, 6)]
    if SET["lat"] == "jv":
        T["Apicius"] = []
        for i in range(1, 6):
            with open(os.path.join(src, "apicius", "apicius%d.shtml" % i), "rb") as f:
                t = f.read().decode("latin-1")
            T["Apicius"] += az(html.unescape(re.sub(r"<[^>]*>", " ", t)))
    else:
        T["Apicius"] = [w for s in raw for w in words(strip_html(s))]
    rows = list(csv.reader(open(RESEARCH if os.path.exists(RESEARCH) else os.path.join(dl, "..", RESEARCH),
                                encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
    if SET["lat"] == "jv":
        T["Macer"] = [w for r in rows[1:] for w in az(r[6])]
    else:
        T["Macer"] = [w for r in rows[1:] for w in words(r[6])]
    T["Dioscorides"] = load_dioscorides(src, SET["notes"])[:30000]
    if SET["jur"] == "reviewed":
        j = jur_words(os.path.join(src, "magic", "juratus.htm"))
    else:
        j = words(strip_html(rd(os.path.join(src, "magic", "juratus.htm"))))
    k = int(SET["skipjur"])
    T["Liber iuratus"] = j[k:k + 30000]
    V = load_bible(dl)
    T["Genealogies"] = bible_words(V, lambda b, c: b == "1CH" and 1 <= c <= 9)
    T["Census lists"] = bible_words(V, lambda b, c: b == "NUM" and c in (1, 2, 3, 7, 26))
    T["Psalms"] = bible_words(V, lambda b, c: b == "PSA" and c in (118, 119, 135, 136))
    nar = SET["narrative"]
    if nar == "gen":
        T["Latin narrative"] = bible_words(V, lambda b, c: True)[:30000]
    elif nar == "gen-exo":
        T["Latin narrative"] = bible_words(V, lambda b, c: b in ("GEN", "EXO"))[:30000]
    elif nar == "hist":
        T["Latin narrative"] = bible_words(V, lambda b, c: b in ("JOS", "JDG", "1SA", "2SA", "1KI", "2KI"))[:30000]
    elif nar == "gospels":
        T["Latin narrative"] = bible_words(V, lambda b, c: b in ("MAT", "MAR", "LUK", "JOH", "ACT"))[:30000]
    PG = {n: pages_of(len(w)) for n, w in T.items()}
    return T, PG


def pages_of(n):
    cuts = list(range(0, n, PAGE))
    out = [(a, min(a + PAGE, n)) for a in cuts]
    if SET["lastpage"] == "drop" and len(out) > 1 and out[-1][1] - out[-1][0] < PAGE:
        out = out[:-1]
    return out


BR = re.compile(r"\{[^}]*\}")
ALT = re.compile(r"\[([^:\]]*):[^\]]*\]")
LOC = re.compile(r"^<(f\d+[rv]\d*)\.(\d+)[^,>]*,([^>]*)>\s*(.*)$")
HDR = re.compile(r"^<(f\d+[rv]\d*)>\s*<!(.*)>")


def load_voynich_reviewed(dl):
    lang, pg = {}, {}
    for raw in open(os.path.join(dl, "ivtff", "ZL3b-n.txt"), encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        if SET["brace"] == "delete":
            t = re.sub(r"\{[^}]*\}", "", t)
        else:
            t = re.sub(r"\{([^}]*)\}", r"\1", t)
        t = t.replace(",", ".")
        ws = [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
        if ws and lang.get(m[1]):
            pg.setdefault((lang[m[1]], m[1]), []).extend(ws)
    out = {"A": [], "B": []}
    for (l, p), ws in pg.items():
        out[l].append((p, ws))
    return out


def load_voynich(dl):
    if SET["voyl"] == "reviewed":
        return load_voynich_reviewed(dl)
    pages = {"A": [], "B": []}
    cur, lang = None, None
    for line in rd(os.path.join(dl, "ivtff", "ZL3b-n.txt")).splitlines():
        if line.startswith("#"):
            continue
        m = HDR.match(line)
        if m:
            cur = m.group(1)
            lm = re.search(r"\$L=(\S)", m.group(2))
            lang = lm.group(1) if lm else None
            if lang in pages:
                pages[lang].append((cur, []))
            continue
        m = LOC.match(line)
        if not m or lang not in pages:
            continue
        ltype = m.group(3).lstrip("@+*=;&-")
        if SET["loci"] == "P" and not ltype.startswith("P"):
            continue
        txt = re.sub(r"<![^>]*>", "", m.group(4))
        txt = re.sub(r"<[^>]*>", " ", txt)
        if SET["brace"] == "delete":
            txt = BR.sub("", txt)
        else:
            txt = txt.replace("{", "").replace("}", "")
        txt = ALT.sub(r"\1", txt)
        if SET["voy_q"] == "split":
            txt = txt.replace("?", " ")
        for w in re.split(r"[.,\s]+", txt):
            w = w.strip("-=")
            if SET["voy_q"] == "strip":
                w = w.replace("?", "")
            if not w:
                continue
            if "?" in w and SET["voy_q"] == "drop":
                continue
            if "@" in w and SET["voy_at"] == "drop":
                continue
            pages[lang][-1][1].append(w)
    return pages


def build_rel(types):
    idx = {t: i for i, t in enumerate(types)}
    rel = [set() for _ in types]
    sub = {}
    for t, i in idx.items():
        for p in range(len(t)):
            sub.setdefault(t[:p] + "\0" + t[p + 1:], []).append(i)
        for p in range(len(t)):
            d = t[:p] + t[p + 1:]
            if d in idx:
                rel[i].add(idx[d]); rel[idx[d]].add(i)
    for k, lst in sub.items():
        if len(lst) > 1:
            for a in lst:
                for b in lst:
                    if a != b:
                        rel[a].add(b)
    return idx, [frozenset(r) for r in rel]


def share(ids, rel, spans, window):
    hit = 0
    n = len(ids)
    if window == "stream":
        for i in range(n):
            r = rel[ids[i]]
            if r and not r.isdisjoint(ids[max(0, i - WIN):i]):
                hit += 1
    else:
        for a, b in spans:
            for i in range(a, b):
                r = rel[ids[i]]
                if r and not r.isdisjoint(ids[max(a, i - WIN):i]):
                    hit += 1
    return 100.0 * hit / n


def shuffled(ids, spans, seed):
    rng = random.Random(seed)
    out = list(ids)
    for a, b in spans:
        seg = out[a:b]
        rng.shuffle(seg)
        out[a:b] = seg
    return out


def shuffled_sample(ids, spans, seed):
    rng = random.Random(seed)
    out = list(ids)
    for a, b in spans:
        out[a:b] = rng.sample(out[a:b], b - a)
    return out


def measure(name, toks, spans, extra):
    types = sorted(set(toks))
    idx, rel = build_rel(types)
    ids = [idx[w] for w in toks]
    real = share(ids, rel, spans, SET["window"])
    if SET["shuf"] == "reviewed":
        five = [share(shuffled_sample(ids, spans, k), rel, spans, SET["window"]) for k in range(5)]
    else:
        five = [share(shuffled(ids, spans, "1512:%s:%d" % (name, k)), rel, spans, SET["window"]) for k in range(1, 6)]
    more = [share(shuffled(ids, spans, "1512:%s:%d" % (name, k)), rel, spans, SET["window"]) for k in range(6, 6 + extra)]
    m5 = sum(five) / 5
    mm = sum(more) / len(more) if more else float("nan")
    sd = math.sqrt(sum((x - mm) ** 2 for x in more) / (len(more) - 1)) if len(more) > 1 else float("nan")
    return dict(name=name, words=len(toks), types=len(types), pages=len(spans), real=real, shuf5=m5,
                excess=real - m5, expected=real - mm, sd=sd, se=sd / math.sqrt(5), five=five)


def main():
    args = sys.argv[1:]
    i = 0
    pos = []
    while i < len(args):
        if args[i] == "--set":
            k, v = args[i + 1].split("=", 1)
            assert k in SET, k
            SET[k] = v
            i += 2
        else:
            pos.append(args[i]); i += 1
    dl, src, out = pos
    os.makedirs(out, exist_ok=True)
    lower_priority()
    T, PG = load_texts(dl, src)
    rows = []
    extra = int(SET["extra"])
    for name in ["Apicius", "Macer", "Dioscorides", "Liber iuratus", "Genealogies", "Census lists", "Psalms", "Latin narrative"]:
        rows.append(measure(name, T[name], PG[name], extra))
    V = load_voynich(dl)
    for lang in "AB":
        toks, spans = [], []
        for pg, ws in V[lang]:
            if ws:
                spans.append((len(toks), len(toks) + len(ws)))
                toks += ws
        rows.append(measure("Voynich " + lang, toks, spans, extra))
    with open(os.path.join(out, "shares.csv"), "w", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["text", "words", "types", "pages", "real_share", "shuf5_mean", "excess", "expected_excess", "sd_one_shuffle", "se_mean5", "five_shuffles"])
        for r in rows:
            w.writerow([r["name"], r["words"], r["types"], r["pages"], "%.4f" % r["real"], "%.4f" % r["shuf5"],
                        "%+.4f" % r["excess"], "%+.4f" % r["expected"], "%.4f" % r["sd"], "%.4f" % r["se"],
                        " ".join("%.4f" % x for x in r["five"])])
    with open(os.path.join(out, "settings.txt"), "w", newline="\n") as f:
        for k in sorted(SET):
            f.write("%s=%s\n" % (k, SET[k]))
    for r in rows:
        print("%-16s words %6d pages %3d real %.2f shuf %.2f excess %+.2f (expected %+.2f, se %.3f)" %
              (r["name"], r["words"], r["pages"], r["real"], r["shuf5"], r["excess"], r["expected"], r["se"]))


if __name__ == "__main__":
    main()
