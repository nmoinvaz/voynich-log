"""Recount of T203: label o- types against paragraph-text o- types."""
import hashlib
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ZL = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
LOCUS = re.compile(r"^<f\w+\.\w+,.([A-Z])\w*>\s+(.*)$")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
DRAWS = 2000
SEED = 1420


def words(text, keep_braces):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<[^>]*>", ".", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    if keep_braces:
        text = text.replace("{", "").replace("}", "")
    else:
        text = re.sub(r"\{[^}]*\}", "", text)
    text = text.replace("'", "")
    text = re.sub(r"@\d+;", "#", text)
    return [w for w in re.split(r"[.,]", text.strip()) if re.fullmatch(r"[a-z]+", w)]


def load(keep_braces):
    types = {"L": set(), "P": set()}
    for line in ZL.read_text(encoding="latin-1").splitlines():
        m = LOCUS.match(line)
        if m and m.group(1) in types:
            types[m.group(1)].update(words(m.group(2), keep_braces))
    return types["L"], types["P"]


def glyphs(word):
    return len(GLYPH.findall(word))


def o_types(types):
    return sorted(w for w in types if w.startswith("o") and len(w) > 1)


def compare(labels, text):
    bins = {}
    for side, group in enumerate((o_types(labels), o_types(text))):
        for w in group:
            bins.setdefault(glyphs(w), ([], []))[side].append(w[1:] in text)
    used = [bins[k] for k in sorted(bins) if bins[k][0] and bins[k][1]]
    n = sum(len(lab) for lab, _ in used)
    hits_label = sum(sum(lab) for lab, _ in used)
    observed = hits_label / n - sum(len(lab) * sum(t) / len(t) for lab, t in used) / n

    rng = random.Random(SEED)
    pools = [(len(lab), len(t), lab + t) for lab, t in used]
    hits = 0
    for _ in range(DRAWS):
        diff = 0.0
        for n_lab, n_text, pool in pools:
            rng.shuffle(pool)
            a = sum(pool[:n_lab])
            diff += a - n_lab * sum(pool[n_lab:]) / n_text
        hits += diff / n >= observed - 1e-12
    return {
        "label_types": len(labels),
        "text_types": len(text),
        "label_o_types": len(o_types(labels)),
        "label_o_types_binned": n,
        "text_o_types": len(o_types(text)),
        "label_known": hits_label,
        "label_share": hits_label / n,
        "text_share_matched": hits_label / n - observed,
        "difference": observed,
        "perm_hits": hits,
        "draws": DRAWS,
        "p": (1 + hits) / (1 + DRAWS),
        "call": "prefix-like" if observed >= 0.10 and (1 + hits) / (1 + DRAWS) < 0.01 else "refuted",
        "bins": {
            k: [len(v[0]), sum(v[0]), len(v[1]), sum(v[1])] for k, v in sorted(bins.items())
        },
    }


def main():
    out = {
        "zl3b_sha256": hashlib.sha256(ZL.read_bytes()).hexdigest(),
        "braces_kept": compare(*load(True)),
        "braces_deleted": compare(*load(False)),
    }
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")


main()
