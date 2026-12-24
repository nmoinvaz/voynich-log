"""Count characters per corpus, before any position is computed."""
from collections import Counter
from pathlib import Path
import sys
import unicodedata

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1616_load as load


def main(dl):
    total, where = Counter(), {}
    for name in ("cremma", "berlin", "herne", "paris", "vienna"):
        for key, lines in getattr(load, name)(dl).items():
            text = unicodedata.normalize("NFD", "\n".join(lines))
            count = Counter(c for c in text if not ("a" <= c.lower() <= "z") and c not in " \n\t")
            total.update(count)
            for c, n in count.items():
                where.setdefault(c, Counter())[name] += n
    print("# Characters outside A to Z after NFD, by source\n")
    print("| Code | Char | Category | Name | cremma | berlin | herne | paris | vienna |")
    print("|---|---|---|---|---:|---:|---:|---:|---:|")
    for c, _ in sorted(total.items(), key=lambda x: (-x[1], x[0])):
        cat = unicodedata.category(c)
        show = " " if cat[0] == "C" or cat[0] == "Z" else ("◌" + c if cat[0] == "M" else c)
        show = show.replace("|", "\\|")
        cells = " | ".join(str(where[c][s]) for s in ("cremma", "berlin", "herne", "paris", "vienna"))
        print(f"| U+{ord(c):04X} | {show} | {cat} | {unicodedata.name(c, '(unnamed)')} | {cells} |")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
