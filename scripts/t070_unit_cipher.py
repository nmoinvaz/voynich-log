"""T070: edge coupling of simple unit ciphers of Latin: each letter -> one Voynich word (1:1) or one of 4 homophones.
Usage: t070_unit_cipher.py REPO BIBLES WORK DL"""
import random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import compare8 as c8, vx  # noqa: E401,E402
from t045_separators import coupling  # noqa: E402

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); c8.setup(sys.argv[1], sys.argv[4])
    vocab = [w for w, _ in Counter(vx.voynich("B")).most_common(400)]
    letters = [c for w in vx.bible("Latin")[:6000] for c in w if c.isalpha()]
    alpha = sorted(set(letters)); rnd = random.Random(3)
    print("| Scheme | Groups | Edge MI excess | 8-measure agreement |\n|---|---:|---:|---:|")
    for name, k in (("one word per letter (1:1)", 1), ("4 homophones per letter", 4), ("12 homophones per letter", 12)):
        pool = rnd.sample(vocab, len(alpha) * k); table = {a: pool[i * k:(i + 1) * k] for i, a in enumerate(alpha)}
        ct = [rnd.choice(table[c]) for c in letters]
        _, e = coupling(vx.pages(ct), vx.glyphs); m, ok = c8.score([vx.glyphs(w) for w in ct])
        print(f"| {name} | {len(ct):,} | {e:+.3f} | {len(ok)}/8 |")
