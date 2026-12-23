"""Drift rho and p with the set's own summing order (seed from PYTHONHASHSEED), and tie-averaged."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1593_harness as H  # noqa: E402
from t1593_recount import shared_streams  # noqa: E402


def main(mode):
    texts = {"Bible plain": H.bible(), "Pliny plain": H.pliny(), "Timm": H.timm(),
             **shared_streams()}
    for language in "AB":
        template = H.voynich(language)
        rows = {"Voynich": template}
        rows.update((n, H.layout(s, language, template)) for n, s in texts.items())
        for name, text in rows.items():
            rho, p = (H.drift(text, list) if mode != "average"
                      else H.drift(text, sorted, True))
            print(mode, language, name, repr(rho), repr(p), sep="\t")


if __name__ == "__main__":
    main(sys.argv[1])
