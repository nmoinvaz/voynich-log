"""T1602 positive control: Currier A against B across all hands."""
from t1602_lib import balanced, load, predict, recalls

BAR = 0.85


def main():
    pages = [p for p in load() if p["L"] in ("A", "B")]
    labels = [p["L"] for p in pages]
    predicted = predict([p["x"] for p in pages], labels, [p["Q"] for p in pages])
    value = balanced(labels, predicted)
    print("pages", len(pages), "quires", len({p["Q"] for p in pages}))
    for label, (hit, n) in recalls(labels, predicted).items():
        print("language", label, "recall", hit, "of", n, f"{hit / n:.4f}")
    print("wrong", " ".join(f"{p['name']}:{p['L']}" for p, q in zip(pages, predicted) if p["L"] != q))
    print(f"balanced accuracy {value:.4f} bar {BAR:.2f}", "PASS" if value >= BAR else "FAIL")


main()
