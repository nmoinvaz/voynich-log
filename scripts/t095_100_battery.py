"""T095-T100: Voynich structure traits measured on chant melody (Cantus Volpiano).
Usage: t095_100_battery.py REPO BIBLES WORK DL"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import vx  # noqa: E402
from t054_selfcite import share  # noqa: E402
from t062_burst import ratio  # noqa: E402
from t066_stream import rho  # noqa: E402


def reuse(fl):
    real = share(fl); sh = sum(share(mx.shuffle_within(fl, s)) for s in range(5)) / 5
    return real - sh


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4])
    ch = mx.sample(mx.load())
    texts = {"Voynich A": mx.voynich_text("A"), "Voynich B": mx.voynich_text("B"), "Timm generator": mx.timm_text()}
    for n in vx.LANGS5:
        texts[n] = mx.lang_text(n)
    for lvl in ("word", "syllable", "neume"):
        texts[f"Chant, {lvl}"] = mx.chant_text(ch, lvl)
    print(f"Chant sample: {len(ch)} chants\n")
    print("| Text | Units | Edge MI excess | Within-unit MI | R | Stream rho | Across line or staff break | Across barline | Near-variant excess | Bunching |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for n, pages in texts.items():
        fl = mx.flat(pages); _, e = mx.coupling(fl); w = mx.within_mi(fl)
        r, _ = rho(mx.lines(pages))
        ret, k = mx.retention(pages, {"sys", "line"}); bar, kb = mx.retention(pages, {"bar"})
        ru = reuse(fl); bu = ratio(fl)[2]
        f = lambda x: "n/a" if x is None else f"{x:.0%}"
        print(f"| {n} | {sum(map(len, fl)):,} | {e:+.3f} | {w:.3f} | {e / w:.2f} | {r:+.2f} | {f(ret)} ({k:,}) | {f(bar)} ({kb:,}) | {ru:+.1%} | {bu:.2f} |")
