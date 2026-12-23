"""T1539: recount of T641. Usage: t1539_recount.py DL OUTDIR

blind.json follows the plan. recount.json adds the conventions read in the reviewed code, and
unstated.json drops one of them at a time.
"""

import hashlib
import json
import math
import random
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from fractions import Fraction
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MANIFEST_SHA = "6fa19e9ea250a436f0162e020a9c4a52bd5d0f09fb7757d6581a6822120f7c11"
FOLDERS = {
    "H318": "L1", "CLM13027": "L2", "Latin16195": "L3", "BIS-193": "L4", "Mazarine915": "L5",
    "UBL758": "L6", "PalLat373": "L7", "bnf_fr_412-wauchier": "F1", "bnf_fr_1728": "F2",
    "BnF_Naf_27401": "B1", "BnF_fr_263": "B2", "Lisboa_bibl_nac_134": "B3",
    "Lisboa_bibl_nac_135": "B3",
}
IDS = ["L1", "L2", "L3", "L4", "L5", "L6", "L7", "F1", "F2", "B1", "B2", "B3"]
LATIN = {"L1", "L2", "L3", "L4", "L5", "L6", "L7", "B3"}
HYPHENS = ("-", "‐", "‑", "⸗", "=")
TERMINAL = (".", ";", ":", "!", "?", "·")
PILCROWS = ("¶", "⁋", "⸿")
CODE = ("any_punctuation", "not_sign", "two_pilcrows", "casefold_first", "rng_sample",
        "skip_fros", "drop_wordless_start")
NS = "{http://www.loc.gov/standards/alto/ns-v4#}"


def read_manifest(dl):
    manifest = REPO / "results/t641/SHA256SUMS"
    raw = manifest.read_bytes()
    entries = [line.split(None, 1) for line in raw.decode().splitlines()]
    bad = [name for digest, name in entries
           if hashlib.sha256((dl / name).read_bytes()).hexdigest() != digest]
    info = {"files": len(entries), "hash_mismatches": len(bad),
            "manifest_ok": hashlib.sha256(raw).hexdigest() == MANIFEST_SHA}
    return [name for _, name in entries if name.endswith(".xml")], info


def tokens(text, use):
    if "casefold_first" in use:
        text = text.casefold()
    plain = "".join(c for c in unicodedata.normalize("NFD", text)
                    if not unicodedata.category(c).startswith("M"))
    if "casefold_first" not in use:
        plain = plain.casefold()
    out, run = [], []
    for c in plain:
        if c.isalpha():
            run.append(c)
        elif run:
            out.append("".join(run))
            run = []
    if run:
        out.append("".join(run))
    return out


def read_blocks(path, use):
    root = ET.parse(path).getroot()
    labels = {t.get("ID"): t.get("LABEL") for t in root.iter(NS + "OtherTag")}
    for block in root.iter(NS + "TextBlock"):
        label = labels.get(block.get("TAGREFS"))
        if label is not None and not label.startswith("MainZone"):
            continue
        lines = []
        for line in block.iter(NS + "TextLine"):
            if labels.get(line.get("TAGREFS")) not in (None, "DefaultLine", "Main"):
                continue
            text = " ".join(s.get("CONTENT", "") for s in line.iter(NS + "String")).strip()
            words = tokens(text, use)
            if words:
                lines.append((text, words))
        yield lines


def read_manuscripts(dl, names, use):
    blocks = {i: [] for i in IDS}
    for name in names:
        blocks[FOLDERS[Path(name).parent.name]].extend(read_blocks(dl / name, use))
    return blocks


def vocabularies(blocks):
    vocab = {True: Counter(), False: Counter()}
    for ident, bs in blocks.items():
        for block in bs:
            for _, words in block:
                vocab[ident in LATIN].update(words[1:-1])
    return vocab


