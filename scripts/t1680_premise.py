"""Token counts only: each pair's mid-line twin tokens and the tokens two pairs share.

Usage: t1680_premise.py DL
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1675  # noqa: E402
import t1663  # noqa: E402


def counts(dl, name):
    index = t1663.twin_index()
    total, shared = Counter(), Counter()
    for _, _, lines in t1663.read_pages(dl, name):
        for _, _, words in lines:
            for w in words[1:-1]:
                pairs = sorted(pair for pair, _, _ in index.get(w, ()))
                for pair in pairs:
                    total[pair] += 1
                if len(pairs) > 1:
                    shared[" ".join(pairs)] += 1
    return {"tokens_per_pair_shared_kept": dict(total), "tokens_shared_by": dict(shared)}


if __name__ == "__main__":
    print(json.dumps({name: counts(sys.argv[1], name) for name in ("IT2a", "ZL3b")}, indent=1, sort_keys=True))
