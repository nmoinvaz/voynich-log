"""Recount the line-end word-length controls: eligible lines, shuffles, exact null, plants."""
import argparse
import collections
import hashlib
import io
import json
import math
import random
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ADMITTED = "F1 B2 B3 V06 VA VC D1 D2 D3 D4 P1 H1 H2 H3 H4 H5 H7 H9 H11 H12 H13".split()
PLANTED = "B3 D3 H1 ZL3b-A ZL3b-B IT2a-A IT2a-B GC2a-A GC2a-B".split()

ALTO = {
    "L1": "H318", "L2": "CLM13027", "L3": "Latin16195", "L4": "BIS-193", "L5": "Mazarine915",
    "L6": "UBL758", "L7": "PalLat373", "F1": "bnf_fr_412-wauchier", "F2": "bnf_fr_1728",
    "B1": "BnF_Naf_27401", "B2": "BnF_fr_263", "B3": "Lisboa_bibl_nac_13",
}
VIENNA = {
    "V02": "02_-_", "V06": "06_-_", "V17": "17_-_", "V19": "19_-_",
    "VA": "Aeneas_Silvius", "VC": "Cosmas_of_Prague",
}
BERLIN = {"D1": "SBB_PK_Mgf1108", "D2": "SBB_PK_Mgf1413", "D3": "SBB_PK_Mgf516",
          "D4": "UBL_Ms688"}
HERNE = {
    "H1": ("1805", "dialogenGreg1_3 dialogenGreg4"), "H2": ("2485", "regelBened"),
    "H3": ("2849", "handelingenapostelen"), "H4": ("2877", "HadBrief"),
    "H5": ("2879", "HadBrief"), "H6": ("2979", "evangMat"), "H7": ("3091", "tabernRuusbr"),
    "H8": ("941", "HadBrief"), "H9": ("920", "sevenslotenRuus"), "H10": ("8224", "horlogium"),
    "H11": ("256", "evangMath evangLuc evangMarc evangJoh"), "H12": ("857", "evang"),
    "H13": ("ÖNB, 65", "horlogium"),
}

END_PUNCT = ".!?;:·‧"
SPLIT_MARKS = tuple("-‐‑⸗=¬")

# Steps the T663 plan leaves open. Each follows the reviewed code unless named in --blind.
STEPS = ("tokens", "empty-lines", "line-join", "herne-order", "berlin-marks", "punctuation",
         "opener-test", "voynich-pages", "voynich-units", "voynich-unreadable-before", "plant-draws")
BLIND = set()


def local(tag):
    return tag.split("}")[-1]


def manifest(repo, dl):
    paths = []
    for task in ("t641", "t652"):
        for row in (repo / "results" / task / "SHA256SUMS").read_text().splitlines():
            digest, path = row.split("  ", 1)
            if hashlib.sha256((dl / path).read_bytes()).hexdigest() != digest:
                sys.exit("hash differs: " + path)
            paths.append(path)
    return paths


def tokens(text):
    if "tokens" not in BLIND:
        base = unicodedata.normalize("NFD", text.casefold())
        return "".join(c if c.isalpha() else " " for c in base
                       if not unicodedata.category(c).startswith("M")).split()
    out = []
    piece = []
    for ch in text + " ":
        if ch.isspace() or unicodedata.category(ch).startswith("P"):
            word = unicodedata.normalize("NFD", "".join(piece)).casefold()
            word = "".join(c for c in word if c.isalpha())
            if word:
                out.append(word)
            piece = []
        else:
            piece.append(ch)
    return out


def line(raw, toks=None, **extra):
    toks = tokens(raw) if toks is None else toks
    raw = raw.strip()
    base = dict(raw=raw, toks=toks, pilcrow=raw.startswith("¶"), out=False, inn=False)
    base.update(extra)
    return base


# Every loader returns a list of blocks, each (page, [line, ...]).

