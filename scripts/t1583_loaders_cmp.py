"""Usage: t1583_loaders_cmp.py own.json rare.json: the rare reader must only add words that hold a code."""
import json, sys

own, rare = (json.load(open(p)) for p in sys.argv[1:3])
print("| Reader | Words, own | Words, rare | Added words with a code | Rest identical |\n|---|---:|---:|---:|---|")
bad = 0
for name, a in own.items():
    b = rare[name]
    coded = [w for w in b if any(0xE000 <= ord(c) <= 0xE3FF for c in w)]
    same = [w for w in b if w not in set(coded)] == a
    bad += not same
    print(f"| {name} | {len(a)} | {len(b)} | {len(coded)} | {'yes' if same else 'NO'} |")
sys.exit(1 if bad else 0)
