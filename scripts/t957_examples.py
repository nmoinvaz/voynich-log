"""T957: first data line (file:line) where each unstated parse step changes a line. usage: t957_examples.py IVTFF_DIR OUT_DIR"""
import csv
import re
import sys

IVTFF, OUT = sys.argv[1], sys.argv[2]


def words(text, comma=True, alt=True):
    t = text.replace("<->", ".").replace("<~>", ".")
    t = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", t)
    t = re.sub(r"<[^>]*>", "", t).replace("{", "").replace("}", "")
    if comma:
        t = t.replace(",", ".")
    return [w for w in t.split(".") if w]


rows = []
for fn in ("ZL3b-n.txt", "IT2a-n.txt"):
    lang, found = {}, {}
    for n, raw in enumerate(open(f"{IVTFF}/{fn}", encoding="latin-1"), 1):
        h = re.match(r"<(f[^>.,]*)>\s+<!(.*)>", raw)
        if h:
            m = re.search(r"\$L=(\S)", h[2]); lang[h[1]] = m[1] if m else "?"
            continue
        m = re.match(r"<([^>,]+)\.(\d+),([^>]*)>\s+(.*)", raw.rstrip("\n"))
        if not m or m[3][1:2] != "P" or lang.get(m[1]) not in ("A", "B"):
            continue
        w = words(m[4])
        ok = [x for x in w if re.fullmatch(r"[a-z]+", x)]
        if not re.fullmatch(r"f\d+[rv]\d?", m[1]):
            found.setdefault("page id outside f<num><r|v><digit> (fRos) is skipped", (n, m[4][:60]))
        if len(w) >= 3 and len(ok) < 3 and len(ok) < len(w):
            found.setdefault("words outside [a-z]+ are dropped (line leaves the 3+ set)", (n, m[4][:60]))
        if len(ok) == 0:
            found.setdefault("line with no [a-z]+ word is not a line", (n, m[4][:60]))
        if any("'" in x for x in w):
            found.setdefault("apostrophe word is dropped", (n, m[4][:60]))
        if any("?" in x for x in w):
            found.setdefault("word with ? is dropped", (n, m[4][:60]))
        if any(re.search(r"@\d+;", x) for x in w):
            found.setdefault("word with @NNN; is dropped", (n, m[4][:60]))
        if "," in m[4]:
            found.setdefault("comma is a word space", (n, m[4][:60]))
        if "[" in m[4]:
            found.setdefault("[a:b] reads as a", (n, m[4][:60]))
        if "{" in m[4]:
            found.setdefault("{x} reads as x", (n, m[4][:60]))
        if "<->" in m[4] or "<~>" in m[4]:
            found.setdefault("<-> and <~> are word spaces", (n, m[4][:60]))
    for k, (n, t) in found.items():
        rows.append((k, f"{fn}:{n}", t))
with open(f"{OUT}/examples.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["step", "file:line", "text"]); w.writerows(sorted(rows))
for r in sorted(rows): print(r)