def read_alto(dl, paths, key):
    blocks = []
    name = ALTO[key]
    files = [p for p in paths if p.startswith("t641_") and p.endswith(".xml")
             and p.split("/")[-2].startswith(name) and "/data/" in p]
    for path in sorted(files):
        root = ET.parse(dl / path).getroot()
        tags = {e.get("ID"): e.get("LABEL") for e in root.iter() if local(e.tag) == "OtherTag"}
        for block in root.iter():
            if local(block.tag) != "TextBlock":
                continue
            zone = tags.get(block.get("TAGREFS"), block.get("TAGREFS"))
            if zone is not None and not zone.startswith("MainZone"):
                continue
            rows = []
            for tl in block:
                if local(tl.tag) != "TextLine":
                    continue
                kind = tags.get(tl.get("TAGREFS"), tl.get("TAGREFS"))
                if kind is not None and kind.split(":")[0] not in ("DefaultLine", "default", "Main"):
                    continue
                if "line-join" in BLIND:
                    text = "".join(el.get("CONTENT", "") if local(el.tag) == "String" else " "
                                   for el in tl if local(el.tag) in ("String", "SP"))
                else:
                    text = " ".join(el.get("CONTENT", "") for el in tl if local(el.tag) == "String")
                rows.append(line(text))
            blocks.append((path, rows))
    return blocks


def read_vienna(dl, paths, key):
    blocks = []
    for path in sorted(p for p in paths if p.startswith("t652_vienna25/src/" + VIENNA[key])
                       and p.endswith(".xml")):
        root = ET.parse(dl / path).getroot()
        for region in root.iter():
            if local(region.tag) != "TextRegion":
                continue
            custom = region.get("custom", "") + str(region.get("type"))
            if "marginalia" in custom:
                continue
            rows = []
            for tl in region:
                if local(tl.tag) != "TextLine":
                    continue
                text = tl.findtext("{*}TextEquiv/{*}Unicode") or ""
                row = line(text)
                row["out"] = row["raw"].endswith("¬")
                rows.append(row)
            blocks.append((path, rows))
    return blocks


def tei_text(el, links):
    if local(el.tag) in ("expan", "note", "del"):
        return ""
    for attr in ("prev", "next"):
        if el.get(attr):
            links.add(attr)
    text = el.text or ""
    for child in el:
        text += tei_text(child, links) + (child.tail or "")
    return text


def read_berlin(dl, key):
    outer = zipfile.ZipFile(dl / "t652_berlin/Faithful_Transcriptions_all_transcriptions.zip")
    inner = zipfile.ZipFile(io.BytesIO(outer.read(BERLIN[key] + ".zip")))
    name = [n for n in inner.namelist() if n.endswith("_all_transcriptions.xml")][0]
    root = ET.fromstring(inner.read(name))
    blocks = []
    for number, surface in enumerate(e for e in root.iter() if local(e.tag) == "surface"):
        rows = []
        for ln in surface.iter():
            if local(ln.tag) != "line":
                continue
            if "berlin-marks" not in BLIND:
                got, prev, nxt = [], False, False
                for w in (e for e in ln.iter() if local(e.tag) == "w"):
                    part = tokens(tei_text(w, set()))
                    if part:
                        if not got:
                            prev = bool(w.get("prev"))
                        got.extend(part)
                        nxt = bool(w.get("next"))
                if got:
                    marker = any(local(e.tag) == "metamark" and e.get("function") == "hyphen"
                                 for e in ln.iter())
                    rows.append(line(tei_text(ln, set()), got, inn=prev, out=nxt or marker,
                                     hyphen=nxt or marker))
                continue
            words = []
            flags = []
            hyphen_end = False
            for el in ln:
                links = set()
                text = tei_text(el, links)
                if local(el.tag) == "metamark":
                    hyphen_end = hyphen_end or el.get("function") == "hyphen"
                    continue
                if text.strip():
                    words.append(" ".join(text.split()))
                    flags.append(links)
                    hyphen_end = text.strip()[-1] in "-=¬⸗"
            row = line(" ".join(words))
            row["inn"] = bool(flags) and "prev" in flags[0]
            row["out"] = hyphen_end or (bool(flags) and "next" in flags[-1])
            row["hyphen"] = hyphen_end
            rows.append(row)
        blocks.append((number, rows))
    return blocks


