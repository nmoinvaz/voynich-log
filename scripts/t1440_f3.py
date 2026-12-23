"""How often the Voynich within-line glyph fold's 1st percentile lands above 0 across bootstrap seeds."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1440_reviewed as reviewed
import t1440_toggles as toggles

RERUNS = 200


def main():
    base = reviewed.voynich()
    cases = (("reviewed", base, ()), ("braces_kept", reviewed.voynich(True), ()),
             ("position_null_whole_text", base, ("position",)))
    print("step,pages,lines,reruns,above_0,min_pct1,max_pct1")
    for step, pages, nulls in cases:
        columns = toggles.columns(pages, "F3", nulls)
        low = [reviewed.measure(columns, random.Random(f"t1440 voynich F3 {k}"))["pct1"]
               for k in range(RERUNS)]
        print(f"{step},{len(pages)},{sum(map(len, pages))},{RERUNS},"
              f"{sum(v > 0 for v in low)},{min(low):+.5f},{max(low):+.5f}")


if __name__ == "__main__":
    main()
