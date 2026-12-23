"""T1625: do labels choose between ch/sh, o/qo and t/k like line starts? Method: results/t1625/plan.md.

Usage: python3.14 -I -B scripts/t1625.py check | pairs DL | control DL | score DL  [--out DIR]
"""
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t442_ivtff as iv  # noqa: E402
import t442_load  # noqa: E402

FILES = {"IT2a": "IT2a-n.txt", "GC2a": "GC2a-n.txt"}
GLYPH_PAIRS = ("ch", "o", "t")
LABEL = {"ch": "ch / sh", "o": "o / qo", "t": "t / k"}
LOCUS = re.compile(r"<(f\w+)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")
LABEL_LOCUS = re.compile(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?L\w?>\s*(.*)")  # as T094
HEADER = re.compile(r"<(f\w+)>\s*<!(.*)>")
MIN_LABEL, MIN_MID = 5, 30


def word_of(units, table):
    native = re.sub(r"@\d{3};", "@", "".join(units))
    word = (iv.eva_word(units, table) if table else "".join(units)).replace("'", "")
    return None if "?" in word or "?" in native or "!" in native else word


def load(raw_lines, table):
    """(page -> section, paragraph lines as (page, words), labels as (page, word, words in the locus))."""
    section, paragraphs, labels = {}, [], []
    for raw in raw_lines:
        h = HEADER.match(raw)
        if h:
            section[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("I", "?")
            continue
        raw = raw.rstrip("\n")
        label = LABEL_LOCUS.match(raw)
        if label:
            words = [word_of(u, table) for u in iv.tokens(label[2])[0]]
            words = [w for w in words if w is not None and re.fullmatch(r"[a-z]+", w)]
            labels += [(label[1], w, len(words)) for w in words]
            continue
        m = LOCUS.match(raw)
        if m and m[3] in "@+" and m[4].startswith("P"):
            words = [w for w in (word_of(u, table) for u in iv.tokens(m[5])[0]) if w is not None]
            if len(words) >= 4:
                paragraphs.append((m[1], words))
    return section, paragraphs, labels


def read(dl, name):
    table = t442_load.tables()["GC"] if name == "GC2a" else None
    with open(Path(dl) / "ivtff" / FILES[name], encoding="utf-8") as f:
        return load(f, table)


def partners(glyph, word):
    if glyph == "ch":
        return ["sh" + word[2:]] if word.startswith("ch") else []
    if glyph == "o":
        return ["q" + word] if word.startswith("o") else []
    return [word[:i] + "k" + word[i + 1:] for i, c in enumerate(word) if c == "t"]


def twins(mid, lab):
    def enters(w):
        return mid[w] >= MIN_MID and lab[w] >= MIN_LABEL
    return {g: sorted({(a, b) for a in mid if enters(a) for b in partners(g, a) if enters(b)})
            for g in GLYPH_PAIRS}


def twin_lists(data):
    _, paragraphs, labels = data
    mid = Counter(w for _, words in paragraphs for w in words[1:-1])
    return twins(mid, Counter(w for _, w, _ in labels))


def dump(out, name, data):
    (out / name).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def run_pairs(dl, out):
    lists = {name: twin_lists(read(dl, name)) for name in FILES}
    dump(out, "pairs.json", lists)
    md = ["# T1625 twins that enter", "",
          f"Both forms have at least {MIN_LABEL} label tokens and {MIN_MID} mid-line tokens. "
          "Type counts only; no position and no label share is computed."]
    for name, per_pair in lists.items():
        md += ["", f"## {name}" + (" (deciding)" if name == "IT2a" else " (exploratory)"), "",
               "| Pair | Twins | List |", "|---|---:|---|"]
        md += [f"| {LABEL[g]} | {len(v)} | " + (", ".join(f"`{a}`/`{b}`" for a, b in v) or "none") + " |"
               for g, v in per_pair.items()]
    (out / "pairs.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1625"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    {"pairs": run_pairs}[phase](dl, out)


if __name__ == "__main__":
    main()