def xlsx_rows(data):
    book = zipfile.ZipFile(io.BytesIO(data))
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    shared = ["".join(t.text or "" for t in si.iter(ns + "t")) for si in
              ET.fromstring(book.read("xl/sharedStrings.xml")).findall(ns + "si")]
    header = None
    with book.open("xl/worksheets/sheet1.xml") as handle:
        for _, row in ET.iterparse(handle):
            if row.tag != ns + "row":
                continue
            cells = {}
            for c in row:
                col = re.match(r"[A-Z]+", c.get("r")).group()
                kind = c.get("t")
                value = c.findtext(ns + "v")
                if kind == "s":
                    value = shared[int(value)]
                elif kind == "inlineStr":
                    value = "".join(t.text or "" for t in c.iter(ns + "t"))
                cells[col] = value or ""
            row.clear()
            if header is None:
                header = cells
            else:
                yield {name: cells[col] for col, name in header.items() if col in cells}


def read_herne(dl):
    archive = zipfile.ZipFile(dl / "t652_herne/spreadsheets.zip")
    rows = list(xlsx_rows(archive.read("spreadsheets/manuscript_data_metadata.xlsx")))
    out = {}
    sigs = sorted({r.get("codex_sig", "") for r in rows})
    for key, (mark, contents) in HERNE.items():
        match = [s for s in sigs if mark in s]
        if len(match) != 1:
            sys.exit("Herne signature not unique: %s %s" % (key, match))
        chosen = [r for r in rows if r.get("codex_sig") == match[0]
                  and r.get("content") in contents.split()
                  and r.get("region_type", "paragraph") in (("paragraph", "", "None") if "herne-order" in BLIND
                                           else ("paragraph",))
                  and r.get("language") == "middledutch"]
        if "herne-order" in BLIND:
            chosen.sort(key=lambda r: (float(r.get("transkribuspage") or 0), float(r.get("reading_order") or 0)))
        out[key] = [(r.get("transkribuspage"), [line(t) for t in r.get("text", "").splitlines()])
                    for r in chosen if r.get("text", "").strip()]
    return out


def read_endp(dl):
    archive = zipfile.ZipFile(dl / "t652_endp/xml-only.zip")
    blocks = []
    for name in sorted(n for n in archive.namelist() if "LL123" in n and n.endswith(".xml")):
        root = ET.fromstring(archive.read(name))
        for region in root.iter():
            if local(region.tag) != "TextRegion":
                continue
            rows = [line(tl.findtext("{*}TextEquiv/{*}Unicode") or "")
                    for tl in region if local(tl.tag) == "TextLine"]
            if sum(bool(r["toks"]) for r in rows) >= 10 and "dummy" not in region.get("id", ""):
                blocks.append((name, rows))
    return blocks


def vocabulary(texts):
    count = collections.Counter()
    for blocks in texts:
        for _, rows in blocks:
            for row in rows:
                count.update(row["toks"][1:-1])
    return count


