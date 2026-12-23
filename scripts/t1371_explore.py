# Exploratory, run after the results were seen.
import csv
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ns = {"__file__": str(HERE / "t1371_checks.py"), "__name__": "lib"}
src = (HERE / "t1371_checks.py").read_text().removesuffix("main()\n")
exec(compile(src, "t1371_checks.py", "exec"), ns)

DL, OUT = ns["DL"], ns["OUT"]
text = (DL / "verse/dante.txt").read_text(encoding="utf-8-sig")
poem = text[text.index("  Nel mezzo del cammin"):text.index("TAVOLA DEI CARATTERI")]
verses = []
for line in poem.splitlines():
    words = re.findall(r"[^\W\d_]+", line.lower().replace("’", " ").replace("'", " "))
    if line.startswith("  ") and "Canto" not in line and line.strip() != line.strip().upper() and words:
        verses.append(words[-1])
rows = [["dante_verses_clean_cut", "", len(verses)],
        ["dante_verses_reviewed_cut", "", sum(map(len, ns["dante"](True, True)))]]
pages = [verses[i:i + 30] for i in range(0, len(verses), 30)]
for k, lags in ((2, (1, 2, 3)), (1, (1, 2))):
    ends = [[w[-k:] for w in p] for p in pages]
    for lag in lags:
        h, n = ns["share"](ends, lag)
        rows.append([f"dante_clean_share_final{k}_lag{lag}", "", f"{h / n:.5f}"])
for loader in ("deleted", "kept"):
    every, clean = ns["zl_lines"](loader, False), ns["zl_lines"](loader, True)
    for lang in "AB":
        rows.append([f"{lang}_lines_with_any_word", loader, sum(map(len, every[lang]))])
        rows.append([f"{lang}_lines_with_an_a_to_z_word", loader, sum(map(len, clean[lang]))])
raw = (DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8")
lang = None
changed = {(loader, L): 0 for loader in ("deleted", "kept") for L in "AB"}
for line in raw.splitlines():
    head = re.match(r"<f\w+>\s*(?:<!(.*)>)?", line)
    if head:
        m = re.search(r"\$L=(\w)", head.group(1) or "")
        lang = m.group(1) if m else None
        continue
    locus = re.match(r"<f\w+\.\w+,.P\w?>\s*(.*)", line)
    if lang not in ("A", "B") or not locus:
        continue
    for loader in ("deleted", "kept"):
        t = locus.group(1).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
        t = re.sub(r"\{[^}]*\}", "", t) if loader == "deleted" else re.sub(r"[{}]", "", t)
        words = [w for w in re.split(r"[.,\s]+", t) if w]
        if words and not re.fullmatch(r"[a-z]+", words[-1]) and any(re.fullmatch(r"[a-z]+", w) for w in words):
            changed[loader, lang] += 1
rows += [[f"{L}_lines_where_an_earlier_word_stands_in_for_the_last", loader, n] for (loader, L), n in changed.items()]
with open(OUT / "explore.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "loader", "value"])
    w.writerows(rows)