def split_filter(bs, vocab, use):
    hyphens = HYPHENS + (("¬",) if "not_sign" in use else ())
    pilcrows = PILCROWS[:2] if "two_pilcrows" in use else PILCROWS
    counts = Counter()
    tested = []
    for block in bs:
        for i, (text, words) in enumerate(block):
            counts["lines"] += 1
            if i == 0 or text.startswith(pilcrows):
                counts["first"] += 1
                continue
            before_text, before = block[i - 1]
            head = words[0]
            joined = before[-1] + head
            reason = None
            end = before_text.rstrip()
            if "any_punctuation" in use:
                terminal = unicodedata.category(end[-1]).startswith("P")
            else:
                terminal = end.endswith(TERMINAL)
            if end.endswith(hyphens):
                reason = "marked"
            elif vocab[joined] > 0 and vocab[head] < vocab[joined]:
                reason = "joined"
            elif vocab[head] == 0 and not terminal:
                reason = "rare"
            if reason:
                counts[reason] += 1
                words = words[1:]
            if words:
                tested.append(words)
            else:
                counts["empty"] += 1
    return counts, tested


def moments(lines):
    """Per letter: word total, E, V, lines made only of it, lines holding it."""
    total, forced, holding = Counter(), Counter(), Counter()
    by_fraction = {}
    for words in lines:
        n = len(words)
        for c, k in Counter(w[0] for w in words).items():
            total[c] += k
            holding[c] += 1
            forced[c] += k == n
            by_fraction.setdefault(c, Counter())[k, n] += 1
    out = {}
    for c in sorted(total):
        if total[c] < 100:
            continue
        e = sum(Fraction(k, n) * m for (k, n), m in by_fraction[c].items())
        v = sum(Fraction(k * (n - k), n * n) * m for (k, n), m in by_fraction[c].items())
        out[c] = (total[c], e, v, forced[c], holding[c])
    return out


def score(o, e, v):
    return float(o - e) / math.sqrt(v) if v else 0.0


def feasibility(stats):
    low, high, best = {}, {}, None
    for c, (_, e, v, forced, holding) in stats.items():
        m = math.floor(Fraction(2, 5) * e)
        h = math.ceil(Fraction(12, 5) * e)
        if m >= forced and v:
            z = -score(m, e, v)
            best = z if best is None else max(best, z)
            if z >= 5:
                low[c] = m
        if h <= holding and v and score(h, e, v) >= 5:
            high[c] = h
    pair = None
    if low:
        a = max(low, key=lambda c: (stats[c][1], c))
        rest = [c for c in high if c != a]
        if rest:
            b = max(rest, key=lambda c: (stats[c][1], c))
            pair = (a, low[a], b, high[b])
    return low, high, best, pair


def is_low(o, e, v):
    return o <= Fraction(2, 5) * e and score(o, e, v) <= -5


def is_high(o, e, v):
    return o >= Fraction(12, 5) * e and score(o, e, v) >= 5


def voynich_sized(lines, stats):
    opens = Counter(words[0][0] for words in lines)
    lows = {c for c, s in stats.items() if is_low(opens[c], s[1], s[2])}
    highs = {c for c, s in stats.items() if is_high(opens[c], s[1], s[2])}
    return any(a != b for a in highs for b in lows)


def plant(lines, stats, pair):
    a, m, b, h = pair
    lines = [list(w) for w in lines]
    count = sum(w[0][0] == a for w in lines)
    for w in lines:
        if count <= m:
            break
        if w[0][0] != a:
            continue
        for i, word in enumerate(w):
            if word[0] != a:
                w[0], w[i] = w[i], w[0]
                count -= 1
                break
    count = sum(w[0][0] == b for w in lines)
    for w in lines:
        if count >= h:
            break
        if w[0][0] == b:
            continue
        for i, word in enumerate(w):
            if word[0] == b:
                w[0], w[i] = w[i], w[0]
                count += 1
                break
    opens = Counter(w[0][0] for w in lines)
    return is_low(opens[a], stats[a][1], stats[a][2]) and is_high(opens[b], stats[b][1], stats[b][2])


def controls(tested, use):
    stats = moments(tested)
    low, high, best, pair = feasibility(stats)
    rng = random.Random(641)
    flags = found = 0
    for _ in range(20):
        shuffled = []
        for words in tested:
            if "rng_sample" in use:
                w = rng.sample(words, len(words))
            else:
                w = list(words)
                rng.shuffle(w)
            shuffled.append(w)
        flags += voynich_sized(shuffled, stats)
        if pair:
            found += plant(shuffled, stats, pair)
    return {"eligible": len(stats), "low_options": len(low), "high_options": len(high),
            "best_low_z": best, "low": pair[0] if pair else None,
            "high": pair[2] if pair else None, "flags": flags, "found": found}


