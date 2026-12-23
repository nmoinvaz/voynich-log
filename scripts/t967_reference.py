"""T951's observed N without rounding, from its own script. Reference only, needs numpy.
Usage: t967_reference.py DL OUTDIR"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I leaves it off
import t951_run
import t967_recount as recount


def main(dl, out):
    recount.below_normal()
    t951_run.SHUFFLES = 2  # the observed value does not depend on the shuffles
    seen = []

    def watch(frame, event, _arg):
        if event == "return" and frame.f_code is t951_run.measure.__code__:
            seen.append(float(frame.f_locals["obs"][0]))

    rows = []
    for reading, _ in recount.READINGS:
        lines = t951_run.voynich(dl, reading, "B")
        sys.setprofile(watch)
        t951_run.measure(lines, f"manuscript:{reading}:B:eva")
        sys.setprofile(None)
        rows.append([reading, seen[-1]])
    recount.write_csv(os.path.join(out, "reference.csv"), ["reading", "N"], rows)


if __name__ == "__main__":
    main(*sys.argv[1:3])
