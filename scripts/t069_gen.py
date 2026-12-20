"""Run the repo's Naibbe generator with SR_REUSE_RATE set on the module (its --sr-rate flag is parsed but unused).
Usage: t069_gen.py CONTROLS_DIR OUT_DIR RATE..."""
import os, random, sys
ctl, out = sys.argv[1], sys.argv[2]
os.chdir(ctl); sys.path.insert(0, ctl)
import naibbe_cv_vc_reuse as nb  # noqa: E402
for r in sys.argv[3:]:
    nb.SR_REUSE_RATE = float(r); random.seed(7)
    nb.main(["--input", "input/nathist_book16.txt", "--output", f"{out}/sr_{r}.txt",
             "--respaced-output", f"{out}/sr_{r}_respaced.txt", "--pre-plaintext-out", f"{out}/sr_{r}_plain.txt"])