def manuscripts(dl, use):
    names, info = read_manifest(dl)
    blocks = read_manuscripts(dl, names, use)
    vocab = vocabularies(blocks)
    rows = {}
    for ident in IDS:
        counts, tested = split_filter(blocks[ident], vocab[ident in LATIN], use)
        row = {k: counts[k] for k in ("lines", "first", "marked", "joined", "rare", "empty")}
        removed = row["marked"] + row["joined"] + row["rare"]
        row["removed"] = removed
        row["removed_percent"] = 100 * removed / (row["lines"] - row["first"])
        row["later_kept"] = len(tested)
        row["gate"] = controls(tested, use)
        rows[ident] = row
    return info, rows


def clean(text, join):
    text = re.sub(r"<![^>]*>", "", text)
    paragraph = "<%>" in text
    text = text.replace("<~>", join).replace("<->", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    words = [w for w in re.split(r"[.,\s]+", text) if re.fullmatch(r"[a-z]+", w)]
    return paragraph, words


def read_ivtff(path, use):
    """Lines as (section, paragraph first, words)."""
    page = section = None
    new = True
    out = []
    for raw in path.read_text(encoding="latin-1").splitlines():
        head = re.match(r"<(f[^>.,]+)>\s*(.*)", raw)
        if head:
            page = head.group(1)
            found = re.search(r"\$L=(\w)", head.group(2))
            section = found.group(1) if found else None
            new = True
            continue
        locus = re.match(r"<(f[^>.]+)\.[^,>]+,(.)(\w+)[^>]*>\s*(.*)", raw)
        if not locus or not locus.group(3).startswith("P"):
            continue
        if "skip_fros" in use and locus.group(1) == "fRos":
            continue
        paragraph, words = clean(locus.group(4), "")
        start = locus.group(2) == "@" or paragraph
        if not (start and not words and "drop_wordless_start" in use):
            new = new or start
        if not words:
            continue
        if section in ("A", "B"):
            out.append((section, new, words))
        new = False
    return out


def voynich_rows(lines):
    rows = []
    groups = (("All", (True, False)), ("Paragraph later", (False,)), ("Paragraph first", (True,)))
    for section in "AB":
        for group, firsts in groups:
            chosen = [w for s, first, w in lines if s == section and first in firsts]
            for g in ("y", "t", "ch"):
                o = total = 0
                e = v = Fraction(0)
                for words in chosen:
                    k = sum(w.startswith(g) for w in words)
                    p = Fraction(k, len(words))
                    o += words[0].startswith(g)
                    total += k
                    e += p
                    v += p * (1 - p)
                rows.append({"section": section, "lines": group, "initial": g, "open": o,
                             "total": total, "share": 100 * o / total,
                             "null": float(100 * e / total), "z": score(o, e, v)})
    return rows


def recount(dl, use):
    info, rows = manuscripts(dl, use)
    voynich = {name: voynich_rows(read_ivtff(dl / f"ivtff/{name}-n.txt", use))
               for name in ("ZL3b", "IT2a")}
    return {"inputs": info, "manuscripts": rows, "voynich": voynich}


def changed(a, b):
    """Cells of a that differ from b."""
    out = {}
    for ident, row in a["manuscripts"].items():
        other = b["manuscripts"][ident]
        for key, value in row.items():
            if key == "gate":
                for k, v in value.items():
                    if v != other["gate"][k]:
                        out[f"{ident}.{k}"] = [v, other["gate"][k]]
            elif value != other[key]:
                out[f"{ident}.{key}"] = [value, other[key]]
    for name, rows in a["voynich"].items():
        for x, y in zip(rows, b["voynich"][name], strict=True):
            for k, v in x.items():
                if v != y[k]:
                    out[f"{name}.{x['section']}.{x['lines']}.{x['initial']}.{k}"] = [v, y[k]]
    return out


def main():
    dl, out = Path(sys.argv[1]).expanduser(), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    judged = recount(dl, frozenset(CODE))
    ablation = {name: changed(recount(dl, frozenset(CODE) - {name}), judged) for name in CODE}
    for file, result in (("blind.json", recount(dl, frozenset())), ("recount.json", judged),
                         ("unstated.json", ablation)):
        (out / file).write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
