"""T1028 side check: does the spread of the ratio across seeds match its within-run error?"""
import argparse
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1028_recount as rc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    rc.lower_priority()
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "sdcheck.csv"), "w", newline="\n") as out:
        out.write("reading,seeds,draws_each,sd_across_seeds,mean_within_run_se,pooled_ratio\n")
        for label, name in rc.READINGS:
            paras, _ = rc.paragraphs(rc.read_pages(f"{rc.DATA}/{name}"), rc.DEFAULTS)
            chosen = rc.eligible(paras)
            got = [rc.test(chosen, [], rc.DEFAULTS, f"sdcheck:{label}:{i}", 500) for i in range(200)]
            spread = statistics.stdev(g["ratio"] for g in got)
            within = statistics.mean(g["ratio_se"] for g in got)
            pooled = got[0]["T"] / statistics.mean(g["mean"] for g in got)
            out.write(f"{label},200,500,{spread:.6f},{within:.6f},{pooled:.6f}\n")


if __name__ == "__main__":
    sys.exit(main())
