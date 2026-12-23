"""T173's Naibbe and Latin rows, written after the blind pass with the reviewed code's text choices.
Usage: t1386_controls.py NAIBBE LATIN_XML REPORT OUT"""
import ast, csv, html, math, os, random, re, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t1386_recount import BENCH, DIST
from t1386_reviewed import measure

TABLE = {"Naibbe cipher": ((-24, -6, -6, 6, 2, -1), -14.4), "Latin (negative control)": ((-83, 1, -9, -1, 11, 13), -4.1)}


def chunks(items, n):
    return [items[i:i + n] for i in range(0, len(items), n)]


def naibbe(path):
    lines = [[tuple(BENCH.findall(w)) for w in line.split()] for line in open(path, encoding="utf-8")]
    lines = [l for l in lines if l][:3500]
    return [[w for l in page for w in l] for page in chunks(lines, 20)]


def latin(path):
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", open(path, encoding="utf-8").read(), flags=re.S):
        cur = ""
        for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()) + " ":
            if unicodedata.category(ch)[0] in "LM":
                cur += ch
            elif cur:
                words.append(tuple(cur))
                cur = ""
    return chunks(words[:30000], 8 * 25)


def main():
    naibbe_path, latin_path, report, out = sys.argv[1:]
    logged = next(ast.literal_eval(l) for l in open(report, encoding="utf-8") if l.startswith("{'Voynich A': (0."))
    failed = 0
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T173", "recount_20_draws", "tolerance", "deciding", "pass", "recount_5_draws_Random2"])
        for text, pages in (("Naibbe cipher", naibbe(naibbe_path)), ("Latin (negative control)", latin(latin_path))):
            got = measure(pages, 20, random.Random(1386))
            same = measure(pages, 5, random.Random(2))[0]
            row, ratio = TABLE[text]
            m13, m1020, each = logged[text]
            targets = [(f"report table {text} d={d}", d, v / 100, 0.005) for d, v in zip((1, 2, 3, 5, 10, 20), row)]
            targets.append((f"report table {text} ratio", "ratio", ratio, 0.05))
            targets += [(f"report dictionary {text} mean 1-3", "m13", m13, 0.0),
                        (f"report dictionary {text} mean 10-20", "m1020", m1020, 0.0)]
            targets += [(f"report dictionary {text} d={d}", d, each[d], 0.0) for d in DIST]
            for name, k, target, half in targets:
                tol = 4 * math.sqrt(5) * got[1][k] + half  # target drew 5 shuffles, recount 20
                ok = abs(got[0][k] - target) <= tol
                failed += not ok
                w.writerow([name, target, repr(got[0][k]), repr(tol), "no", "yes" if ok else "no", repr(same[k])])
            print(text, "pages", len(pages), "words", sum(map(len, pages)))
    print("failed:", failed)


if __name__ == "__main__":
    main()