def manuscript_lines(blocks, method, vocab):
    """Run the eligibility rules; return the exclusion counts and the kept (page, lengths)."""
    tally = collections.Counter()
    kept = []
    for page, rows in blocks:
        if "empty-lines" in BLIND:
            tally["Physical"] += len(rows)
            tally["No-last"] += sum(not r["toks"] for r in rows)
        rows = [r for r in rows if r["toks"]]
        if "empty-lines" not in BLIND:
            tally["Physical"] += len(rows)
        first = [i == 0 or r["pilcrow"] or r["raw"].startswith("⁋") for i, r in enumerate(rows)]
        dropped = [False] * len(rows)
        for i, row in enumerate(rows):
            if method == "berlin":
                dropped[i] = row["inn"] or (i > 0 and (not first[i] or "berlin-marks" not in BLIND)
                                            and rows[i - 1]["hyphen"])
                continue
            if method == "vienna":
                marks = "¬" if "berlin-marks" not in BLIND else SPLIT_MARKS
                dropped[i] = (i > 0 and (not first[i] or "berlin-marks" not in BLIND)
                              and rows[i - 1]["raw"].endswith(marks))
                continue
            if first[i]:
                continue
            prev = rows[i - 1]
            opener = row["toks"][0]
            joined = prev["toks"][-1] + opener
            if "punctuation" in BLIND:
                open_end = prev["raw"][-1] not in END_PUNCT
            else:
                open_end = not unicodedata.category(prev["raw"][-1]).startswith("P")
            if "opener-test" in BLIND:
                common = vocab[joined] > 0 and vocab[opener] < vocab[joined]
            else:
                common = vocab[joined] > vocab[opener]
            dropped[i] = (prev["raw"].endswith(SPLIT_MARKS) or common
                          or (vocab[opener] == 0 and open_end))
        for i, row in enumerate(rows):
            words = row["toks"][1:] if dropped[i] else row["toks"]
            follow = i + 1 < len(rows)
            if method == "berlin":
                explicit = row["out"]
            elif method == "vienna" and "berlin-marks" not in BLIND:
                explicit = row["raw"].endswith("¬")
            else:
                explicit = row["raw"].endswith(SPLIT_MARKS)
            if not words and "empty-lines" not in BLIND:
                tally["No-last"] += 1
            elif explicit or (follow and not first[i + 1] and dropped[i + 1]):
                tally["Split"] += 1
            elif follow and first[i + 1] and dropped[i + 1] and "berlin-marks" in BLIND:
                tally["Split"] += 1
            elif len(words) < 4:
                tally["Short"] += 1
            elif not follow or first[i + 1]:
                tally["Final"] += 1
            else:
                kept.append((page, [len(w) for w in words]))
    tally["Main"] = len(kept)
    return tally, kept


def ivtff(path, braces, convert=None):
    """Return paragraph units as (page, section, lines); unreadable words are None."""
    names = r"f\w+" if "voynich-pages" in BLIND else r"f\d+[rv]\d?"
    pages = {}
    units = []
    unit = None
    previous = None
    for row in path.read_text(encoding="utf-8" if path.name != "GC2a-n.txt" else "latin-1").splitlines():
        head = re.match(r"<(%s)>\s*(<!.*>)?\s*$" % names, row)
        if head:
            section = re.search(r"\$L=(\w)", head.group(2) or "")
            pages[head.group(1)] = section.group(1) if section else None
            continue
        locus = re.match(r"<(%s)\.\d+,([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)" % names, row)
        if not locus or not locus.group(3).startswith("P"):
            continue
        page, text = locus.group(1), locus.group(4)
        start = "<%>" in text or (locus.group(2) == "@" and "voynich-units" not in BLIND)
        end = "<$>" in text
        text = re.sub(r"<!.*?>", "", text)
        text = re.sub(r"<->|<~>", ".", text)
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
        if braces == "delete":
            text = re.sub(r"\{[^}]*\}", "", text)
        else:
            text = text.replace("{", "").replace("}", "")
        words = []
        for word in re.split(r"[.,]", text):
            word = "".join(word.split())
            if not word:
                continue
            if convert is not None:
                word = "".join(convert.get(u, "?") for u in re.findall(r"@\d{3};|.", word))
            words.append(word if re.fullmatch("[a-z]+", word) else None)
        if not words:
            words = [None]
        if unit is None or start or page != previous:
            unit = (page, pages.get(page), [])
            units.append(unit)
        unit[2].append(words)
        previous = page
        if end:
            unit = None
    return units


