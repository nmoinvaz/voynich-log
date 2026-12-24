"""Exploratory: ZL and IT2a R when one reviewed convention is switched back to the planned reading."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1740_reviewed as R  # noqa: E402


def tokens(lines, off):
    out = []
    for page, lang, kind, start, clean, ws, gaps in lines:
        if (kind not in ("P0", "P1") and off != "all_paragraph_loci") or (not clean and off != "keep_unclean_lines"):
            continue
        for i, w in enumerate(ws):
            if i == 0:
                k = ("MID" if off == "openings_in_mid" else None) if start else "LS"
            elif gaps[i] and (i < len(ws) - 1 or off in ("final_word_after_gap", "final_words_kept")):
                k = "PG"
            elif i == len(ws) - 1 and off not in ("final_in_mid", "final_words_kept"):
                k = None
            else:
                k = "MID"
            if k:
                out.append((page, lang, k, w))
    return out


print("switched,transcription,LS,PG,MID,D_PG,D_LS,R")
for off in ("none", "all_paragraph_loci", "keep_unclean_lines", "openings_in_mid", "final_in_mid",
            "final_word_after_gap", "final_words_kept"):
    for ed, name in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")):
        toks = tokens(R.load(name)[0], off)
        fold = R.folds(toks)
        rows = R.page_rows(toks, R.scored(toks, R.fold_tables(toks, fold), fold))
        a, b = R.dstat(rows, 2), R.dstat(rows, 3)
        n = [sum(t[2] == k for t in toks) for k in ("LS", "PG", "MID")]
        print(f"{off},{ed},{n[0]},{n[1]},{n[2]},{a:.6f},{b:.6f},{a / b:.6f}")
