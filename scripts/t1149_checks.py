"""T1149: F563's tokenizer round trip and symbol counts, with T470's own functions.
Usage: t1149_checks.py REPO BIBLES WORK DL"""
import sys
from pathlib import Path

# T470's imports read REPO BIBLES WORK DL from sys.argv
BIB = Path(sys.argv[2])
sys.path.insert(0, str(Path(__file__).parent))
import t470_long_signs as T  # noqa: E402

for lang in T.GATE:
    head, tail = T.words_of(BIB, lang)
    ends, pairs = T.long_signs(tail)
    ok = sum("".join(T.tokenize(w, ends, set(pairs))) == w for w in head)
    symbols = {s for w in tail for s in T.tokenize(w, ends, set(pairs))}
    print(f"{lang} long_signs {len(set(ends) | set(pairs))} symbols {len(symbols)} heldout_words {len(head)} round_trip {ok}")
