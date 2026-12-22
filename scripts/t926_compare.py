"""Compare two probe logs line by line; exit 1 when any digest differs."""
import sys
a, b = (open(p).read().splitlines() for p in sys.argv[1:3])
skip = lambda l: " hashseed " in l
a, b = [l for l in a if not skip(l)], [l for l in b if not skip(l)]
bad = [(x, y) for x, y in zip(a, b) if x != y]
print(f"{len(a)} stages in A, {len(b)} in B, {len(bad)} differ")
for x, y in bad:
    print("DIFF", x, "|", y)
sys.exit(1 if bad or len(a) != len(b) or not a else 0)