def glyphs(word):
    return len(re.findall(r"cth|ckh|cph|cfh|ch|sh|.", word))


def voynich_lines(units, section):
    units = [u for u in units if u[1] == section]
    vocab = collections.Counter()
    for _, _, rows in units:
        for words in rows:
            vocab.update(w for w in words[1:-1] if w)
    tally = collections.Counter()
    kept = []
    for page, _, rows in units:
        dropped = [False] * len(rows)
        for i in range(1, len(rows)):
            opener, before = rows[i][0], rows[i - 1][-1]
            if opener is None or (before is None and "voynich-unreadable-before" not in BLIND):
                continue
            joined = before + opener if before else None
            if "opener-test" in BLIND:
                common = joined is not None and vocab[joined] > 0 and vocab[opener] < vocab[joined]
            else:
                common = joined is not None and vocab[joined] > vocab[opener]
            dropped[i] = common or vocab[opener] == 0
        for i, words in enumerate(rows):
            tally["Physical"] += 1
            follow = i + 1 < len(rows)
            rest = words[1:] if dropped[i] else words
            readable = [w for w in rest if w]
            if not rest or rest[-1] is None:
                tally["No-last"] += 1
            elif follow and dropped[i + 1]:
                tally["Split"] += 1
            elif follow and rows[i + 1][0] is None:
                tally["Unknown"] += 1
            elif len(readable) < 4:
                tally["Short"] += 1
            elif not follow:
                tally["Final"] += 1
            else:
                kept.append((page, [glyphs(w) for w in readable]))
    tally["Main"] = len(kept)
    return tally, kept


def pvariance(values):
    mean = sum(values) / len(values)
    return sum((v - mean) ** 2 for v in values) / len(values)


def contrast(lengths, sd):
    return (lengths[-1] - (sum(lengths) - lengths[-1]) / (len(lengths) - 1)) / sd


def quantile(ordered, q):
    at = q * (len(ordered) - 1)
    low = int(at)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (at - low)


def upper(values, pages, draws, seed):
    """97.5% page bootstrap bound of the line mean."""
    total = collections.defaultdict(float)
    number = collections.Counter()
    for value, page in zip(values, pages):
        total[page] += value
        number[page] += 1
    sums = [(total[p], number[p]) for p in number]
    rng = random.Random(seed)
    means = []
    for _ in range(draws):
        picked = rng.choices(sums, k=len(sums))
        means.append(sum(s for s, _ in picked) / sum(n for _, n in picked))
    means.sort()
    return quantile(means, 0.975)


