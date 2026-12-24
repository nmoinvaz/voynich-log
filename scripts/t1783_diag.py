"""T1783, after the failed gate (not deciding): what the plant changed in the Latin Bible."""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1783_lib as T  # noqa: E402

ns = T.base()
print("# T1783 plant diagnosis (after the failed gate, not deciding)\n")
print("Means of seeds 1783-1787. Links are in bits.\n")
print("| pages as | text | words changed | link | beyond page topic | link minus beyond | topic share |\n|---|---|---:|---:|---:|---:|---:|")
for key in "AB":
    pages = ns["lang"]("Latin", T.words_per_page(T.voy(ns, "IT2a-n", key)))
    for label in ("raw", "planted"):
        rows = []
        for seed in T.SEEDS:
            text = pages if label == "raw" else T.plant(pages, random.Random(seed + 1000))
            old = [w for _, ls in pages for l in ls for w in l]; got = [w for _, ls in text for l in ls for w in l]
            r = T.share(ns, text, seed)
            rows.append((sum(x != y for x, y in zip(old, got)) / len(old), r["link"], r["beyond"], r["link"] - r["beyond"], r["share"]))
        c, g, w, d, s = (sum(x) / len(rows) for x in zip(*rows))
        print(f"| {key} | {label} | {c:.1%} | {g:.4f} | {w:.4f} | {d:.4f} | {s:.4f} |")