def measure(name, kept, plant, extra):
    # sorting removes the observed order before anything is scored
    pages = [p for p, _ in kept]
    lines = [sorted(v) for _, v in kept]
    words = [x for v in lines for x in v]
    sd = math.sqrt(pvariance(words))
    total = sum((len(v) / (len(v) - 1)) ** 2 * pvariance(v) / sd ** 2 for v in lines)
    null = math.sqrt(total) / len(lines)
    rng = random.Random(663)
    bases = []
    means = []
    for _ in range(20):
        base = []
        for v in lines:
            v = v[:]
            rng.shuffle(v)
            base.append(v)
        bases.append(base)
        means.append(sum(contrast(v, sd) for v in base) / len(base))
    out = dict(pages=len(set(pages)), lines=len(lines), sd=sd, null=null, means=means,
               low=min(means), high=max(means), passes=sum(abs(m) < 0.02 for m in means))
    if extra:
        many = random.Random(1540)
        hits = 0
        values = []
        for _ in range(extra):
            total = 0.0
            for v in lines:
                pick = v[many.randrange(len(v))]
                n = len(v)
                total += (pick - (sum(v) - pick) / (n - 1)) / sd
            values.append(total / len(lines))
            hits += abs(values[-1]) < 0.02
        q = math.erf(0.02 / (null * math.sqrt(2)))  # chance one shuffle lands inside, normal model
        out["extra"] = dict(draws=extra, inside=hits / extra, sd=math.sqrt(pvariance(values)),
                            model_inside=q, gate_chance=sum(
                                math.comb(20, k) * q ** k * (1 - q) ** (20 - k) for k in (18, 19, 20)))
    if not plant:
        return out
    unit = max(1, round(sd))
    donors = collections.Counter(words)
    want = math.floor(0.3 * len(lines) + 0.5)
    rng = random.Random(1663)
    drops = []
    clearances = []
    passes = feasible = 0
    for base, mean in zip(bases, means):
        able = [i for i, v in enumerate(base) if v[-1] - unit >= 1 and donors[v[-1] - unit]]
        if len(able) < want:
            continue
        feasible += 1
        planted = [v[:] for v in base]
        for i in rng.sample(able, want):
            if "plant-draws" not in BLIND:
                rng.choice(range(donors[base[i][-1] - unit]))  # which donor word
            planted[i][-1] -= unit
        values = [contrast(v, sd) for v in planted]
        drop = mean - sum(values) / len(values)
        bound = upper(values, pages, 2000, 663)
        drops.append(drop)
        clearances.append(mean - bound)
        passes += drop >= 0.2 and bound < mean
    out["plant"] = dict(units=unit, feasible=feasible, min_drop=min(drops),
                        min_clearance=min(clearances), passes=passes,
                        drop_sd=math.sqrt(pvariance(drops)),
                        clearance_sd=math.sqrt(pvariance(clearances)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo", type=Path)
    ap.add_argument("dl", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--braces", choices=("keep", "delete"), default="keep")
    ap.add_argument("--extra", type=int, default=0)
    ap.add_argument("--blind", default="", help="comma list of steps to do the blind way, or all")
    args = ap.parse_args()
    BLIND.update(STEPS if args.blind == "all" else filter(None, args.blind.split(",")))
    if not BLIND <= set(STEPS):
        sys.exit("unknown step")
    paths = manifest(args.repo, args.dl)

    texts = {k: read_alto(args.dl, paths, k) for k in ALTO}
    texts.update({k: read_vienna(args.dl, paths, k) for k in ADMITTED if k in VIENNA})
    texts.update({k: read_berlin(args.dl, k) for k in BERLIN})
    herne = read_herne(args.dl)
    texts.update(herne)
    texts["P1"] = read_endp(args.dl)

    latin = vocabulary(texts[k] for k in "L1 L2 L3 L4 L5 L6 L7 B3".split())
    french = vocabulary(texts[k] for k in "F1 F2 B1 B2".split())
    dutch = vocabulary(herne.values())
    paris = vocabulary([texts["P1"]])

    results = {}
    for key in ADMITTED:
        if key in VIENNA:
            method, vocab = "vienna", None
        elif key in BERLIN:
            method, vocab = "berlin", None
        else:
            method = "guess"
            vocab = {"F": french, "B": latin if key == "B3" else french,
                     "H": dutch, "P": paris}[key[0]]
        tally, kept = manuscript_lines(texts[key], method, vocab)
        results[key] = (tally, kept)

    table = json.loads((args.repo / "results/t442/t442b_tables.json").read_text())["GC"]
    for reading in ("ZL3b", "IT2a", "GC2a"):
        units = ivtff(args.dl / "ivtff" / (reading + "-n.txt"), args.braces,
                      table if reading == "GC2a" else None)
        for section in "AB":
            results[reading + "-" + section] = voynich_lines(units, section)

    out = {}
    for name, (tally, kept) in results.items():
        got = measure(name, kept, name in PLANTED, args.extra)
        got["counts"] = [tally[k] for k in
                         ("Physical", "No-last", "Split", "Unknown", "Short", "Final", "Main")]
        out[name] = got
        print(name, got["counts"], got["pages"], "%.5f %.5f %d" % (
            got["sd"], got["null"], got["passes"]), got.get("plant", {}).get("passes", ""),
            flush=True)
    args.out.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
